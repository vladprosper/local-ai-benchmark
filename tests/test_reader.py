"""Reader-facing compatibility checks. No services or downloads required."""
import contextlib
import io
import json
from pathlib import Path
import subprocess
from tempfile import TemporaryDirectory
import unittest
from unittest.mock import patch

import bench
from report import display_date, workload_label, timing


class ReaderTests(unittest.TestCase):
    def test_supported_python_required_before_work(self):
        # Simulate the unsupported Mac interpreter before any command can run.
        with patch("sys.version_info", (3, 9, 6)), self.assertRaisesRegex(SystemExit, "Python 3.10"):
            exec(compile((bench.ROOT / "bench.py").read_bytes(), "bench.py", "exec"), {"__name__": "__main__"})

    def test_compact_utc_and_demo_dates(self):
        self.assertEqual(display_date("20261220T011203379996Z"), "2026-12-20 01:12:03 UTC")
        self.assertEqual(display_date("2026-12-19"), "2026-12-19")

    def test_labels(self):
        meta, _ = bench.demo()
        tasks = meta["suite"]["tasks"]
        self.assertEqual(workload_label("Policy", tasks[1:3]), "Refunds")
        self.assertEqual(workload_label("Reconciliation", tasks[:1]), "Invoice")
        self.assertEqual(workload_label("Policy", [{"id": "P1"}]), "Policy")

    def test_first_call_is_by_model_and_never_inferred_for_demo(self):
        meta, rows = bench.demo()
        self.assertIn("longer run", timing(meta, rows))
        sample = [dict(model=m, case="E3", arm=a, ms=t)
                  for m, a, t in [("A", "base", 5000), ("A", "sample", 200),
                                  ("A", "base", 300), ("B", "base", 1100)]]
        table = timing({"models": ["A", "B"]}, sample)
        self.assertIn("5.000 s", table)
        self.assertIn("0.250 s", table)
        self.assertIn("1.100 s", table)
        self.assertIn("<td>—</td>", table)

    def test_k3_labeled_reply_loses_credit(self):
        meta, _ = bench.demo()
        task = next(x for x in meta["suite"]["tasks"] if x["id"] == "K3")
        self.assertTrue(bench.score(task, "Ash | 3 | Polish | [U1, U2]")["accepted"])
        text = "- Relay: Ash\n- Room: 3\n- Language: Polish\n\n|[U1, U2]|"
        self.assertFalse(any(bench.score(task, text).values()))

    def test_source_with_and_without_git(self):
        with TemporaryDirectory() as d:
            folder = Path(d)
            (folder / "docs").mkdir()
            for name in ("bench.py", "scoring.py", "report.py", "report.css", "dashboard.py", *bench.ASSETS):
                (folder / name).write_text("example")
            with patch.object(bench, "ROOT", folder), patch.object(subprocess, "check_output") as git:
                snapshot = bench.source_info()
                git.assert_not_called()
                self.assertIsNone(snapshot["commit"])
                self.assertEqual(len(snapshot["sha256"]), 5 + len(bench.ASSETS))
                (folder / ".git").mkdir()
                git.return_value = "b" * 40 + "\n"
                self.assertEqual(bench.source_info()["commit"], "b" * 40)
                git.side_effect = FileNotFoundError()
                self.assertEqual(bench.source_info(), snapshot)

    def test_comparison_requires_same_conditions(self):
        meta, rows = bench.demo()
        for change in ({"repeats": 1}, {"runtime": "other"}, {"models": {}},
                       {"suite": {}}, {"options": {}}, {"arms": {"probe": "example"}}):
            with self.assertRaisesRegex(ValueError, "Cannot compare"):
                bench.compare_demo({**meta, **change}, rows)

    def test_comparison_matches_ids_and_preserves_whitespace(self):
        meta, rows = bench.demo()
        rows.reverse()
        rows[0]["answer"] += " "
        rows[1]["format"] = not rows[1]["format"]
        summary = bench.compare_demo(meta, rows)
        self.assertEqual(summary["exact_answers"], 74)
        self.assertEqual(summary["matching_grades"], 299)
        self.assertEqual(summary["matching_full_pass_decisions"], 75)
        self.assertEqual(len(summary["differences"]), 2)

    def test_old_manifest_and_new_comparison(self):
        meta, rows = bench.demo()
        del meta["recorded_example"]
        meta.update(date="20261220T011203379996Z", mode="Local run · pinned builds")
        with TemporaryDirectory() as d, contextlib.redirect_stdout(io.StringIO()):
            folder = Path(d)
            out = folder / "replayed"
            bench.save(folder / "manifest.json", meta)
            keys = ("case", "model", "repeat", "arm", "answer", "ms", "reason")
            (folder / "responses.jsonl").write_text("".join(
                json.dumps({k: row[k] for k in keys}) + "\n" for row in rows), encoding="utf-8")
            bench.save(folder / "complete.json", bench.receipt(folder))
            bench.main(["replay", str(folder), "--compare-demo", "--out", str(out)])
            self.assertEqual(bench.load(out / "comparison.json")["matching_grades"], 300)
            html = (out / "index.html").read_text(encoding="utf-8")
            for text in ("2026-12-20 01:12:03 UTC", "Invoice (1)", "Refunds (2)", "parser checks", "Later median"):
                self.assertIn(text, html)
            with self.assertRaisesRegex(ValueError, "already exists"):
                bench.main(["demo", "--out", str(out)])
            with self.assertRaisesRegex(ValueError, "live run folder"):
                bench.main(["replay", str(out)])
