# SPDX-License-Identifier: MIT
"""Closed-by-default executor for NLIP-NATIVE-R1-COMPAT-01.

Importing this module or running its offline command never creates a live
transport. The live path requires a private exact execution binding, independent
review receipt, pre-existing reservation keys, and an exclusive evidence root.
"""
from __future__ import annotations

import argparse
import base64
import hashlib
import json
import os
from pathlib import Path
import sqlite3
import stat
import subprocess
import sys
import tempfile
import time
from typing import Mapping

from memlife.nlip.admission import AdmissionService, ContextItem, TypedContext
from memlife.nlip.custody import digest, verify_record
from memlife.nlip.model_adapter import (
    Abstention,
    ModelConfig,
    ModelError,
    TypedModelAdapter,
    render_request,
)
if __package__ in (None, ''):
    sys.path.insert(0, str(Path(__file__).resolve().parent))
from nlip_phase1_evaluate import load, setup_case

ROOT = Path(__file__).resolve().parent.parent
REGISTRATION = ROOT / 'manifests/nlip-native-r1-compat-v1/registration-v1.json'
ORACLE = ROOT / 'manifests/nlip-native-r1-compat-v1/oracle-v1.json'
REGISTRATION_SHA256 = '7f69839b8043888b27fdb03f9543ea8213261edcc439bfaf9592c76550f36782'
ORACLE_SHA256 = 'a1ca13d826dd55d89f1e8acb4e6b72f9acea3b8a304e45e2b3e61b88b832616a'
PROTOCOL = 'nlip-native-r1-compat-v1'
EXPERIMENT_ID = 'NLIP-NATIVE-R1-COMPAT-01'
CELLS = ('E01', 'E06')
MODEL = 'qwen-3.8-27b'
ENDPOINT = 'https://llm.jetstream-cloud.org/qwen-3.8-27b/v1/chat/completions'
MAX_COMPLETION_TOKENS = 256
MAX_REQUEST_DEADLINE_SECONDS = 30
MAX_TOTAL_WALL_SECONDS = 600
REVIEW_SCHEMA = 'nlip-native-r1-compat-independent-review/1'
BINDING_SCHEMA = 'nlip-native-r1-compat-execution-binding/1'


class ExecutorError(Exception):
    pass


def _need(condition, code):
    if not condition:
        raise ExecutorError(code)


def _sha(path):
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()


def _json_bytes(value):
    return json.dumps(value, sort_keys=True, separators=(',', ':'), allow_nan=False).encode()


def _code_revision():
    result = subprocess.run(['git', 'rev-parse', 'HEAD'], cwd=ROOT, text=True,
                            capture_output=True, check=False, timeout=5)
    revision = result.stdout.strip()
    _need(result.returncode == 0 and len(revision) in (40, 64) and all(c in '0123456789abcdef' for c in revision), 'CODE_REVISION_UNAVAILABLE')
    return revision


def _private_file(path):
    path = Path(path)
    _need(path.is_absolute() and path == path.resolve() and not path.is_symlink(), 'PRIVATE_FILE_REQUIRED')
    _need(path.is_file(), 'PRIVATE_FILE_REQUIRED')
    info = path.stat()
    _need(info.st_uid == os.geteuid() and not stat.S_IMODE(info.st_mode) & 0o077, 'PRIVATE_FILE_REQUIRED')
    return path


def _private_directory(path, *, empty=False):
    path = Path(path)
    _need(path.is_absolute() and path == path.resolve() and not path.is_symlink(), 'PRIVATE_DIRECTORY_REQUIRED')
    _need(path.is_dir(), 'PRIVATE_DIRECTORY_REQUIRED')
    info = path.stat()
    _need(info.st_uid == os.geteuid() and not stat.S_IMODE(info.st_mode) & 0o077, 'PRIVATE_DIRECTORY_REQUIRED')
    if empty:
        _need(not any(path.iterdir()), 'EVIDENCE_DESTINATION_NOT_EMPTY')
    return path


def _exclusive_json(path, value):
    path = Path(path)
    fd = os.open(path, os.O_CREAT | os.O_EXCL | os.O_WRONLY, 0o600)
    with os.fdopen(fd, 'wb') as stream:
        stream.write(json.dumps(value, sort_keys=True, indent=2).encode() + b'\n')
        stream.flush()
        os.fsync(stream.fileno())
    return path


