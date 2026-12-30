import csv
import json
import unittest
from pathlib import Path
from tempfile import TemporaryDirectory

from simulator.generate import generate


def read(path):
    with path.open(newline="") as f:
        return list(csv.DictReader(f))


class SimulatorTest(unittest.TestCase):
    def setUp(self):
        tmp = TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.root = Path(tmp.name) / "batch"

    def test_reproducible(self):
        def snapshot(seed, name):
            root = self.root / name
            generate(root, 500, seed)
            return {p.relative_to(root): p.read_bytes() for p in root.rglob("*") if p.is_file()}
        first = snapshot(7, "a")
        self.assertEqual(first, snapshot(7, "b"))
        self.assertNotEqual(first, snapshot(8, "c"))

    def test_independent_reconciliation(self):
        generate(self.root)
        data = self.root / "evidence"
        rows = read(data / "payments.csv")
        captures = {r["attempt_id"]: r for r in read(data / "gateway_transactions.csv")}
        payouts = {r["capture_id"]: int(r["net_paise"]) for r in read(data / "settlements.csv")}
        labels = read(self.root / "evaluation/ground_truth.csv")
        self.assertEqual(len(rows), 1000)
        self.assertEqual(len(captures), len(rows))
        for row, label in zip(rows, labels, strict=True):
            key = row["attempt_id"]
            self.assertEqual(key, label["attempt_id"])
            capture = captures[key]
            self.assertEqual(capture["gross_paise"], row["gross_paise"])
            net = payouts.get(capture["capture_id"])
            if row["status"] == "FAILED" and capture["status"] == "CAPTURED":
                issue = "STATUS_MISMATCH"
            elif net is None:
                issue = "MISSING_SETTLEMENT"
            elif net != int(row["gross_paise"]) * 98 // 100:
                issue = "AMOUNT_MISMATCH"
            else:
                issue = "MATCHED"
            self.assertEqual(issue, label["discrepancy"], key)

    def test_ambiguous_case(self):
        generate(self.root, 5)
        data = self.root / "evidence"
        events = (data / "application_logs.jsonl").read_text().splitlines()
        self.assertEqual({json.loads(e)["attempt_id"] for e in events}, {"TXN101"})
        self.assertEqual(read(self.root / "evaluation/ground_truth.csv")[2]["diagnosis"], "UNKNOWN")
        self.assertFalse(list(data.rglob("*ground_truth*")))

    def test_preserve_existing_output(self):
        with self.assertRaises(ValueError):
            generate(self.root, 4)
        generate(self.root)
        with self.assertRaises(FileExistsError):
            generate(self.root)
