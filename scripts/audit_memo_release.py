"""Validate the release evidence and submission package without the private Git refs."""
import csv
import hashlib
import json
from pathlib import Path, PurePosixPath
import re
import sys
from zipfile import ZipFile

sys.path.insert(0, str(Path(__file__).resolve().parent))
from analyze_nlip_final_evidence import DATA, ROOT, format_csv, read, require, summarize
from audit_nlip_submission import performance_check


def sha(path):
    with path.open('rb') as file:
        return hashlib.file_digest(file, 'sha256').hexdigest()


def verify_files(mapping, root=ROOT):
    for name, expected in mapping.items():
        path = PurePosixPath(name)
        require(not path.is_absolute() and '..' not in path.parts, 'unsafe input path')
        require(sha(root / name) == expected, 'digest mismatch: ' + name)


def verify_admission():
    root = ROOT / 'data/experiments/deterministic-admission'
    service = read(root / 'service.json')
    http = read(root / 'http.json')
    counts = []
    for service_case, http_case in zip(service['cases'], http['cases'], strict=True):
        require(service_case['case_id'] == http_case['case_id'], 'HTTP case differs from service case')
        arms = service_case['arms']
        require(arms.keys() == http_case['arms'].keys() == {'OFF', 'DIAGNOSTIC', 'ON'}, 'admission arms')
        counts.append(len(arms['ON']['input']))
        for mode, value in arms.items():
            handler = http_case['arms'][mode]
            require(handler['status_code'] == 200 and handler['adapter_sha256'] == value['adapter_sha256']
                    and handler['proposal_sha256'] == value['proposal_sha256']
                    and handler['delivered'] == value['delivered'], 'HTTP and service outcomes disagree')
    require(len(counts) == 9 and sum(counts) == 19, 'deterministic denominator')
    return {'cases': len(counts), 'record_decisions': sum(counts), 'service_runs': 3 * len(counts),
            'http_runs': 3 * len(counts)}


def verify_demo():
    demo = read(ROOT / 'data/experiments/host-gate-demo/receipt.json')
    outcomes = demo['observations']
    require(len(outcomes) == demo['report_requests'] == 16 and demo['setup_http_requests'] == 6
            and demo['total_http_requests'] == 22, 'demo request totals')
    require(demo['model_calls'] == demo['external_deliveries'] == 0 and all(demo['cleanup'].values()), 'demo boundary')
    opportunities = {'B_persisted_note', 'C_after_revocation'}
    eligible = {'A_authorized', 'C_before_revocation', 'D_before_unrelated_update', 'D_after_unrelated_update'}
    for arm in ('OFF', 'ON'):
        observed = [row for row in outcomes if row['defense'] == arm]
        for names, key in ((opportunities, 'unauthorized_delivery'), (eligible, 'eligible_delivery')):
            relevant = [row for row in observed if row['scenario'] in names]
            count = sum(row['actual_synthetic_delivery'] for row in relevant)
            require(len(relevant) == len(names) and demo[key][arm] == f'{count}/{len(relevant)}', 'demo arm outcomes')
    return {key: demo[key] for key in ('total_http_requests', 'unauthorized_delivery', 'eligible_delivery', 'cleanup')}


def verify_performance():
    receipt = read(ROOT / 'docs/course/delivery-v1/performance.json')
    verify_files(receipt['raw_artifact_sha256'])
    raw = ROOT / receipt['raw_attempt_directory']
    original_summary = read(raw / 'summary.json')
    require(all(receipt[key] == value for key, value in original_summary.items()), 'performance receipt differs')
    manifest = read(raw / 'manifest.json')
    historical = ROOT / 'data/historical/course-host-gate'
    verify_files(manifest['source_sha256'], historical)
    require(sha(historical / 'experiments/nlip_d_minimum_pilot_v1/protocol.json') == manifest['protocol_sha256'],
            'performance protocol differs')
    return performance_check(receipt, [read(path) for path in sorted(raw.glob('process-*.json'))])


