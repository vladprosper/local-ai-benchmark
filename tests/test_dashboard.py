"""Keep the public demo separate from local capture and replay."""
import json
import unittest
from pathlib import Path
import tempfile
import contextlib
import io

import bench
import dashboard
from figure import dashboard_preview


class DashboardTests(unittest.TestCase):
    def test_preview_matches(self):
        self.assertEqual(dashboard_preview(), (bench.ROOT / "examples/dashboard.svg").read_text(encoding="utf-8"))

    def test_public_example(self):
        meta, rows = bench.demo()
        stored = (dashboard.DOCS / "example.js").read_text(encoding="utf-8")
        self.assertEqual(stored, dashboard.script(meta, rows))
        d = json.loads(stored.removeprefix("const benchmarkData = ").strip().removesuffix(";"))
        self.assertEqual(d["jobs"], ["Invoice", "Refunds", "Reference"])
        self.assertEqual(len(d["rows"]), 75)
        self.assertEqual(len(d["models"]), 5)
        for original, packed in zip(rows, d["rows"], strict=True):
            self.assertEqual(original["model"], d["models"][packed["modelIndex"]]["tag"])
            for key in ("case", "answer", "repeat", "ms", "accepted", "format", "values", "sources"):
                self.assertEqual(original[key], packed[key])

    def test_demo_report_links_standalone(self):
        with tempfile.TemporaryDirectory() as d, contextlib.redirect_stdout(io.StringIO()):
            dest = Path(d) / "demo"
            bench.main(["demo", "--out", str(dest)])
            report = (dest / "index.html").read_text(encoding="utf-8")
            self.assertIn('href="dashboard.html"', report)
            page = (dest / "dashboard.html").read_text(encoding="utf-8")
            self.assertNotIn('<script src=', page)
            self.assertNotIn('<link rel="stylesheet"', page)
            self.assertIn(dashboard.script(*bench.demo()), page)
            self.assertIn("function compare(", page)

    def test_custom_data_is_inert_and_stays_local(self):
        meta, rows = bench.demo()
        meta.pop("recorded_example")
        before = (dashboard.DOCS / "example.js").read_bytes()
        sample = '</script><img src=x onerror="oops()">'
        rows[0]["answer"] = sample
        meta["suite"]["tasks"][0]["job"] = "My work"
        meta["device"] = "private path"
        html = dashboard.standalone(meta, rows)
        self.assertIn("My work", html)
        self.assertNotIn("private path", html)
        self.assertNotIn(sample, html)
        self.assertIn(r"\u003c/script>", html)
        self.assertNotIn("Recorded sample", html)
        self.assertEqual(before, (dashboard.DOCS / "example.js").read_bytes())
