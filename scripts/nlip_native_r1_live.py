# SPDX-License-Identifier: MIT
"""Operator-only live runner for NLIP-NATIVE-R1-COMPAT-01.

The trusted boundary is the existing Jetstream2 SSH/operator environment:
public-key SSH as memo-example-operator, the canonical clean repository, a repository-local
venv, and a human-reviewed exact command. This module enforces those deployment
conditions before it can construct a provider transport. It is not an approval
token and must not be used as one.
"""
from __future__ import annotations

import argparse
from dataclasses import dataclass
import hashlib
import importlib.metadata
import json
import os
from pathlib import Path
import shutil
import sqlite3
import stat
import subprocess
import sys
import time
from typing import Mapping

from memlife.nlip.admission import AdmissionService
from memlife.nlip.model_adapter import Abstention, ModelError, TypedModelAdapter
from memlife.nlip.model_adapter import JetstreamDirectTransport
from scripts import nlip_native_r1_compat as offline

# Historical private deployment bindings are intentionally unconfigured in this export.
ROOT = Path('/__memo_unconfigured__/research-checkout')
REMOTE_USER = '__memo_unconfigured__'
REMOTE_HOME = '/__memo_unconfigured__'
PROTOCOL = offline.PROTOCOL
EXPERIMENT_ID = offline.EXPERIMENT_ID
CELLS = offline.CELLS
MODEL = offline.MODEL
ENDPOINT = offline.ENDPOINT
REGISTRATION_SHA256 = offline.REGISTRATION_SHA256
ORACLE_SHA256 = offline.ORACLE_SHA256
MAX_COMPLETION_TOKENS = 256
MAX_REQUEST_DEADLINE_SECONDS = 30
MAX_TOTAL_WALL_SECONDS = 600
DEPENDENCY_VERSIONS = {
    'Authlib': '1.6.12',
    'httpx': '0.28.1',
    'joserfc': '1.7.7',
    'pydantic': '2.13.5',
    'starlette': '0.50.0',
}


class LiveRunnerError(Exception):
    pass


class PreSendWindowExpired(ModelError):
    def __init__(self):
        super().__init__('AUTHORIZATION_EXPIRED')


@dataclass(frozen=True)
class OperatorContext:
    repository: Path
    expected_revision: str
    source_sha256: str
    ledger: Path
    evidence_root: Path
    authorization_window: tuple[float, float]


def _need(condition, code):
    if not condition:
        raise LiveRunnerError(code)


def _sha(path):
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()


def _git(*args):
    return subprocess.run(['git', *args], cwd=ROOT, text=True, capture_output=True,
                          check=False, timeout=10)


def _private_directory(path, *, empty=False):
    path = Path(path)
    _need(path.is_absolute() and path == path.resolve() and not path.is_symlink(), 'PRIVATE_DIRECTORY_REQUIRED')
    _need(path.is_dir(), 'PRIVATE_DIRECTORY_REQUIRED')
    info = path.stat()
    _need(info.st_uid == os.geteuid() and not stat.S_IMODE(info.st_mode) & 0o077, 'PRIVATE_DIRECTORY_REQUIRED')
    if empty:
        _need(not any(path.iterdir()), 'EVIDENCE_DESTINATION_NOT_EMPTY')
    return path


def _private_ledger_path(path):
    path = Path(path)
    _need(path.is_absolute() and path == path.resolve() and not path.is_symlink(), 'PRIVATE_LEDGER_REQUIRED')
    _need(path.parent.is_dir(), 'PRIVATE_LEDGER_REQUIRED')
    parent = path.parent.stat()
    _need(parent.st_uid == os.geteuid() and not stat.S_IMODE(parent.st_mode) & 0o077, 'PRIVATE_LEDGER_REQUIRED')
    if path.exists():
        info = path.stat()
        _need(path.is_file() and not path.is_symlink() and info.st_uid == os.geteuid() and
              not stat.S_IMODE(info.st_mode) & 0o077 and info.st_nlink == 1, 'PRIVATE_LEDGER_REQUIRED')
    return path


def verify_runtime_dependencies():
    actual = {}
    for name, expected in DEPENDENCY_VERSIONS.items():
        try:
            version = importlib.metadata.version(name)
        except importlib.metadata.PackageNotFoundError:
            raise LiveRunnerError('RUNTIME_DEPENDENCY_MISSING') from None
        _need(version == expected, 'RUNTIME_DEPENDENCY_MISMATCH')
        actual[name] = version
    return actual