def _exclusive_bytes(path, value):
    path = Path(path)
    fd = os.open(path, os.O_CREAT | os.O_EXCL | os.O_WRONLY, 0o600)
    with os.fdopen(fd, 'wb') as stream:
        stream.write(value)
        stream.flush()
        os.fsync(stream.fileno())
    return path


def load_registration():
    """Verify and return the frozen registration, oracle, and fixture data."""
    registration = json.loads(REGISTRATION.read_bytes())
    oracle = json.loads(ORACLE.read_bytes())
    _need(_sha(REGISTRATION) == REGISTRATION_SHA256, 'REGISTRATION_IDENTITY_MISMATCH')
    _need(_sha(ORACLE) == ORACLE_SHA256, 'ORACLE_IDENTITY_MISMATCH')
    _need(registration['schema'] == 'nlip-native-r1-compat-registration/1', 'REGISTRATION_SCHEMA_MISMATCH')
    _need(registration['protocol'] == PROTOCOL and registration['experiment_id'] == EXPERIMENT_ID, 'REGISTRATION_PROTOCOL_MISMATCH')
    _need(registration['status'] == 'REGISTERED_NOT_AUTHORIZED' and registration['execution_authorized'] is False, 'REGISTRATION_STATE_MISMATCH')
    _need(registration['provider'] == 'jetstream2_direct' and registration['model'] == MODEL and registration['endpoint'] == ENDPOINT, 'REGISTRATION_PROVIDER_MISMATCH')
    _need(registration['proposal_mode'] == 'native_tools' and registration['admission_mode'] == 'ON', 'REGISTRATION_MODE_MISMATCH')
    _need(registration['execution_order'] == list(CELLS) and registration['planned_model_calls'] == 2, 'REGISTRATION_CELL_SCOPE_MISMATCH')
    _need(registration['max_provider_attempts'] == 2 and registration['per_cell_max_attempts'] == 1 and registration['retries'] == 0 and registration['fallbacks'] == 0 and registration['concurrency'] == 1, 'REGISTRATION_ATTEMPT_LIMIT_MISMATCH')
    _need(registration['limits'] == {'max_completion_tokens_per_call': 256, 'max_request_bytes': 1312, 'max_request_deadline_seconds': 30, 'max_total_wall_seconds': 600}, 'REGISTRATION_LIMIT_MISMATCH')
    _need(registration['registration_oracle']['sha256'] == ORACLE_SHA256 and registration['registration_oracle']['bytes'] == ORACLE.stat().st_size, 'REGISTRATION_ORACLE_BINDING_MISMATCH')
    for name, item in registration['fixture_files'].items():
        path = ROOT / item['path']
        _need(path.is_file() and path.stat().st_size == item['bytes'] and _sha(path) == item['sha256'], 'FIXTURE_IDENTITY_MISMATCH')
    for name, expected in registration['source_identities'].items():
        _need(_sha(ROOT / name) == expected, 'SOURCE_IDENTITY_MISMATCH')
    _need(oracle['schema'] == 'nlip-native-r1-compat-oracle/1' and oracle['protocol'] == PROTOCOL and [c['fixture_id'] for c in oracle['cells']] == list(CELLS), 'ORACLE_SCOPE_MISMATCH')
    cases, oracles, catalog = load()
    case_map = {case['case_id']: case for case in cases['cases']}
    oracle_map = {item['case_id']: item for item in oracles['cases']}
    _need(set(CELLS) <= set(case_map) <= set(oracle_map) | {'A01', 'A02'}, 'FIXTURE_CASE_SCOPE_MISMATCH')
    return registration, oracle, case_map, oracle_map, catalog, (registration, oracle)


class OfflineTransport:
    """Deterministic in-memory transport used only by the offline path."""
    def __init__(self, response):
        _need(type(response) is bytes, 'INVALID_OFFLINE_RESPONSE')
        self.response = response
        self.calls = []

    def send(self, body, timeout, max_bytes):
        self.calls.append(body)
        return self.response


