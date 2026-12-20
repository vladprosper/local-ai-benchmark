import contextlib
import io
import json
from pathlib import Path
from tempfile import TemporaryDirectory
import unittest
from unittest.mock import patch

import bench
from figure import build, speed_plot, trial_matrix
from scoring import score, validate, summarize


class ScoringTests(unittest.TestCase):
    def setUp(self):
        self.suite = bench.load(bench.SUITE)
        self.task = self.suite["tasks"][0]

    def test_sources_order_and_case(self):
        self.assertTrue(score(self.task, "Orion | Ana | 494 | [L4,L2,L1]")["accepted"])

    def test_sources_wrong_extra_duplicate_missing(self):
        for tail in ("[L2,L3,L4]", "[L1,L2,L4,L3]", "[L1,L2,L4,L4]", "[L4]", "[Z1]", ""):
            s = score(self.task, "Orion | Ana | 494 | " + tail)
            self.assertTrue(s["values"] and not s["sources"] and not s["accepted"])

    def test_format_separate(self):
        s = score(self.task, "Orion, Ana, 494 [L1, L2, L4]")
        self.assertEqual(s, dict(values=True, sources=True, format=False, accepted=False))

    def test_wrong_value(self):
        s = score(self.task, "Orion | Eva | 494 | [L1,L2,L4]")
        self.assertTrue(s["sources"] and s["format"] and not s["values"])

    def test_truncated(self):
        self.assertFalse(any(score(self.task, "Orion | Ana | 494 | [L1,L2,L4]", "length").values()))

    def test_duplicate_case(self):
        self.suite["tasks"].append(self.task)
        with self.assertRaises(ValueError):
            validate(self.suite)

    def test_bad_key(self):
        self.task["sources"] = ["Z9"]
        with self.assertRaises(ValueError):
            validate(self.suite)


class EvidenceTests(unittest.TestCase):
    def test_figure_matches(self):
        self.assertEqual(build(), (bench.ROOT / "examples/benchmark.svg").read_text(encoding="utf-8"))

    def test_plot_matches(self):
        self.assertEqual(speed_plot(), (bench.ROOT / "examples/model-plot.svg").read_text(encoding="utf-8"))

    def test_trial_matrix_matches(self):
        self.assertEqual(trial_matrix(), (bench.ROOT / "examples/trials.svg").read_text(encoding="utf-8"))

    def test_offline(self):
        with patch("bench.Local.api", side_effect=AssertionError):
            meta, rows = bench.demo()
        self.assertEqual(len(rows), 75)
        for name, expected in zip(meta["models"], [(7, 11, 3, 2), (9, 10, 8, 7),
                                                  (6, 3, 2, 0), (6, 9, 0, 0), (3, 9, 5, 2)], strict=True):
            summary = summarize([r for r in rows if r["model"] == name])
            self.assertEqual(tuple(summary[k] for k in ("values", "sources", "format", "accepted")), expected)

    def test_reject_partial_and_duplicate(self):
        meta, rows = bench.demo()
        for bad in (rows[:-1], rows + rows[:1]):
            with self.assertRaises(ValueError):
                bench.replay(meta, bad)

    def test_report_escapes(self):
        meta, rows = bench.demo()
        rows[0]["answer"] = "<script>oops</script>"
        with TemporaryDirectory() as d, contextlib.redirect_stdout(io.StringIO()):
            bench.report(meta, rows, Path(d))
            html = (Path(d) / "index.html").read_text(encoding="utf-8")
            self.assertIn("&lt;script&gt;", html)
            self.assertNotIn("<script>", html)


class RunnerTests(unittest.TestCase):
    def setUp(self):
        self.pins = bench.load(bench.PINS)
        self.models = list(self.pins["models"])
        self.calls = []
        self.tags = [dict(name=k, digest=v["digest"], details={"quantization_level": v["quantization"]})
                     for k, v in self.pins["models"].items()]

    def respond(self, path, payload=None):
        self.calls.append((path, payload))
        if path == "chat":
            return "ALPHA | EAST | 17 | [X1, X2]", "stop"
        return {"version": {"version": self.pins["runtime"]}, "tags": {"models": self.tags},
                "show": {}, "ps": {"models": []}, "generate": {}}[path]

    def test_wrong_digest(self):
        self.tags[0]["digest"] = "c" * 64
        with patch.object(bench.Local, "api", side_effect=self.respond), self.assertRaisesRegex(ValueError, "mismatch"):
            bench.Local(11434).inventory(self.pins, self.models, False)

    def test_remote_refused_even_in_exploration(self):
        self.tags[0]["remote_host"] = "example.invalid"
        with patch.object(bench.Local, "api", side_effect=self.respond), self.assertRaisesRegex(ValueError, "Remote"):
            bench.Local(11434).inventory(self.pins, self.models, True)

    def test_run_probe_and_replay(self):
        with TemporaryDirectory() as d, patch.object(bench.Local, "api", side_effect=self.respond), \
                contextlib.redirect_stdout(io.StringIO()):
            out, again = Path(d) / "run", Path(d) / "replay"
            bench.main(["run", "--out", str(out), "--models", *self.models[:2], "--probe"])
            chats = [p for key, p in self.calls if key == "chat"]
            self.assertEqual(len(chats), 90)
            self.assertEqual([p["model"] for key, p in self.calls if key == "generate"], self.models[:2])
            self.assertEqual({p["options"]["seed"] for p in chats[:3]}, {9002})
            self.assertEqual(len({p["messages"][0]["content"] for p in chats[:3]}), 3)
            self.assertTrue(all(len(p["messages"]) == 2 and not p["think"] for p in chats))
            self.assertNotIn("ORION|ANA", json.dumps(chats))
            self.assertEqual(sum(x["echo"] for x in bench.load(out / "scores.json")), 30)
            bench.main(["replay", str(out), "--out", str(again)])
            self.assertEqual((again / "scores.json").read_bytes(), (out / "scores.json").read_bytes())
            (out / "responses.jsonl").write_text("")
            with self.assertRaisesRegex(ValueError, "altered"):
                bench.main(["replay", str(out)])

    def test_stream(self):
        with patch("bench.http.client.HTTPConnection") as conn:
            response = conn.return_value.getresponse.return_value
            response.status = 200
            response.__iter__.return_value = [b'{"message":{"content":"RE"}}',
                                              b'{"message":{"content":"VIEW"},"done":true,"done_reason":"stop"}']
            api = bench.Local(11434)
            self.assertEqual(api.api("chat", {"stream": True}), ("REVIEW", "stop"))
            conn.assert_called_once_with("127.0.0.1", 11434, timeout=90)
            response.__iter__.return_value = [b'{"message":{"content":"partial"}}']
            with self.assertRaisesRegex(ValueError, "Incomplete"):
                api.api("chat", {"stream": True})


if __name__ == "__main__":
    unittest.main()