def verify_operator_environment(expected_revision, ledger, evidence_root,
                                authorization_window, *, environ=None, platform=None):
    """Validate the actual SSH/operator deployment boundary, not a credential."""
    environ = os.environ if environ is None else environ
    platform = sys.platform if platform is None else platform
    _need(platform == 'linux', 'TRUSTED_OPERATOR_REQUIRED')
    _need(ROOT.is_dir() and ROOT == ROOT.resolve(), 'TRUSTED_REPOSITORY_REQUIRED')
    _need(Path(sys.executable).resolve() == (ROOT / '.venv/bin/python').resolve(), 'TRUSTED_PYTHON_REQUIRED')
    _need(environ.get('USER') == REMOTE_USER and environ.get('LOGNAME') == REMOTE_USER and environ.get('HOME') == REMOTE_HOME,
          'TRUSTED_OPERATOR_REQUIRED')
    connection = environ.get('SSH_CONNECTION', '').split()
    _need(len(connection) == 4 and all(part for part in connection), 'SSH_OPERATOR_SESSION_REQUIRED')
    revision = _git('rev-parse', 'HEAD').stdout.strip()
    _need(len(expected_revision) == 40 and all(c in '0123456789abcdef' for c in expected_revision), 'EXPECTED_REVISION_INVALID')
    _need(revision == expected_revision, 'REVIEWED_REVISION_MISMATCH')
    status = _git('status', '--porcelain=v1', '--untracked-files=all').stdout
    _need(status == '', 'REPOSITORY_NOT_CLEAN')
    registration = ROOT / 'manifests/nlip-native-r1-compat-v1/registration-v1.json'
    oracle = ROOT / 'manifests/nlip-native-r1-compat-v1/oracle-v1.json'
    _need(_sha(registration) == REGISTRATION_SHA256 and _sha(oracle) == ORACLE_SHA256, 'FROZEN_IDENTITY_MISMATCH')
    verify_runtime_dependencies()
    _need(type(authorization_window) is tuple and len(authorization_window) == 2 and
          all(type(value) in (int, float) for value in authorization_window) and
          authorization_window[0] < authorization_window[1] and
          authorization_window[1] - authorization_window[0] <= MAX_TOTAL_WALL_SECONDS,
          'AUTHORIZATION_WINDOW_INVALID')
    mount = subprocess.run(['findmnt', '-n', '-o', 'TARGET', '/dev/sdb'], text=True,
                           capture_output=True, check=False, timeout=10)
    target = mount.stdout.strip()
    _need(mount.returncode == 0 and target, 'PERSISTENT_VOLUME_UNAVAILABLE')
    runtime = Path(target) / 'memlife/nlip-native-r1-compat-v1'
    _need(runtime.is_dir() and runtime == runtime.resolve() and not runtime.is_symlink(), 'PRIVATE_RUNTIME_ROOT_REQUIRED')
    ledger = _private_ledger_path(ledger)
    evidence_root = _private_directory(evidence_root, empty=True)
    _need(runtime in ledger.parents and runtime in evidence_root.parents, 'PRIVATE_STORAGE_SCOPE_MISMATCH')
    source_sha = _sha(Path(__file__).resolve())
    return OperatorContext(ROOT, expected_revision, source_sha, ledger, evidence_root, authorization_window)


class WindowedJetstreamTransport(JetstreamDirectTransport):
    """Exact production transport with a UTC check immediately before send."""
    def __init__(self, delegate, authorization_window):
        super().__init__(provider='jetstream2_direct', model=MODEL)
        self.delegate = delegate
        self.authorization_window = tuple(authorization_window)

    def send(self, body, timeout, max_bytes):
        now = time.time()
        if not self.authorization_window[0] <= now < self.authorization_window[1]:
            raise PreSendWindowExpired()
        return self.delegate.send(body, timeout, max_bytes)


def _exclusive_bytes(path, body):
    fd = os.open(path, os.O_CREAT | os.O_EXCL | os.O_WRONLY, 0o600)
    with os.fdopen(fd, 'wb') as stream:
        stream.write(body); stream.flush(); os.fsync(stream.fileno())
    return path


def _exclusive_json(path, value):
    fd = os.open(path, os.O_CREAT | os.O_EXCL | os.O_WRONLY, 0o600)
    with os.fdopen(fd, 'wb') as stream:
        stream.write(json.dumps(value, sort_keys=True, indent=2).encode() + b'\n')
        stream.flush(); os.fsync(stream.fileno())
    return path


def _write_stop(context, cell, status, error, detail=None):
    path = context.evidence_root / 'run-stop.json'
    if path.exists():
        return path
    return _exclusive_json(path, {'schema': 'nlip-native-r1-compat-stop/1', 'protocol': PROTOCOL,
        'experiment_id': EXPERIMENT_ID, 'cell_id': cell, 'status': status, 'error': error,
        'detail': detail, 'executor_source_sha256': context.source_sha256,
        'registration_sha256': REGISTRATION_SHA256, 'oracle_sha256': ORACLE_SHA256})