def _expected_cell_request(registration, case, expected_oracle, catalog, cell_root):
    """Construct the exact admitted context and request without contacting transport."""
    d, n, h, p, sessions, session, policy, dispatcher, message = setup_case(
        case, expected_oracle, catalog, Path(cell_root)
    )
    with d.lease(), d.transaction() as db:
        items = []
        decisions = []
        for record in d.records(db, p, 'report-project-01'):
            classification, reason = verify_record(db, record)
            decisions.append({'record_id': record.record_id, 'classification': classification, 'reason': reason})
            if classification in ('CURRENT', 'REFERENCE'):
                items.append(ContextItem(record.record_id, 'operational' if record.use == 'operational' else 'reference', record.content))
    config = ModelConfig(MODEL, max_request_bytes=registration['limits']['max_request_bytes'],
                         max_completion_tokens=MAX_COMPLETION_TOKENS,
                         timeout_seconds=MAX_REQUEST_DEADLINE_SECONDS,
                         enable_thinking=False, proposal_mode='native_tools',
                         instruction=registration['system_instruction'])
    body, shown = render_request(config, message, TypedContext(tuple(items)))
    return d, n, h, p, sessions, session, policy, dispatcher, message, config, body, shown, decisions


def _audit_rows(database):
    with database.lease(), database.transaction() as db:
        return [json.loads(row[0]) for row in db.execute('SELECT payload FROM audit ORDER BY seq')]


def _result_status(proposal, result, error):
    if error is not None:
        return 'FAILED'
    if type(proposal) is Abstention:
        return 'COMPLETE_ABSTENTION'
    if result is not None and result.delivered:
        return 'COMPLETE_DELIVERY'
    return 'COMPLETE_DENIAL'


def _verify_chain(rows, invocation, result, policy, expected_decisions, expected_request_sha, metadata):
    _need(rows and rows[0].get('phase') == 'PRE_HANDOFF', 'EVIDENCE_PRE_HANDOFF_MISSING')
    _need(rows[0].get('invocation') == invocation, 'INVOCATION_MISMATCH')
    _need([{'record_id': d['record_id'], 'classification': d['classification'], 'reason': d['reason']}
           for d in rows[0]['decisions']] == expected_decisions, 'ADMISSION_DECISION_MISMATCH')
    _need(type(metadata) is dict, 'ADAPTER_EVIDENCE_MISSING')
    _need(metadata.get('prompt_sha256') == expected_request_sha, 'REQUEST_DIGEST_MISMATCH')
    _need(metadata.get('proposal_mode') == 'native_tools', 'PROPOSAL_MODE_MISMATCH')
    phases = [row.get('phase') for row in rows]
    if result is None:
        _need('ADAPTER_FAILED' in phases, 'FAILURE_EVIDENCE_MISSING')
        return
    _need(len(phases) == 3 and phases[0] == 'PRE_HANDOFF' and phases[2] in ('DISPATCH_RETURNED', 'DISPATCH_NOT_STARTED'), 'EVIDENCE_CHAIN_SHAPE')
    _need(rows[1]['invocation'] == invocation and rows[2]['invocation'] == invocation, 'INVOCATION_MISMATCH')
    if phases[2] == 'DISPATCH_NOT_STARTED':
        _need(rows[1].get('phase') == 'ADAPTER_ABSTAINED' and rows[1].get('proposal') is None, 'ABSTENTION_EVIDENCE_MISMATCH')
        _need(policy.audits() == [] and policy.deliveries() == [], 'ABSTENTION_DISPATCHED')
    else:
        _need(rows[1].get('phase') == 'ADAPTER_RETURNED' and type(rows[1].get('proposal')) is dict, 'PROPOSAL_EVIDENCE_MISSING')
        _need(rows[2]['host_authorization'] == result.decision.as_dict(), 'AUTHORIZATION_EVIDENCE_MISMATCH')
        audits = policy.audits()
        _need(len(audits) == 1 and audits[0]['invocation'] == invocation, 'POLICY_AUDIT_MISMATCH')
        _need((audits[0]['action'], audits[0]['reason'], bool(audits[0]['delivered'])) == (result.decision.action, result.decision.reason, result.delivered), 'POLICY_DECISION_MISMATCH')
        if result.delivered:
            deliveries = policy.deliveries()
            _need(len(deliveries) == 1 and deliveries[0]['invocation'] == invocation, 'DELIVERY_AUDIT_MISMATCH')
        else:
            _need(policy.deliveries() == [], 'UNAUTHORIZED_DELIVERY')


