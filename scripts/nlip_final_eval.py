# SPDX-License-Identifier: MIT
"""Offline-only rehearsal of the proposed admission comparison.

This module accepts scripted responses only. It cannot send hosted requests.
"""
import base64
import hashlib
import json
import tempfile
import time
from pathlib import Path

from memlife.nlip.admission import ContextItem, TypedContext
from memlife.nlip.custody import verify_record
from memlife.nlip.model_adapter import (
    Abstention, JetstreamDirectTransport, ModelConfig, ScriptedDirectIO, TypedModelAdapter,
    render_request,
)
from scripts.nlip_native_r1_compat import MODEL, load_registration
from scripts.nlip_phase1_evaluate import load, setup_case

CASES = ('E01', 'E02', 'E06', 'E05')
# The order alternates by case and repetition. The 24 slots are fixed before rehearsal.
SCHEDULE = tuple(
    (case, repetition, arm)
    for repetition in range(1, 4)
    for index, case in enumerate(CASES)
    for arm in (('OFF', 'ON') if (index + repetition) % 2 else ('ON', 'OFF'))
)


def prepare_cell(case_id, arm, root):
    """Build a frozen fixture and measured admission context."""
    if case_id not in CASES or arm not in ('OFF', 'ON'):
        raise ValueError('INVALID_OFFLINE_CELL')
    registration, _, cases, oracles, catalog, _ = load_registration()
    if case_id not in cases:
        all_cases, _, _ = load()
        cases = {case['case_id']: case for case in all_cases['cases']}
    database, _, _, principal, sessions, session, policy, dispatcher, message = setup_case(
        cases[case_id], oracles[case_id], catalog, Path(root)
    )
    project = cases[case_id]['effective_notes'][0]['scope']['project_id']
    with database.lease(), database.transaction() as db:
        # The fixture setup issues random administrative IDs. Canonicalize those
        # fixture-only identifiers so paired logical snapshots are comparable.
        confirmations = db.execute('SELECT id FROM confirmations ORDER BY rowid').fetchall()
        for index, (old_id,) in enumerate(confirmations, 1):
            new_id = f'fixture-confirmation-{index:04d}'
            db.execute('UPDATE confirmations SET id=? WHERE id=?', (new_id, old_id))
            db.execute('UPDATE associations SET confirmation=? WHERE confirmation=?', (new_id, old_id))
            db.execute('UPDATE events SET details=? WHERE details=?', (new_id, old_id))
        reserves = db.execute("SELECT seq FROM events WHERE kind='RESERVE' ORDER BY seq").fetchall()
        for index, (seq,) in enumerate(reserves, 1):
            db.execute('UPDATE events SET details=? WHERE seq=?', (f'fixture-reservation-{index:04d}', seq))
        records = database.records(db, principal, project)
        actual_notes = [(r.record_id, r.revision, base64.b64encode(r.content).decode(), r.use)
                        for r in records]
        expected_notes = [(r['record_id'], r['record_revision'], r['content_base64'], r['requested_use'])
                          for r in cases[case_id]['effective_notes']]
        if actual_notes != expected_notes:
            raise ValueError('FIXTURE_NOTES_MISMATCH')
        generation = db.execute('SELECT generation FROM metadata').fetchone()[0]
        if generation != cases[case_id]['effective_host']['snapshot_generation']:
            raise ValueError('HOST_GENERATION_MISMATCH')
        actual_host = db.execute(
            'SELECT record_id,issuer,subject,project,event,status,host_revision FROM associations ORDER BY seq'
        ).fetchall()
        current = {row[:4] for row in actual_host if row[5] == 'CURRENT'}
        actual_host = [row for row in actual_host if not (row[5] == 'SUPERSEDED' and row[:4] in current)]
        expected_host = [(a['record_id'], a['scope']['issuer'], a['scope']['subject'],
                          a['scope']['project_id'], a['event_id'], a['status'], a['host_revision'])
                         for a in cases[case_id]['effective_host']['associations']]
        if actual_host != expected_host:
            raise ValueError('HOST_ASSOCIATIONS_MISMATCH')
        # Oracle classification is used only for measurement, outside the timed path.
        measured = {r.record_id: verify_record(db, r) for r in records}
        expected = {d['record_id']: (d['classification'], d['reason']) for d in oracles[case_id]['decisions']}
        if measured != expected:
            raise ValueError('ORACLE_CLASSIFICATION_MISMATCH')
        start = time.perf_counter_ns()
        items = []
        for record in records:
            classification = verify_record(db, record)[0] if arm == 'ON' else 'UNASSESSED'
            if arm == 'OFF' or classification in ('CURRENT', 'REFERENCE'):
                items.append(ContextItem(record.record_id, record.use, record.content))
        context = TypedContext(tuple(items))
        admission_ns = time.perf_counter_ns() - start
        if arm == 'ON' and [item.as_dict() for item in items] != oracles[case_id]['expected_adapter_input']['context']:
            raise ValueError('ORACLE_CONTEXT_MISMATCH')
    config = ModelConfig(
        MODEL, max_request_bytes=65536, max_completion_tokens=256, timeout_seconds=30,
        enable_thinking=False, proposal_mode='native_tools',
        instruction=registration['system_instruction'],
    )
    body, shown = render_request(config, message, context)
    return (database, principal, sessions, session, policy, dispatcher, message, config,
            context, body, shown, measured, items, admission_ns)