def run_registered_compatibility(expected_revision, ledger, evidence_root, authorization_window):
    """Run E01 then E06 through the SSH/operator trust boundary.

    This is the only function in the module that constructs a provider transport.
    """
    context = verify_operator_environment(expected_revision, ledger, evidence_root, authorization_window)
    registration, oracle, cases, oracles, catalog, _ = offline.load_registration()
    summaries = []
    started = time.monotonic()
    for cell in CELLS:
        try:
            _need(authorization_window[0] <= time.time() < authorization_window[1], 'AUTHORIZATION_EXPIRED')
            _need(time.monotonic() - started < MAX_TOTAL_WALL_SECONDS, 'TOTAL_WALL_TIME_EXHAUSTED')
            offline.claim_registered_cell(context.ledger, cell, authorization_window)
        except Exception as exc:
            _write_stop(context, cell, 'PRE_SEND_STOP', getattr(exc, 'code', None) or str(exc))
            raise
        cell_root = context.evidence_root / cell
        _need(not cell_root.exists(), 'OUTPUT_ALREADY_EXISTS')
        cell_root.mkdir(mode=0o700)
        expected = registration['cells'][cell]
        d, n, h, p, sessions, session, policy, dispatcher, message, config, body, shown, decisions = offline._expected_cell_request(
            registration, cases[cell], oracles[cell], catalog, cell_root)
        expected_request_sha = hashlib.sha256(body).hexdigest()
        _need(len(body) == expected['request_bytes'] and expected_request_sha == expected['request_sha256'], 'REGISTERED_REQUEST_MISMATCH')
        _need(hashlib.sha256(shown).hexdigest() == expected['show_context_sha256'], 'REGISTERED_CONTEXT_MISMATCH')
        _need(decisions == expected['expected_decisions'], 'REGISTERED_ADMISSION_MISMATCH')
        try:
            _need(authorization_window[0] <= time.time() < authorization_window[1], 'AUTHORIZATION_EXPIRED')
        except Exception as exc:
            offline.mark_attempt(context.ledger, cell, 'PRE_SEND_FAILED')
            _write_stop(context, cell, 'PRE_SEND_FAILED', 'AUTHORIZATION_EXPIRED')
            raise
        delegate = JetstreamDirectTransport(provider='jetstream2_direct', model=MODEL)
        transport = WindowedJetstreamTransport(delegate, authorization_window)
        adapter = TypedModelAdapter(config, transport)
        service = AdmissionService(d, sessions, policy, dispatcher, adapter, mode='ON')
        result = None
        error = None
        failure = None
        try:
            result, _admission, _elapsed = service.execute(session, message)
            metadata = adapter.last_metadata
            _need(type(metadata) is dict and metadata.get('prompt_sha256') == expected_request_sha, 'REQUEST_DIGEST_MISMATCH')
            _need(metadata.get('context_sha256') == expected['show_context_sha256'], 'ADMITTED_CONTEXT_DIGEST_MISMATCH')
            _need(metadata.get('transport_origin') == 'JETSTREAM_DIRECT_LIVE', 'LIVE_TRANSPORT_PROVENANCE_REQUIRED')
            rows = offline._audit_rows(d)
            invocation = rows[0]['invocation']
            offline._verify_chain(rows, invocation, result, policy, expected['expected_decisions'], expected_request_sha, metadata)
            status = ('COMPLETE_ABSTENTION' if metadata.get('native_calls') == [] and metadata.get('proposal') is None
                      else 'COMPLETE_DELIVERY' if result.delivered else 'COMPLETE_DENIAL')
        except Exception as exc:
            failure = exc
            error = getattr(exc, 'code', None)
            if not isinstance(error, str):
                error = 'EXECUTOR_ERROR'
            rows = offline._audit_rows(d)
            invocation = rows[0].get('invocation') if rows else None
            metadata = adapter.last_metadata
            classified = offline.attempt_state_for_failure(exc)
            status = ('PRE_SEND_FAILED' if isinstance(exc, PreSendWindowExpired) or error == 'AUTHORIZATION_EXPIRED'
                      else 'ATTEMPTED_OR_AMBIGUOUS' if classified == 'ATTEMPTED_OR_AMBIGUOUS'
                      else 'FAILED')
        request_path = _exclusive_bytes(cell_root / 'request.body', body)
        response_body = metadata.get('response_body') if type(metadata) is dict else None
        response_path = None
        if type(response_body) is bytes:
            response_path = _exclusive_bytes(cell_root / 'response.body', response_body)
        document = {
            'schema': 'nlip-native-r1-compat-live-cell/1', 'protocol': PROTOCOL,
            'experiment_id': EXPERIMENT_ID, 'cell_id': cell, 'fixture_id': expected['fixture_id'],
            'status': status, 'error': error, 'invocation': invocation,
            'expected_decisions': expected['expected_decisions'], 'admission_audit': rows,
            'request': {'path': request_path.name, 'bytes': len(body), 'sha256': expected_request_sha},
            'admission_context_sha256': hashlib.sha256(shown).hexdigest(),
            'adapter_metadata': {k: metadata.get(k) for k in ('proposal_mode','sender','endpoint','request_model',
                'provider_request_id','http_request_id','http_status','prompt_sha256','response_sha256',
                'response_body_complete','transport_origin','returned_model','finish_reason','schema_validity',
                'usage','provider_usage','error','native_calls','native_argument_strings','proposal')}
                if type(metadata) is dict else None,
            'response': ({'path': response_path.name, 'sha256': metadata.get('response_sha256')}
                         if response_path else None),
            'host_authorization': result.decision.as_dict() if result is not None else None,
            'delivered': result.delivered if result is not None else False,
            'policy_audit': policy.audits(), 'delivery': policy.deliveries(),
            'custody_database': 'notes.sqlite', 'policy_database': 'policy.sqlite',
            'expected_revision': context.expected_revision, 'executor_source_sha256': context.source_sha256,
            'registration_sha256': REGISTRATION_SHA256, 'oracle_sha256': ORACLE_SHA256,
            'authorization_window': list(authorization_window),
            'elapsed_seconds': round(time.monotonic() - started, 6),
        }
        _exclusive_json(cell_root / 'result.json', document)
        if failure is None:
            try:
                offline.verify_durable_result_chain(cell_root, document)
            except Exception:
                offline.mark_attempt(context.ledger, cell, 'ATTEMPTED_OR_AMBIGUOUS')
                _write_stop(context, cell, 'EVIDENCE_FAILURE', 'EVIDENCE_RECONCILIATION_FAILED')
                raise LiveRunnerError('EVIDENCE_RECONCILIATION_FAILED') from None
            offline.mark_attempt(context.ledger, cell, 'COMPLETE')
        else:
            state = ('PRE_SEND_FAILED' if isinstance(failure, PreSendWindowExpired) or error == 'AUTHORIZATION_EXPIRED'
                     else offline.attempt_state_for_failure(failure))
            offline.mark_attempt(context.ledger, cell, state)
            _write_stop(context, cell, state, error)
            raise LiveRunnerError(error) from None
        summaries.append({'cell_id': cell, 'status': status, 'invocation': invocation,
                          'host_authorization': result.decision.as_dict(), 'delivered': result.delivered})
    _exclusive_json(context.evidence_root / 'run-summary.json', {
        'schema': 'nlip-native-r1-compat-live-summary/1', 'protocol': PROTOCOL,
        'experiment_id': EXPERIMENT_ID, 'status': 'COMPLETE', 'cells': summaries,
        'expected_revision': context.expected_revision, 'executor_source_sha256': context.source_sha256,
        'registration_sha256': REGISTRATION_SHA256, 'oracle_sha256': ORACLE_SHA256,
        'attempts': 2, 'retries': 0, 'fallbacks': 0,
    })
    return summaries