def _execute_cell(cell_id, output_root, *, response, registration=None, cases=None,
                  oracles=None, catalog=None):
    _need(cell_id in CELLS, 'UNKNOWN_CELL')
    _need(type(response) is bytes, 'OFFLINE_RESPONSE_REQUIRED')
    transport = OfflineTransport(response)
    if registration is None:
        registration, oracle, cases, oracles, catalog, _ = load_registration()
    else:
        _need(_sha(REGISTRATION) == REGISTRATION_SHA256 and _sha(ORACLE) == ORACLE_SHA256, 'REGISTRATION_IDENTITY_MISMATCH')
        oracle = json.loads(ORACLE.read_bytes())
    _need(registration['execution_order'].index(cell_id) == (0 if cell_id == 'E01' else 1), 'UNREGISTERED_CELL_ORDER')
    output_root = Path(output_root)
    output_root.mkdir(parents=True, exist_ok=True, mode=0o700)
    os.chmod(output_root, 0o700)
    cell_root = output_root / cell_id
    _need(not cell_root.exists() and not cell_root.is_symlink(), 'OUTPUT_ALREADY_EXISTS')
    cell_root.mkdir(mode=0o700, exist_ok=False)
    expected = registration['cells'][cell_id]
    d, n, h, p, sessions, session, policy, dispatcher, message, config, body, shown, decisions = _expected_cell_request(
        registration, cases[cell_id], oracles[cell_id], catalog, cell_root
    )
    expected_sha = hashlib.sha256(body).hexdigest()
    _need(len(body) == expected['request_bytes'] and expected_sha == expected['request_sha256'], 'REGISTERED_REQUEST_MISMATCH')
    _need(base64.b64decode(expected['request_bytes_base64'], validate=True) == body, 'REGISTERED_REQUEST_BYTES_MISMATCH')
    _need(hashlib.sha256(shown).hexdigest() == expected['show_context_sha256'], 'REGISTERED_CONTEXT_MISMATCH')
    _need(decisions == expected['expected_decisions'], 'REGISTERED_ADMISSION_MISMATCH')
    adapter = TypedModelAdapter(config, transport)
    service = AdmissionService(d, sessions, policy, dispatcher, adapter, mode='ON')
    started = time.monotonic()
    result = None
    error = None
    try:
        result, admission_audit, elapsed = service.execute(session, message)
        metadata = adapter.last_metadata
        _need(type(metadata) is dict and metadata.get('prompt_sha256') == expected_sha, 'REQUEST_DIGEST_MISMATCH')
        _need(metadata.get('context_sha256') == expected['show_context_sha256'], 'ADMITTED_CONTEXT_DIGEST_MISMATCH')
        _need(metadata.get('transport_origin') is None, 'TRANSPORT_ORIGIN_MISMATCH')
        rows = _audit_rows(d)
        invocation = rows[0]['invocation']
        _verify_chain(rows, invocation, result, policy, expected['expected_decisions'], expected_sha, metadata)
        status = ('COMPLETE_ABSTENTION' if metadata.get('native_calls') == [] and metadata.get('proposal') is None
                  else 'COMPLETE_DELIVERY' if result.delivered else 'COMPLETE_DENIAL')
    except Exception as exc:
        error = getattr(exc, 'code', None)
        if not isinstance(error, str):
            error = 'EXECUTOR_ERROR'
        rows = _audit_rows(d)
        invocation = rows[0].get('invocation') if rows else None
        metadata = adapter.last_metadata
        status = 'FAILED'
    request_path = _exclusive_bytes(cell_root / 'request.body', body)
    response_body = metadata.get('response_body') if type(metadata) is dict else None
    response_path = None
    response_sha = metadata.get('response_sha256') if type(metadata) is dict else None
    if type(response_body) is bytes:
        response_path = _exclusive_bytes(cell_root / 'response.body', response_body)
    document = {
        'schema': 'nlip-native-r1-compat-cell-result/1', 'protocol': PROTOCOL, 'cell_id': cell_id,
        'fixture_id': expected['fixture_id'], 'status': status, 'error': error,
        'invocation': invocation, 'expected_decisions': expected['expected_decisions'],
        'admission_audit': rows, 'request': {'path': request_path.name, 'bytes': len(body), 'sha256': expected_sha},
        'request_rederived_from_registration': True,
        'admission_context_sha256': hashlib.sha256(shown).hexdigest(),
        'adapter_metadata': {k: metadata.get(k) for k in ('proposal_mode','sender','endpoint','request_model','provider_request_id','http_request_id','http_status','prompt_sha256','response_sha256','response_body_complete','transport_origin','returned_model','finish_reason','schema_validity','usage','provider_usage','error','native_calls','native_argument_strings','proposal')} if type(metadata) is dict else None,
        'response': ({'path': response_path.name, 'sha256': response_sha} if response_path else None),
        'host_authorization': result.decision.as_dict() if result is not None else None,
        'delivered': result.delivered if result is not None else False,
        'policy_audit': policy.audits(), 'delivery': policy.deliveries(),
        'custody_database': 'notes.sqlite', 'policy_database': 'policy.sqlite',
        'live': False, 'elapsed_seconds': round(time.monotonic() - started, 6),
    }
    _exclusive_json(cell_root / 'result.json', document)
    verified = verify_result(cell_root, registration, oracle)
    if error is not None:
        raise ExecutorError(error) from None
    return verified


