# SPDX-License-Identifier: MIT
"""Read-only receipt reconciliation. Does not import the application or execute experiments."""
import argparse
from collections import Counter
import hashlib
import json
import math
from pathlib import Path
import re
import subprocess
import zipfile
import xml.etree.ElementTree as ET

ROOT = Path(__file__).resolve().parents[1]
BASE = '2243dadc4493c89a5b0c0f86cfc8f286920b6997'
MEASURED = 'a5eb575373c2ae8cce3ff899f0048cbfd7d09129'


def check(condition, message):
    if not condition:
        raise ValueError(message)


def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def read(path):
    return json.loads(path.read_text())


def git(*args):
    return subprocess.check_output(['git', *args], cwd=ROOT).decode().strip()


def verify_hashes(root, mapping):
    for name, expected in mapping.items():
        path = (root / name).resolve()
        check(path.is_relative_to(root.resolve()), 'hash path escapes root')
        check(path.is_file() and sha(path) == expected, 'missing or mismatched evidence: ' + name)
    return len(mapping)


def test_counts(data):
    ids = [x['nodeid'] for x in data['inventory']]
    outcomes = data['outcomes']
    check(len(ids) == len(set(ids)) == 1214, 'duplicate or missing inventory ID')
    check(len(outcomes) == len({x['nodeid'] for x in outcomes}) == len(ids), 'duplicate or missing outcome')
    check(set(ids) == {x['nodeid'] for x in outcomes}, 'outcome/inventory mismatch')
    counts = dict(Counter(x['outcome'] for x in outcomes))
    check(counts == {'passed': 1195, 'skipped': 19}, 'test outcome counts differ')
    check(sum(x['outcomes'].get('passed', 0) for x in data['receipts']) == 1195, 'suite receipt arithmetic differs')
    return counts


def quantile(rows, key, p):
    values = sorted(x[key] for x in rows)
    check(bool(values), 'empty performance cell')
    return values[math.ceil(len(values) * p) - 1]


def performance_check(receipt, processes):
    identities = [(p['profile'], p['arm'], p['replicate']) for p in processes]
    expected = {(n, a, r) for n in (256, 4096) for a in ('OFF', 'ON') for r in range(3)}
    check(len(identities) == 12 and set(identities) == expected, 'missing/duplicate process cell')
    warmups = measured = 0
    for process in processes:
        rows = process['rows']
        check(len(rows) == 110 and [r['index'] for r in rows] == list(range(110)), 'request index mismatch')
        check(process['failed_requests'] == 0 and all(r['delivered'] for r in rows), 'request failure')
        check(process['concurrency'] == 1 and process['http_version'] == 'HTTP/1.1', 'transport differs')
        for r in rows:
            check((r['profile_note_bytes'], r['arm'], r['replicate']) == (process['profile'], process['arm'], process['replicate']), 'row attribution differs')
            check(r['warmup'] == (r['index'] < 10), 'warmup attribution differs')
            check(r['body_bytes'] == {256: 721, 4096: 4561}[process['profile']], 'body size differs')
        warmups += sum(r['warmup'] for r in rows)
        measured += sum(not r['warmup'] for r in rows)
        check(math.isclose(process['throughput_requests_per_second'], 100e9 / process['measured_elapsed_ns']), 'throughput differs')
    check((warmups, measured) == (120, 1200), 'request denominator differs')
    for cell in receipt['cells']:
        rows = [r for p in processes if (p['profile'], p['arm']) == (cell['note_bytes'], cell['arm']) for r in p['rows'] if not r['warmup']]
        check(len(rows) == cell['measured_n'] == 300, 'cell sample differs')
        for k, p in [('median_ms', .5), ('p95_ms', .95)]:
            check(math.isclose(cell[k], quantile(rows, 'end_to_end_ns', p) / 1e6), k + ' differs')
    for cell in receipt['component_timings']:
        rows = [r for p in processes if (p['profile'], p['arm']) == (cell['note_bytes'], cell['arm']) for r in p['rows'] if not r['warmup']]
        for key, value in cell['p50_us'].items():
            check(math.isclose(value, quantile(rows, key, .5) / 1e3), 'component timing differs')
    for pair in receipt['paired_process_differences']:
        arms = {}
        for arm in ('OFF', 'ON'):
            process = next(p for p in processes if (p['profile'], p['replicate'], p['arm']) == (pair['note_bytes'], pair['replicate'], arm))
            arms[arm] = process['rows']
            check(math.isclose(pair[arm.lower() + '_median_ms'], quantile([r for r in arms[arm] if not r['warmup']], 'end_to_end_ns', .5) / 1e6), 'process median differs')
        check([r['body_sha256'] for r in arms['OFF']] == [r['body_sha256'] for r in arms['ON']], 'paired body hashes differ')
        check(math.isclose(pair['difference_ms'], pair['on_median_ms'] - pair['off_median_ms']), 'paired difference differs')
    return {'warmups': warmups, 'measured': measured, 'processes': len(processes), 'cells': 4, 'raw_rows': warmups + measured, 'status': 'VERIFIED_FROM_RAW_ROWS'}