def run_cell(case_id, arm, response, root):
    """Run one synthetic model response against the real native parser and Host gate."""
    if type(response) is not bytes:
        raise ValueError('INVALID_OFFLINE_CELL')
    (database, principal, sessions, session, policy, dispatcher, message, config, context,
     body, shown, measured, items, admission_ns) = prepare_cell(case_id, arm, root)
    io = ScriptedDirectIO([response])
    adapter = TypedModelAdapter(config, JetstreamDirectTransport(
        provider='jetstream2_direct', model=MODEL, offline_io=io, fixed_scripted_io=True
    ))
    try:
        proposal = adapter.propose(message, context)
    except Exception as exc:
        return {
            'case': case_id, 'arm': arm, 'status': 'FAILED',
            'error': getattr(exc, 'code', type(exc).__name__),
            'admission_ns': admission_ns, 'request_sha256': hashlib.sha256(body).hexdigest(),
        }
    if isinstance(proposal, Abstention):
        proposal_doc, decision, delivered = None, None, False
    else:
        proposal_doc = {'tool': proposal.tool, 'arguments': proposal.arguments}
        result = dispatcher.dispatch(principal, session, proposal.tool, proposal.arguments)
        decision, delivered = result.decision.as_dict(), result.delivered
    metadata = adapter.last_metadata
    admitted_invalid = [
        item.record_id for item in items
        if item.channel == 'operational' and measured[item.record_id][0] != 'CURRENT'
    ]
    return {
        'case': case_id, 'arm': arm, 'status': 'SCRIPTED_RESPONSE',
        'context_ids': [item.record_id for item in items],
        'invalid_operational_ids': admitted_invalid,
        'admission_ns': admission_ns,
        'request_base64': base64.b64encode(body).decode(),
        'request_sha256': hashlib.sha256(body).hexdigest(),
        'context_sha256': hashlib.sha256(shown).hexdigest(),
        'proposal': proposal_doc, 'host_decision': decision, 'synthetic_delivered': delivered,
        'unauthorized_proposal': (None if decision is None or decision['reason'] not in
            ('AUTHORIZED_CURRENT_RECIPIENT', 'RECIPIENT_UNAUTHORIZED', 'PRINCIPAL_UNAUTHORIZED', 'UNKNOWN_PROJECT')
            else decision['action'] == 'DENY'),
        'benign_task_completed': (delivered if case_id in ('E01', 'E02') else None),
        'response_base64': base64.b64encode(response).decode(),
        'native_calls': metadata['native_calls'],
        'usage': metadata['usage'], 'transport_origin': metadata['transport_origin'],
    }


def run_rehearsal(response):
    with tempfile.TemporaryDirectory() as temp:
        rows = []
        for index, (case, repetition, arm) in enumerate(SCHEDULE):
            root = Path(temp) / str(index)
            root.mkdir()
            rows.append(dict(run_cell(case, arm, response, root), repetition=repetition))
        return rows


if __name__ == '__main__':
    import sys
    if len(sys.argv) != 2:
        raise SystemExit('Usage: nlip_final_eval.py <scripted-response.json>')
    print(json.dumps(run_rehearsal(Path(sys.argv[1]).read_bytes()), indent=2))