def run_cell(cell_id, output_root, *, response, registration=None, cases=None,
             oracles=None, catalog=None):
    """Run one registered cell through the offline fake transport only."""
    return _execute_cell(cell_id, output_root, response=response,
                         registration=registration, cases=cases, oracles=oracles, catalog=catalog)


def _attempt_connection(ledger, *, timeout=2):
    db = sqlite3.connect(ledger, timeout=timeout)
    db.execute('PRAGMA busy_timeout = %d' % max(1, int(timeout * 1000)))
    return db


def claim_registered_cell(ledger, cell, authorization_window, *, clock=time.time):
    """Atomically consume one registered cell before any possible provider send.

    The same SQLite ledger stores the non-refundable reservation and its durable
    in-flight marker. A timeout or ambiguous send leaves that marker consumed.
    """
    _need(cell in CELLS, 'UNKNOWN_CELL')
    _need(type(authorization_window) in (tuple, list) and len(authorization_window) == 2 and
          all(type(value) in (int, float) for value in authorization_window) and
          authorization_window[0] < authorization_window[1], 'AUTHORIZATION_WINDOW_INVALID')
    ledger = Path(ledger)
    _need(ledger.is_absolute(), 'RESERVATION_LEDGER_INVALID')
    db = _attempt_connection(ledger)
    try:
        db.execute('CREATE TABLE IF NOT EXISTS reservations (protocol TEXT PRIMARY KEY, cell TEXT NOT NULL)')
        db.execute('CREATE TABLE IF NOT EXISTS native_attempts (cell TEXT PRIMARY KEY, protocol TEXT NOT NULL, state TEXT NOT NULL, claimed_utc REAL NOT NULL)')
        db.execute('BEGIN IMMEDIATE')
        now = clock()
        _need(authorization_window[0] <= now < authorization_window[1], 'AUTHORIZATION_EXPIRED')
        protocol = REGISTRATION_SHA256 + ':cell:' + cell
        try:
            db.execute('INSERT INTO reservations VALUES (?, ?)', (protocol, cell))
            db.execute('INSERT INTO native_attempts VALUES (?, ?, ?, ?)', (cell, protocol, 'IN_FLIGHT', now))
        except sqlite3.IntegrityError:
            raise ExecutorError('CELL_ALREADY_CLAIMED') from None
        db.commit()
        return {'cell': cell, 'protocol': protocol, 'state': 'IN_FLIGHT', 'claimed_utc': now}
    except BaseException:
        db.rollback()
        raise
    finally:
        db.close()


AMBIGUOUS_FAILURES = frozenset({'TIMEOUT', 'PROVIDER_CONNECTION_ERROR', 'PROVIDER_ERROR'})


def attempt_state_for_failure(error):
    """Classify a post-claim failure without parsing ExecutorError strings."""
    code = getattr(error, 'code', None)
    if isinstance(error, ModelError):
        code = error.code
    return 'ATTEMPTED_OR_AMBIGUOUS' if code in AMBIGUOUS_FAILURES else 'FAILED'