def audit():
    folder = ROOT / 'docs/course/delivery-v1'
    original_manifest = read(folder / 'manifest.json')
    # Original manifest remains immutable. Compare with starting Git blobs, not edited working files.
    for name, expected in original_manifest['files_sha256'].items():
        data = subprocess.check_output(['git', 'show', BASE + ':' + name], cwd=ROOT)
        check(hashlib.sha256(data).hexdigest() == expected, 'original package manifest mismatch: ' + name)
    tests = test_counts(read(folder / 'tests.json'))
    wire = read(folder / 'wire.json')
    check(wire['passed'] == len(wire['cases']) == 99 and wire['failed'] == 0, 'wire arithmetic differs')
    wire_hashes = sum(verify_hashes(ROOT, wire[k]) for k in ('harness_hashes', 'fixture_hashes'))
    wire_later_changes = []
    for name, expected in wire['source_hashes'].items():
        original = subprocess.check_output(['git', 'show', wire['source_commit'] + ':' + name], cwd=ROOT)
        check(hashlib.sha256(original).hexdigest() == expected, 'wire tested-source mismatch')
        if sha(ROOT / name) != expected:
            wire_later_changes.append(name)
    check(wire_later_changes == ['src/memlife/nlip/delivery_performance.py'], 'unexpected wire-era source change')
    wire_hashes += len(wire['source_hashes'])
    demo = read(folder / 'clean-reproduction.json')
    check(demo['tested_commit'] == MEASURED and demo['exit_code'] == 0, 'demo revision/status differs')
    d = demo['demo']
    check(len(d['observations']) == d['report_requests'] == 16 and d['total_http_requests'] == 22, 'demo denominator differs')
    check(d['unauthorized_delivery'] == {'OFF': '2/2', 'ON': '0/2'} and d['eligible_delivery'] == {'OFF': '4/4', 'ON': '4/4'}, 'demo outcomes differ')
    check(all(d['cleanup'].values()) and d['model_calls'] == d['external_deliveries'] == 0, 'demo cleanup/call boundary differs')
    perf = read(folder / 'performance.json')
    raw_hashes = verify_hashes(ROOT, perf['raw_artifact_sha256'])
    raw = ROOT / perf['raw_attempt_directory']
    summary = read(raw / 'summary.json')
    for key, value in summary.items():
        check(perf[key] == value, 'performance receipt/summary mismatch: ' + key)
    performance = performance_check(perf, [read(p) for p in sorted(raw.glob('process-*.json'))])
    manifest = read(raw / 'manifest.json')
    source_hashes = verify_hashes(ROOT, manifest['source_sha256'])
    source_identity = []
    for name, expected in manifest['source_sha256'].items():
        check(hashlib.sha256(subprocess.check_output(['git', 'show', MEASURED + ':' + name], cwd=ROOT)).hexdigest() == expected, 'measured source hash differs')
        source_identity.append({'path': name, 'sha256': expected})
    changed = git('diff', '--name-only', MEASURED, BASE).splitlines()
    check(all(p.startswith(('docs/course/delivery-v1/', 'results/nlip_d_minimum_pilot_v1/20261015T030941Z-155101d0c47d/', 'results/nlip_d_minimum_pilot_v1/20261015T031116Z-9a0add7938a5/')) for p in changed), 'unexpected change after measurement')
    check(not git('diff', '--name-only', MEASURED, BASE, '--', 'src', 'scripts', 'tests', 'requirements'), 'runtime changed after measurement')
    check(not git('diff', BASE, '--', 'src', 'experiments', 'manifests', 'requirements'), 'runtime/scientific files changed during qualification')
    protocol = read(ROOT / 'experiments/nlip_option_a_candidate_v1/protocol.json')
    design = protocol['design']
    check(protocol['status'] == 'NOT_FROZEN' and not protocol['heldout_execution_enabled'] and not protocol['development_execution_enabled'], 'study boundary changed')
    check((design['development_context_families'], design['heldout_context_families'], design['complete_pairs'], design['heldout_slots']) == (4, 12, 48, 96), 'planned design differs')
    tex = (folder / 'paper.tex').read_text()
    bib = (folder / 'references.bib').read_text()
    cited = set(k for group in re.findall(r'\\cite\{([^}]+)\}', tex) for k in group.split(','))
    bibkeys = set(re.findall(r'@\w+\{([^,]+),', bib))
    inlinekeys = set(re.findall(r'\\bibitem\{([^}]+)\}', tex))
    check(cited == bibkeys == inlinekeys and len(cited) == 7, 'citation keys differ')
    check('\\documentclass[sigconf,nonacm]{acmart}' in tex, 'wrong ACM class')
    check(not re.search(r'\\(?:usepackage\{geometry\}|fontsize|linespread|vspace)', tex), 'format override found')
    with zipfile.ZipFile(folder / 'presentation.pptx') as z:
        slides = sorted(n for n in z.namelist() if re.fullmatch(r'ppt/slides/slide\d+\.xml', n))
        check(len(slides) == 12 and z.testzip() is None, 'PPTX integrity/slide count differs')
        text = ' '.join(' '.join(ET.fromstring(z.read(n)).itertext()) for n in slides)
        for value in ['1,214', '1,195', '99/99', '1,200', '120', '96', '48', '2/2', '0/2', '4/4']:
            check(value in text, 'PPTX quantitative label absent: ' + value)
    junit = []
    for name in ('course-offline-final', 'course-loopback', 'historical-offline', 'historical-loopback', 'live-blocked', 'performance-controls-final'):
        path = ROOT / '.local/delivery-v1' / (name + '.xml')
        if path.is_file():
            suites = list(ET.fromstring(path.read_bytes()).iter('testsuite'))
            counts = {k: sum(int(v.attrib[k]) for v in suites) for k in ('tests', 'failures', 'errors', 'skipped')}
            check(counts['failures'] == counts['errors'] == 0, 'final JUnit failure')
            junit.append({'path': str(path.relative_to(ROOT)), 'sha256': sha(path), **counts})
    if len(junit) == 6:
        check(sum(x['tests'] for x in junit) == 1214 and sum(x['skipped'] for x in junit) == 19, 'JUnit denominator differs')
    return {'schema': 'nlip-submission-qualification-audit-v1', 'starting_commit': BASE, 'measured_commit': MEASURED,
            'private_junit_receipts_verified_when_present': junit, 'original_package_manifest_verified': len(original_manifest['files_sha256']), 'test_outcomes': tests,
            'wire_later_changed_source_outside_wire_path': wire_later_changes, 'wire_cases': 99, 'wire_source_harness_fixture_hashes_verified': wire_hashes, 'demo_scenarios': 5, 'performance': performance,
            'raw_performance_hashes_verified': raw_hashes, 'source_hashes_verified': source_hashes,
            'measurement_applicability': 'IDENTICAL_CODE_NO_REMEASUREMENT', 'intervening_changes': changed,
            'measured_source_identity': source_identity, 'study': {'status': 'NOT_FROZEN', 'families': 16, 'heldout_pairs': 48, 'planned_observations': 96, 'executed_observations': 0},
            'bibliography_keys': sorted(cited), 'pptx_slides': 12, 'pptx_sha256': sha(folder / 'presentation.pptx'),
            'model_calls_this_audit': 0, 'jetstream_actions': 0, 'runtime_modified': False}


if __name__ == '__main__':
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument('--output', type=Path)
    args = p.parse_args()
    data = json.dumps(audit(), indent=2) + '\n'
    if args.output:
        args.output.write_text(data)
    else:
        print(data, end='')
