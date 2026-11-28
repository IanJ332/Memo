# SPDX-License-Identifier: MIT
"""Negative controls for receipt auditing; no application imports or experiment execution."""
import copy
import importlib.util
import json
from pathlib import Path
import tempfile
import unittest

ROOT = Path(__file__).resolve().parents[1]
spec = importlib.util.spec_from_file_location('audit', ROOT / 'scripts/audit_nlip_submission.py')
audit = importlib.util.module_from_spec(spec)
spec.loader.exec_module(audit)
FOLDER = ROOT / 'docs/course/delivery-v1'


class ReceiptControls(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.receipt = audit.read(FOLDER / 'performance.json')
        raw = ROOT / cls.receipt['raw_attempt_directory']
        cls.processes = [audit.read(p) for p in sorted(raw.glob('process-*.json'))]
        cls.tests = audit.read(FOLDER / 'tests.json')

    def test_actual_receipts_pass(self):
        self.assertEqual(audit.test_counts(self.tests), {'passed': 1195, 'skipped': 19})
        self.assertEqual(audit.performance_check(self.receipt, self.processes)['measured'], 1200)

    def test_duplicate_outcome_is_rejected(self):
        value = copy.deepcopy(self.tests)
        value['outcomes'][-1] = value['outcomes'][0]
        with self.assertRaisesRegex(ValueError, 'duplicate or missing outcome'):
            audit.test_counts(value)

    def test_warmup_reclassification_is_rejected(self):
        processes = copy.deepcopy(self.processes)
        processes[0]['rows'][0]['warmup'] = False
        with self.assertRaisesRegex(ValueError, 'warmup attribution'):
            audit.performance_check(self.receipt, processes)

    def test_missing_process_is_rejected(self):
        with self.assertRaisesRegex(ValueError, 'process cell'):
            audit.performance_check(self.receipt, self.processes[:-1])

    def test_changed_quantitative_summary_is_rejected(self):
        receipt = copy.deepcopy(self.receipt)
        receipt['cells'][0]['p95_ms'] += 1
        with self.assertRaisesRegex(ValueError, 'p95_ms differs'):
            audit.performance_check(receipt, self.processes)

    def test_unmatched_paired_request_is_rejected(self):
        processes = copy.deepcopy(self.processes)
        processes[0]['rows'][44]['body_sha256'] = '0' * 64
        with self.assertRaisesRegex(ValueError, 'paired body hashes differ'):
            audit.performance_check(self.receipt, processes)

    def test_hash_checks_detect_changed_missing_and_escaped_evidence(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            file = root / 'receipt.json'
            file.write_bytes(b'original')
            mapping = {'receipt.json': audit.sha(file)}
            self.assertEqual(audit.verify_hashes(root, mapping), 1)
            file.write_bytes(b'changed')
            with self.assertRaisesRegex(ValueError, 'mismatched evidence'):
                audit.verify_hashes(root, mapping)
            file.unlink()
            with self.assertRaisesRegex(ValueError, 'missing'):
                audit.verify_hashes(root, mapping)
            with self.assertRaisesRegex(ValueError, 'escapes root'):
                audit.verify_hashes(root, {'../external': '0' * 64})


if __name__ == '__main__':
    unittest.main()
