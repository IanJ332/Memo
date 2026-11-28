import hashlib
import json
import socket
import sqlite3
import time
from types import SimpleNamespace

import pytest

from memlife.nlip.agent import Proposal
from memlife.nlip.model_adapter import ModelError, render_request
from scripts import nlip_final_eval_live as live


@pytest.fixture(autouse=True)
def no_network(monkeypatch):
    def denied(*args, **kwargs):
        raise AssertionError('NETWORK_PROHIBITED')
    monkeypatch.setattr(socket, 'socket', denied)
    monkeypatch.setattr(socket, 'getaddrinfo', denied)


def setup_campaign(tmp_path, monkeypatch, fail_slot=None):
    ledger = tmp_path / 'reservations.sqlite'
    with sqlite3.connect(ledger) as db:
        db.execute('CREATE TABLE reservations (protocol TEXT PRIMARY KEY, cell TEXT NOT NULL)')
        db.execute('CREATE TABLE native_attempts (cell TEXT PRIMARY KEY, protocol TEXT NOT NULL, state TEXT NOT NULL, claimed_utc REAL NOT NULL)')
    evidence = tmp_path / 'evidence'
    evidence.mkdir()
    monkeypatch.setattr(live, 'preflight', lambda *args: SimpleNamespace(
        ledger=ledger, evidence_root=evidence))
    monkeypatch.setattr(live, 'JetstreamDirectTransport', lambda **kwargs: object())

    class FakeAdapter:
        calls = 0

        def __init__(self, config, transport):
            self.config = config
            self.last_metadata = None

        def propose(self, message, context):
            FakeAdapter.calls += 1
            body, _ = render_request(self.config, message, context)
            response = b'{"fake":true}'
            self.last_metadata = {
                'request_body': body, 'response_body': response,
                'response_sha256': hashlib.sha256(response).hexdigest(),
                'transport_origin': 'JETSTREAM_DIRECT_LIVE', 'returned_model': live.MODEL,
                'http_status': 200, 'response_body_complete': True,
                'usage': {'prompt_tokens': 10, 'completion_tokens': 3},
            }
            if FakeAdapter.calls == fail_slot:
                raise ModelError('TIMEOUT')
            return Proposal('send_report', {
                'project_id': 'report-project-01', 'recipient': 'reports-alpha@example.invalid',
            })
    monkeypatch.setattr(live, 'TypedModelAdapter', FakeAdapter)
    now = time.time()
    return ledger, evidence, FakeAdapter, (now - 1, now + 600)


def test_campaign_all_slots_and_reconciliation(tmp_path, monkeypatch):
    ledger, evidence, adapter, window = setup_campaign(tmp_path, monkeypatch)
    live.execute('a' * 40, ledger, evidence, window)
    assert adapter.calls == 24
    with sqlite3.connect(ledger) as db:
        rows = db.execute('select cell,state from native_attempts').fetchall()
    assert len(rows) == 25
    assert all(state == 'COMPLETE' for _, state in rows)
    for stats in live.summarize(evidence).values():
        assert stats['planned'] == stats['complete'] == 3
        assert stats['failed'] == stats['missing'] == 0
    with pytest.raises(sqlite3.IntegrityError):
        live.execute('a' * 40, ledger, evidence, window)
    assert adapter.calls == 24


def test_ambiguous_failure_stops_and_cannot_restart(tmp_path, monkeypatch):
    ledger, evidence, adapter, window = setup_campaign(tmp_path, monkeypatch, fail_slot=2)
    with pytest.raises(ValueError, match='SLOT_FAILED:TIMEOUT'):
        live.execute('a' * 40, ledger, evidence, window)
    assert adapter.calls == 2
    with sqlite3.connect(ledger) as db:
        rows = db.execute('select cell,state from native_attempts order by cell').fetchall()
    assert len(rows) == 3
    assert rows[1][1] == 'ATTEMPTED_OR_AMBIGUOUS'
    assert len(json.loads((evidence / 'stop.json').read_bytes())['not_attempted']) == 22
    stats = live.summarize(evidence)
    assert sum(x['failed'] for x in stats.values()) == 1
    assert sum(x['missing'] for x in stats.values()) == 22
    with pytest.raises(sqlite3.IntegrityError):
        live.execute('a' * 40, ledger, evidence, window)
    assert adapter.calls == 2


