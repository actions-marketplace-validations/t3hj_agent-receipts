import json
import sys
import tempfile
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from agent_receipts.core import (ledger_path, markdown_summary, read_receipts,
                                 record, redact, verify)


class ReceiptTests(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.root = Path(self.tmp.name)

    def tearDown(self):
        self.tmp.cleanup()

    def test_empty_ledger_verifies(self):
        ok, problems = verify(self.root)
        self.assertTrue(ok, problems)

    def test_record_and_chain(self):
        record(self.root, title="First", tests=[{"command": "pytest", "exit_code": 0}])
        record(self.root, title="Second", approver="Tehj")
        ok, problems = verify(self.root)
        self.assertTrue(ok, problems)
        receipts = read_receipts(self.root)
        self.assertEqual(receipts[1]["prev_hash"], receipts[0]["hash"])

    def test_tamper_breaks_verification(self):
        record(self.root, title="Honest")
        path = ledger_path(self.root)
        data = json.loads(path.read_text())
        data["title"] = "Rewritten history"
        path.write_text(json.dumps(data) + "\n")
        ok, problems = verify(self.root)
        self.assertFalse(ok)
        self.assertTrue(any("hash mismatch" in p for p in problems))

    def test_failed_tests_recorded_honestly(self):
        r = record(self.root, title="Red build",
                   tests=[{"command": "make test", "exit_code": 2}])
        self.assertIn("FAILED (exit 2)", markdown_summary(r))

    def test_redaction(self):
        self.assertNotIn("hunter2", redact("password=hunter2"))
        self.assertNotIn("someone@example.com", redact("mail someone@example.com"))
        r = record(self.root, title="Deploy token=abc123secret")
        self.assertNotIn("abc123secret", r["title"])

    def test_unverified_and_approval_in_summary(self):
        r = record(self.root, title="Ship", unverified=["mobile layout"],
                   urls=["https://example.com"])
        text = markdown_summary(r)
        self.assertIn("Not verified: mobile layout", text)
        self.assertIn("Approved by: nobody yet", text)


if __name__ == "__main__":
    unittest.main()