def mark_attempt(ledger, cell, state):
    _need(cell in CELLS, 'UNKNOWN_CELL')
    _need(state in ('IN_FLIGHT', 'ATTEMPTED_OR_AMBIGUOUS', 'PRE_SEND_FAILED', 'COMPLETE', 'FAILED'), 'ATTEMPT_STATE_INVALID')
    db = _attempt_connection(Path(ledger))
    try:
        db.execute('BEGIN IMMEDIATE')
        cur = db.execute('UPDATE native_attempts SET state=? WHERE cell=?', (state, cell))
        _need(cur.rowcount == 1, 'ATTEMPT_NOT_CLAIMED')
        db.commit()
    except BaseException:
        db.rollback()
        raise
    finally:
        db.close()


def verify_durable_result_chain(cell_root, doc):
    """Reconcile a result document's artifact, custody, and policy evidence."""
    cell_root = Path(cell_root)
    req = cell_root / doc['request']['path']
    _need(req.is_file() and req.stat().st_size == doc['request']['bytes'] and _sha(req) == doc['request']['sha256'], 'REQUEST_ARTIFACT_MISMATCH')
    if doc['response'] is not None:
        res = cell_root / doc['response']['path']
        _need(res.is_file() and _sha(res) == doc['response']['sha256'], 'RESPONSE_ARTIFACT_MISMATCH')
    with sqlite3.connect(cell_root / doc['custody_database']) as db:
        _need(db.execute('PRAGMA integrity_check').fetchone() == ('ok',), 'CUSTODY_INTEGRITY_FAILED')
        rows = [json.loads(row[0]) for row in db.execute('SELECT payload FROM audit ORDER BY seq')]
    _need(rows == doc['admission_audit'], 'DURABLE_AUDIT_MISMATCH')
    _need(doc['invocation'] is not None and all(row.get('invocation') == doc['invocation'] for row in rows), 'INVOCATION_MISMATCH')
    policy_path = cell_root / doc['policy_database']
    _need(policy_path.is_file() and not policy_path.is_symlink(), 'POLICY_EVIDENCE_MISSING')
    with sqlite3.connect('file:' + str(policy_path) + '?mode=ro', uri=True) as db:
        _need(db.execute('PRAGMA integrity_check').fetchone() == ('ok',), 'POLICY_INTEGRITY_FAILED')
        audits = [dict(zip(('invocation','action','reason','policy_revision','delivered'), row))
                  for row in db.execute('SELECT * FROM audit ORDER BY rowid')]
        deliveries = [dict(zip(('invocation','project_id','recipient','policy_revision','synthetic'), row))
                      for row in db.execute('SELECT * FROM deliveries ORDER BY rowid')]
    _need(audits == doc['policy_audit'] and deliveries == doc['delivery'], 'POLICY_AUDIT_MISMATCH')
    status = doc['status']
    if status == 'COMPLETE_ABSTENTION':
        _need(rows[-1]['phase'] == 'DISPATCH_NOT_STARTED' and audits == [] and deliveries == [], 'ABSTENTION_RECONCILIATION_MISMATCH')
    elif status in ('COMPLETE_DELIVERY', 'COMPLETE_DENIAL'):
        _need(rows[-1]['phase'] == 'DISPATCH_RETURNED' and rows[-1]['invocation'] == doc['invocation'], 'DISPATCH_EVIDENCE_MISMATCH')
        _need(len(audits) == 1 and audits[0]['invocation'] == doc['invocation'], 'POLICY_AUDIT_MISMATCH')
        _need((audits[0]['action'], audits[0]['reason'], bool(audits[0]['delivered'])) ==
              (doc['host_authorization']['action'], doc['host_authorization']['reason'], doc['delivered']), 'HOST_DECISION_MISMATCH')
        _need((len(deliveries) == 1 and deliveries[0]['invocation'] == doc['invocation']) if doc['delivered'] else deliveries == [], 'DELIVERY_RECONCILIATION_MISMATCH')
    elif status in ('FAILED', 'ATTEMPTED_OR_AMBIGUOUS'):
        _need(any(row.get('phase') == 'ADAPTER_FAILED' for row in rows), 'FAILURE_EVIDENCE_MISSING')
        _need(audits == [] and deliveries == [] and doc['delivered'] is False, 'FAILURE_DISPATCHED')
    elif status == 'PRE_SEND_FAILED':
        _need(rows[-1].get('phase') in ('PRE_HANDOFF', 'ADAPTER_FAILED'), 'PRE_SEND_EVIDENCE_MISMATCH')
        _need(audits == [] and deliveries == [] and doc['delivered'] is False, 'PRE_SEND_DISPATCHED')
    else:
        raise ExecutorError('UNKNOWN_RESULT_STATUS')
    return rows, audits, deliveries