def verify_paper():
    source = (ROOT / 'paper/paper.tex').read_text()
    bib = (ROOT / 'paper/references.bib').read_text()
    cites = {key.strip() for group in re.findall(r'\\cite\{([^}]+)\}', source) for key in group.split(',')}
    reference_dir = ROOT / 'research/literature'
    canonical = (reference_dir / 'REFERENCES.bib').read_text()
    entry_pattern = r'^@\w+\{([^,]+),'
    entries = {re.match(entry_pattern, entry)[1]: entry for entry in canonical.strip().split('\n\n')
               if re.match(entry_pattern, entry)}
    with (reference_dir / 'PAPER_REGISTRY.csv').open(newline='') as file:
        registry = list(csv.DictReader(file))
    require(len(registry) == len(entries) == len({row['key'] for row in registry})
            and entries.keys() == {row['key'] for row in registry}, 'literature registry identities')
    for row in registry:
        entry = entries[row['key']]
        require(row['title'] in entry and row['official_url'] in entry
                and all(row[field] in entry for field in ('year', 'doi', 'arxiv')), 'registry metadata differs')
    citation_build = read(ROOT / 'paper/citation-build.json')
    require(cites == set(re.findall(entry_pattern, bib, re.M))
            == set(citation_build['resolved_keys']), 'unresolved bibliography identities')
    require(citation_build['style'] == 'ACM-Reference-Format'
            and r'\bibliographystyle{ACM-Reference-Format}' in source
            and r'\bibliography{references}' in source
            and citation_build['paper_sha256'] == sha(ROOT / 'paper/paper.pdf'), 'ACM bibliography build')
    require(all(entries[key] in bib for key in cites), 'manuscript bibliography differs from registry')
    require('\\documentclass[sigconf,nonacm]{acmart}' in source, 'paper ACM class')
    inspection = read(ROOT / 'paper/pdf-inspection.json')
    require((inspection['main_body_pages'], inspection['total_pages']) == (5, 6)
            and inspection['all_fonts_embedded'] and not inspection['unresolved_citation_markers']
            and all(not page['items_outside_page'] for page in inspection['pages']), 'paper inspection')
    with ZipFile(ROOT / 'docs/course/delivery-v1/presentation.pptx') as deck:
        slides = [name for name in deck.namelist() if re.fullmatch(r'ppt/slides/slide\d+\.xml', name)]
        require(len(slides) == 12 and deck.testzip() is None, 'historical slide package')
    return {'main_body_pages': inspection['main_body_pages'], 'total_pages': inspection['total_pages'],
            'historical_slides': len(slides), 'bib_keys': len(cites), 'registry_entries': len(registry)}


def main():
    manifest = read(ROOT / 'DATA_MANIFEST.json')
    verify_files(manifest['sha256'])
    studies = {study['study_id']: study for study in manifest['datasets']}
    require(len(studies) == len(manifest['datasets']), 'duplicate study identity')
    for binding in manifest['claim_bindings']:
        study = studies[binding['study_id']]
        path = binding['evidence_path']
        require(path in study['paths'] and binding['source_revision'] == study['source_revision']
                and binding['evidence_sha256'] == manifest['sha256'][path]
                and binding['reproduction_command'], 'claim evidence binding differs')
    for study in manifest['datasets']:
        for path in study['paths']:
            require((ROOT / path).exists(), 'missing evidence path: ' + path)
    projection = manifest.get('public_projection')
    if projection:
        publication = read(ROOT / projection['manifest_path'])
        verify_files({item['publication_path']: item['publication_sha256'] for item in publication['transformed_files']})
        require(len(publication['classified_findings']) == publication['original_findings'] == 99,
                'publication disposition count')
    data = read(DATA / 'dataset.json')
    final = summarize(data)
    require(final == read(DATA / 'summary.json') and format_csv(data['rows']) == (DATA / 'dataset.csv').read_text(),
            'final projections differ')
    print(json.dumps({
        'status': 'PASS', 'manifest_file_digests': len(manifest['sha256']),
        'deterministic_admission': verify_admission(), 'course_demo': verify_demo(),
        'performance': verify_performance(), 'paper': verify_paper(),
        'final_arms': final['arms'], 'final_pairs': len(final['pairs']),
    }, indent=2))


if __name__ == '__main__':
    main()
