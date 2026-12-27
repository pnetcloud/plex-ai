import csv
from pathlib import Path
import tempfile
import unittest

from benchmarks import lab


class LabTests(unittest.TestCase):
    def setUp(self):
        temp = tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.root = Path(temp.name) / "trials"
        lab.prepare(self.root)
        self.path = self.root / "results.csv"
        with self.path.open(newline="") as stream:
            self.rows = list(csv.reader(stream))

    def score(self):
        with self.path.open("w", newline="") as stream:
            csv.writer(stream).writerows(self.rows)
        return lab.summarize(self.path)["codex"]

    def test_schedule(self):
        self.assertEqual(len(self.rows), 91)
        self.assertEqual(len(list(self.root.glob("fixtures/*/TASK.md"))), 6)
        self.assertEqual(self.score()["pending"], 18)
        self.assertIsNone(self.score()["acceptance_rate"])
        with self.assertRaises(FileExistsError):
            lab.prepare(self.root)

    def test_cost_includes_stops_and_unknown_is_not_free(self):
        rows = [r for r in self.rows if r[2] == "codex"]
        rows[0][3:] = ["pass", "1", "0", "1", "0", "0", "10", "15", "20", "2", "a"]
        rows[1][3:] = ["stopped", "0", "0", "0", "0", "0", "5", "10", "5", "1", "b"]
        score = self.score()
        self.assertEqual(score["usd_per_accepted"], 3)
        self.assertEqual(score["first_pass_rate"], 0.5)
        self.assertEqual(score["total_tokens"], 25)
        rows[1][-2] = ""
        self.assertIsNone(self.score()["usd_per_accepted"])
        rows[1][-2] = "nan"
        with self.assertRaises(ValueError):
            self.score()

    def test_missing_and_duplicate(self):
        self.rows[-1] = self.rows[1]
        with self.assertRaises(ValueError):
            self.score()
        self.rows.pop()
        with self.assertRaises(ValueError):
            self.score()