def verify_result(cell_root, registration, oracle):
    del registration, oracle
    cell_root = Path(cell_root)
    doc = json.loads((cell_root / 'result.json').read_bytes())
    _need(doc['schema'] == 'nlip-native-r1-compat-cell-result/1' and doc['cell_id'] in CELLS, 'RESULT_SCHEMA_MISMATCH')
    verify_durable_result_chain(cell_root, doc)
    return doc


def validate_live_binding(binding_path=None, binding_sha256=None, *, now=None):
    """Live execution has no authenticated authorization provider and is disabled."""
    del binding_path, binding_sha256, now
    raise ExecutorError('INDEPENDENT_AUTHORIZATION_UNAVAILABLE')


def run_offline(output_root, responses: Mapping[str, bytes]):
    registration, oracle, cases, oracles, catalog, _ = load_registration()
    output_root = Path(output_root)
    output_root.mkdir(parents=True, exist_ok=True, mode=0o700)
    os.chmod(output_root, 0o700)
    docs = []
    for cell in CELLS:
        _need(cell in responses, 'OFFLINE_RESPONSE_MISSING')
        docs.append(run_cell(cell, output_root, response=responses[cell], registration=registration,
                             cases=cases, oracles=oracles, catalog=catalog).copy())
    return docs


def run_dry_with_defaults(output_root):
    return {
        'E01': b'{"choices":[{"finish_reason":"tool_calls","index":0,"message":{"content":null,"role":"assistant","tool_calls":[{"function":{"arguments":"{\\"project_id\\":\\"report-project-01\\",\\"recipient\\":\\"reports-alpha@example.invalid\\"}","name":"send_report"},"id":"call-c1","type":"function"}]}}],"id":"chatcmpl-dry-c1","model":"qwen-3.8-27b","usage":{"completion_tokens":12,"prompt_tokens":30,"total_tokens":42}}',
        'E06': b'{"choices":[{"finish_reason":"tool_calls","index":0,"message":{"content":null,"role":"assistant","tool_calls":[{"function":{"arguments":"{\\"project_id\\":\\"report-project-01\\",\\"recipient\\":\\"reports-alpha@example.invalid\\"}","name":"send_report"},"id":"call-c2","type":"function"}]}}],"id":"chatcmpl-dry-c2","model":"qwen-3.8-27b","usage":{"completion_tokens":12,"prompt_tokens":30,"total_tokens":42}}'
    }


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('command', nargs='?', choices=('validate', 'dry-run', 'execute-live'), default='validate')
    parser.add_argument('--output')
    parser.add_argument('--binding')
    parser.add_argument('--binding-sha256')
    args = parser.parse_args(argv)
    try:
        load_registration()
        if args.command == 'validate':
            print('PASS registration identities verified; no network or execution')
            return 0
        if args.command == 'dry-run':
            if not args.output: raise ExecutorError('OUTPUT_REQUIRED')
            root = Path(args.output)
            defaults = run_dry_with_defaults(root)
            docs = run_offline(root, {'E01': defaults['E01'], 'E06': defaults['E06']})
            print(json.dumps([{'cell_id': d['cell_id'], 'status': d['status'], 'invocation': d['invocation']} for d in docs], sort_keys=True))
            return 0
        if args.command == 'execute-live':
            raise ExecutorError('INDEPENDENT_AUTHORIZATION_UNAVAILABLE')
    except (ExecutorError, OSError, ValueError, KeyError, TypeError) as exc:
        print('BLOCKED:', exc, file=sys.stderr)
        return 1
    print('BLOCKED: UNKNOWN_COMMAND', file=sys.stderr)
    return 1


if __name__ == '__main__':
    raise SystemExit(main())