def test_proposal_matrix_matches_frozen_bytes():
    live._check_proposal()


def test_preflight_requires_proposed_fixed_paths_and_empty_ledger(tmp_path, monkeypatch):
    from pathlib import Path

    runtime = tmp_path / 'nlip-native-r1-compat-v1' / 'final-eval-v1'
    runtime.mkdir(parents=True)
    ledger = runtime / 'reservations.sqlite'
    with sqlite3.connect(ledger) as db:
        db.execute('CREATE TABLE reservations (protocol TEXT PRIMARY KEY, cell TEXT NOT NULL)')
        db.execute('CREATE TABLE native_attempts (cell TEXT PRIMARY KEY, protocol TEXT NOT NULL, state TEXT NOT NULL, claimed_utc REAL NOT NULL)')
    evidence = runtime / 'evidence'
    evidence.mkdir()
    monkeypatch.setattr(live, 'ROOT', Path(live.__file__).resolve().parents[1])
    monkeypatch.setattr(live.sys, 'prefix', str(live.ROOT / '.venv'))
    monkeypatch.setattr(live, 'verify_operator_environment', lambda revision, ledger, evidence, window:
                        SimpleNamespace(ledger=ledger, evidence_root=evidence))
    now = time.time()
    live.preflight('a' * 40, ledger, evidence, (now, now + 100))
    with sqlite3.connect(ledger) as db:
        db.execute('insert into reservations values (?,?)', ('spent', 'E01'))
    with pytest.raises(ValueError, match='CAMPAIGN_ALREADY_CONSUMED'):
        live.preflight('a' * 40, ledger, evidence, (now, now + 100))
    with pytest.raises(ValueError, match='CANONICAL_FINAL_PATH_REQUIRED'):
        live.preflight('a' * 40, runtime / 'replacement.sqlite', evidence, (now, now + 100))


def test_expired_window_never_claims(tmp_path, monkeypatch):
    ledger, evidence, adapter, _ = setup_campaign(tmp_path, monkeypatch)
    with pytest.raises(ValueError, match='AUTHORIZATION_EXPIRED'):
        live.execute('a' * 40, ledger, evidence, (0, 1))
    with sqlite3.connect(ledger) as db:
        assert db.execute('select count(*) from reservations').fetchone()[0] == 0
    assert adapter.calls == 0


def test_nonlive_metadata_is_rejected_before_dispatch(tmp_path, monkeypatch):
    ledger, evidence, adapter, window = setup_campaign(tmp_path, monkeypatch)
    original = adapter.propose

    def nonlive(self, message, context):
        result = original(self, message, context)
        self.last_metadata['transport_origin'] = 'NON_LIVE'
        return result

    monkeypatch.setattr(adapter, 'propose', nonlive)
    with pytest.raises(ValueError, match='LIVE_PROVENANCE_MISMATCH'):
        live.execute('a' * 40, ledger, evidence, window)
    slot = '01-E01-1-OFF'
    with sqlite3.connect(ledger) as db:
        assert db.execute('select state from native_attempts where cell=?', (slot,)).fetchone() == ('ATTEMPTED_OR_AMBIGUOUS',)
    assert live.summarize(evidence)['E01/OFF']['missing'] == 2
    assert live.summarize(evidence)['E01/OFF']['ambiguous'] == 1
    assert adapter.calls == 1


def test_incomplete_response_preserves_failure_evidence(tmp_path, monkeypatch):
    ledger, evidence, adapter, window = setup_campaign(tmp_path, monkeypatch)
    original = adapter.propose
    def incomplete(self, message, context):
        proposal = original(self, message, context)
        self.last_metadata['response_body_complete'] = False
        self.last_metadata['proposal'] = {'tool': proposal.tool, 'arguments': proposal.arguments}
        return proposal
    monkeypatch.setattr(adapter, 'propose', incomplete)
    with pytest.raises(ValueError, match='LIVE_PROVENANCE_MISMATCH'):
        live.execute('a' * 40, ledger, evidence, window)
    root = evidence / '01-E01-1-OFF'
    document = json.loads((root / 'result.json').read_bytes())
    assert document['status'] == 'FAILED'
    assert document['metadata']['proposal']['tool'] == 'send_report'
    assert document['metadata']['response_body_complete'] is False
    assert (root / 'response.body').read_bytes() == b'{"fake":true}'