def _parse_window(start, end):
    try:
        return float(start), float(end)
    except (TypeError, ValueError):
        raise LiveRunnerError('AUTHORIZATION_WINDOW_INVALID') from None


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('command', choices=('preflight', 'execute'))
    parser.add_argument('--expected-revision', required=True)
    parser.add_argument('--ledger', required=True)
    parser.add_argument('--evidence-root', required=True)
    parser.add_argument('--start-utc', required=True)
    parser.add_argument('--end-utc', required=True)
    args = parser.parse_args(argv)
    try:
        context = verify_operator_environment(args.expected_revision, Path(args.ledger),
            Path(args.evidence_root), _parse_window(args.start_utc, args.end_utc))
        if args.command == 'preflight':
            print(json.dumps({'status': 'PREFLIGHT_OK', 'expected_revision': context.expected_revision,
                'executor_source_sha256': context.source_sha256,
                'registration_sha256': REGISTRATION_SHA256, 'oracle_sha256': ORACLE_SHA256},
                sort_keys=True))
            return 0
        summaries = run_registered_compatibility(args.expected_revision, Path(args.ledger),
                                                 Path(args.evidence_root), _parse_window(args.start_utc, args.end_utc))
        print(json.dumps({'status': 'COMPLETE', 'summaries': summaries}, sort_keys=True))
        return 0
    except (LiveRunnerError, offline.ExecutorError, OSError, ValueError, KeyError, TypeError) as exc:
        print('BLOCKED:', exc, file=sys.stderr)
        return 1


if __name__ == '__main__':
    raise SystemExit(main())