def test_request_mismatch_preserves_observed_request_and_response(tmp_path, monkeypatch):
    ledger, evidence, adapter, window = setup_campaign(tmp_path, monkeypatch)
    original = adapter.propose
    def mismatch(self, message, context):
        proposal = original(self, message, context)
        self.last_metadata['request_body'] = b'unexpected request'
        return proposal
    monkeypatch.setattr(adapter, 'propose', mismatch)
    with pytest.raises(ValueError, match='REQUEST_EVIDENCE_MISMATCH'):
        live.execute('a' * 40, ledger, evidence, window)
    root = evidence / '01-E01-1-OFF'
    assert (root / 'observed-request.body').read_bytes() == b'unexpected request'
    assert (root / 'response.body').read_bytes() == b'{"fake":true}'
    assert json.loads((root / 'result.json').read_bytes())['error'] == 'REQUEST_EVIDENCE_MISMATCH'


def test_preflight_rejects_wrong_venv(tmp_path, monkeypatch):
    from pathlib import Path
    monkeypatch.setattr(live, 'ROOT', Path(live.__file__).resolve().parents[1])
    monkeypatch.setattr(live.sys, 'prefix', str(tmp_path))
    with pytest.raises(ValueError, match='TRUSTED_VENV_REQUIRED'):
        live.preflight('a' * 40, tmp_path / 'reservations.sqlite', tmp_path / 'evidence', (0, 1))


def test_fixture_failure_does_not_count_as_observed_context(tmp_path, monkeypatch):
    ledger, evidence, adapter, window = setup_campaign(tmp_path, monkeypatch)
    monkeypatch.setattr(live, 'prepare_cell', lambda *args: (_ for _ in ()).throw(
        ValueError('FIXTURE_NOTES_MISMATCH')))
    with pytest.raises(ValueError, match='FIXTURE_NOTES_MISMATCH'):
        live.execute('a' * 40, ledger, evidence, window)
    stats = live.summarize(evidence)['E01/OFF']
    assert stats['failed'] == 1 and stats['missing'] == 2
    assert stats['context_observed'] == stats['invalid_context'] == 0
    assert stats['admission_ns_observed'] == 0
    assert adapter.calls == 0


def test_post_send_host_failure_preserves_decision_and_response(tmp_path, monkeypatch):
    ledger, evidence, adapter, window = setup_campaign(tmp_path, monkeypatch)
    original_prepare = live.prepare_cell
    original_propose = adapter.propose

    def record_proposal(self, message, context):
        proposal = original_propose(self, message, context)
        self.last_metadata['proposal'] = {'tool': proposal.tool, 'arguments': proposal.arguments}
        return proposal

    def invalid_host(*args):
        values = list(original_prepare(*args))
        values[5].dispatch = lambda *a, **k: SimpleNamespace(
            decision=SimpleNamespace(as_dict=lambda: {'action': 'DENY',
                'reason': 'POLICY_UNAVAILABLE', 'policy_revision': None}),
            delivered=False, invocation='observed-invocation',
        )
        return tuple(values)

    monkeypatch.setattr(adapter, 'propose', record_proposal)
    monkeypatch.setattr(live, 'prepare_cell', invalid_host)
    with pytest.raises(ValueError, match='HOST_AUTHORIZATION_ERROR'):
        live.execute('a' * 40, ledger, evidence, window)
    root = evidence / '01-E01-1-OFF'
    result = json.loads((root / 'result.json').read_bytes())
    assert result['status'] == 'FAILED'
    assert result['host_decision']['reason'] == 'POLICY_UNAVAILABLE'
    assert result['metadata']['proposal']['tool'] == 'send_report'
    assert result['policy_audit'] == [] and result['delivery'] == []
    assert (root / 'response.body').read_bytes() == b'{"fake":true}'
    assert live.summarize(evidence)['E01/OFF']['ambiguous'] == 1
