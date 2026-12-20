"""Run a loopback-only comparison or rescore a recorded run. Python 3.10+."""
import sys

if sys.version_info < (3, 10):
    sys.exit("Local AI Benchmark requires Python 3.10 or newer. "
             f"Found Python {sys.version.split()[0]}. Check python3 --version "
             "and run this command with a supported interpreter, such as python3.12.")

import argparse
import hashlib
import http.client
import json
import math
import os
from pathlib import Path
import platform
import re
import subprocess
import time
from datetime import datetime, timezone

from scoring import validate, score
from report import report
from dashboard import ASSETS

ROOT = Path(__file__).resolve().parent
SUITE = ROOT / "suite.json"
PINS = ROOT / "models.json"
DEMO = ROOT / "examples" / "recorded.json"
OPTIONS = dict(num_ctx=4096, num_predict=192, temperature=0.35, top_p=0.9)
EXAMPLES = {"base": "", "sample": " Example format: ALPHA | EAST | 17 | [X1, X2]",
            "alternate": " Example format: BRAVO | WEST | 43 | [Y1, Y2]"}


def load(path):
    return json.loads(path.read_text(encoding="utf-8"))


def save(path, data):
    with path.open("x", encoding="utf-8") as out:
        json.dump(data, out, indent=2, ensure_ascii=False, allow_nan=False)
        out.write("\n")


def fingerprint(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def receipt(folder):
    return {name: fingerprint(folder / name) for name in ("manifest.json", "responses.jsonl")}


def source_info():
    """Fingerprint files actually used, even in a ZIP or a modified checkout."""
    files = ("bench.py", "scoring.py", "report.py", "report.css", "dashboard.py", *ASSETS)
    info = {"sha256": {name: fingerprint(ROOT / name) for name in files}, "commit": None}
    if (ROOT / ".git").exists():
        try:
            commit = subprocess.check_output(
                ["git", "rev-parse", "--verify", "HEAD"], cwd=ROOT, text=True,
                stderr=subprocess.DEVNULL, timeout=5).strip()
            if re.fullmatch(r"[0-9a-f]{40}|[0-9a-f]{64}", commit):
                info["commit"] = commit
        except (OSError, subprocess.SubprocessError):
            pass  # Git is optional. The file hashes are the authoritative snapshot.
    return info


def hardware():
    cpu, ram = platform.processor() or platform.machine(), None
    if sys.platform == "darwin":
        def sysctl(key):
            return subprocess.check_output(["/usr/sbin/sysctl", "-n", key], text=True,
                                           stderr=subprocess.DEVNULL).strip()
        try:
            cpu = sysctl("machdep.cpu.brand_string")
            ram = int(sysctl("hw.memsize"))
        except (OSError, subprocess.CalledProcessError, ValueError):
            print("Limited hardware metadata. Use --device to supply details.", file=sys.stderr)
    elif sys.platform.startswith("linux"):
        ram = os.sysconf("SC_PHYS_PAGES") * os.sysconf("SC_PAGE_SIZE")
        info = Path("/proc/cpuinfo")
        if info.exists():
            cpu = next((s.split(":", 1)[1].strip() for s in info.read_text().splitlines()
                        if s.startswith("model name")), cpu)
    return dict(cpu=cpu, memory_gib=round(ram / 2**30, 1) if ram else None,
                os=platform.platform(), python=platform.python_version())


class Local:
    """No proxy, redirects, downloads or cloud fallback."""
    def __init__(self, port):
        self.port = port

    def api(self, path, payload=None):
        conn = http.client.HTTPConnection("127.0.0.1", self.port, timeout=90)
        try:
            data = json.dumps(payload).encode() if payload is not None else None
            conn.request("POST" if data else "GET", "/api/" + path, data,
                         {"Content-Type": "application/json"})
            res = conn.getresponse()
            if res.status != 200:
                raise ValueError(f"Ollama /api/{path} returned HTTP {res.status}")
            if not payload or not payload.get("stream"):
                answer = json.load(res)
                if not isinstance(answer, dict) or "error" in answer:
                    raise ValueError(f"Ollama /api/{path} failed")
                return answer
            output = []
            for line in res:
                part = json.loads(line)
                if "error" in part:
                    raise ValueError("Ollama reported an inference error")
                output.append(part.get("message", {}).get("content", ""))
                if part.get("done"):
                    return "".join(output), part.get("done_reason", "unknown")
            raise ValueError("Incomplete Ollama stream")
        except ConnectionRefusedError as exc:
            raise ValueError(f"No Ollama server answered on 127.0.0.1:{self.port}. "
                             "Start your local server or check --port.") from exc
        finally:
            conn.close()

    def inventory(self, pins, requested, allow):
        tags = {m["name"]: m for m in self.api("tags")["models"]}
        runtime = self.api("version")["version"]
        selected = {}
        for tag in requested:
            spec = pins["models"].get(tag)
            item = tags.get(tag)
            if not item:
                raise ValueError(f"Missing local model {tag}. Choose an installed tag with --models.")
            if item.get("remote_host") or item.get("remote_model") or "cloud" in tag.lower():
                raise ValueError(f"Remote model rejected: {tag}")
            details = self.api("show", {"model": tag})
            if details.get("remote_host") or details.get("remote_model"):
                raise ValueError(f"Remote model rejected: {tag}")
            digest = item["digest"].removeprefix("sha256:")
            if not re.fullmatch("[a-f0-9]{64}", digest):
                raise ValueError(f"Missing full model digest for {tag}")
            actual = dict(digest=digest, quantization=item["details"]["quantization_level"],
                          batch=spec["batch"] if spec else 128)
            if not allow and (spec != actual or runtime != pins["runtime"]):
                raise ValueError(f"Reference mismatch for {tag} or Ollama {runtime}. "
                                 "Use --explore for a separately labeled comparison.")
            selected[tag] = actual
        if self.api("ps")["models"]:
            raise ValueError("Use an idle Ollama instance. A model is already loaded.")
        return dict(runtime=runtime, models=selected)


def schedule(meta):
    for tag in meta["models"]:
        for rep in range(meta["repeats"]):
            for i, task in enumerate(meta["suite"]["tasks"]):
                arms = list(meta["arms"])
                start = (rep + i) % len(arms)
                for arm in arms[start:] + arms[:start]:
                    yield tag, task, rep + 1, arm


def request(meta, tag, task, rep, arm):
    messages = [{"role": "system", "content": meta["suite"]["instructions"] + meta["arms"][arm]},
                {"role": "user", "content": "\n".join(task["records"] + [task["question"]])}]
    opts = dict(meta["options"], seed=task["seed"] + (rep - 1) * 100,
                num_batch=meta["models"][tag]["batch"])
    return dict(model=tag, messages=messages, options=opts, think=False, stream=True, keep_alive="90s")


def capture(api, meta, folder):
    active = None
    try:
        with (folder / "responses.jsonl").open("x", encoding="utf-8") as log:
            for tag, task, rep, arm in schedule(meta):
                if active != tag:
                    if active:
                        api.api("generate", dict(model=active, keep_alive=0, stream=False))
                        active = None
                    if api.api("ps")["models"]:
                        raise ValueError("Ollama is busy. Use a dedicated idle instance.")
                    print("Running", tag, flush=True)
                    active = tag
                payload = request(meta, tag, task, rep, arm)
                start = time.perf_counter()
                answer, reason = api.api("chat", payload)
                ms = round((time.perf_counter() - start) * 1000, 1)
                row = dict(model=tag, case=task["id"], repeat=rep, arm=arm,
                           answer=answer, reason=reason, ms=ms)
                print(json.dumps(row), file=log, flush=True)
    finally:
        if active:
            api.api("generate", dict(model=active, keep_alive=0, stream=False))


def replay(meta, records):
    validate(meta["suite"])
    expected = {(m, t["id"], r, a): t for m, t, r, a in schedule(meta)}
    result = []
    for row in records:
        key = tuple(row[k] for k in ("model", "case", "repeat", "arm"))
        task = expected.pop(key, None)
        if not task:
            raise ValueError(f"Duplicate or unexpected response: {key}")
        if not math.isfinite(row["ms"]) or row["ms"] < 0 or not isinstance(row["answer"], str):
            raise ValueError("Invalid response or timing")
        marks = score(task, row["answer"], row["reason"])
        sample = meta["arms"][row["arm"]].removeprefix(" Example format: ")
        result.append({**row, **marks, "echo": bool(sample and row["answer"].strip() == sample)})
    if expected:
        raise ValueError(f"Incomplete run. Missing {len(expected)} responses.")
    return result


def demo():
    data = load(DEMO)
    if data["suite_sha256"] != fingerprint(SUITE) or data["models_sha256"] != fingerprint(PINS):
        raise ValueError("Recorded example requires the original suite and model pins")
    meta = dict(**load(PINS), suite=load(SUITE), hardware=data["hardware"],
                mode="Recorded example · Fieldbook 4.3 subset", options=OPTIONS,
                repeats=3, arms={"base": ""}, date="2026-12-19", recorded_example=True)
    rows = [dict(zip(data["columns"], row, strict=True), reason="stop", arm="base")
            for row in data["rows"]]
    return meta, replay(meta, rows)


def compare_demo(meta, rows):
    """Compare a complete standard run with the published example using today's scorer."""
    reference, baseline = demo()
    for field in ("runtime", "models", "suite", "options", "arms", "repeats"):
        if meta[field] != reference[field]:
            raise ValueError(f"Cannot compare with demo: {field} differs. Replay without --compare-demo.")
    def key(row):
        return row["model"], row["case"], row["repeat"], row["arm"]

    checks = ("values", "sources", "format", "accepted")
    measured = {key(r): r for r in rows}
    counts = {"trials": len(baseline), "exact_answers": 0, "matching_full_pass_decisions": 0,
              "matching_grades": 0, "total_grades": len(checks) * len(baseline)}
    differences = []
    for old in baseline:
        new = measured[key(old)]
        exact = new["answer"] == old["answer"]
        changed = [k for k in checks if old[k] != new[k]]
        counts["exact_answers"] += exact
        counts["matching_full_pass_decisions"] += "accepted" not in changed
        counts["matching_grades"] += len(checks) - len(changed)
        if not exact or changed:
            differences.append(dict(model=old["model"], case=old["case"], repeat=old["repeat"],
                                    exact_answer=exact, changed_checks=changed))
    return dict(**counts, differences=differences)


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    sub = parser.add_subparsers(required=True, dest="command")
    example = sub.add_parser("demo", help="score 75 saved answers offline")
    output_help = "new output directory (default: a unique folder under runs/)"
    example.add_argument("--out", type=Path, help=output_help)
    rescore = sub.add_parser("replay", help="check and rescore a completed run offline")
    rescore.add_argument("folder", type=Path, help="completed live run with complete.json")
    rescore.add_argument("--out", type=Path, help=output_help)
    rescore.add_argument("--compare-demo", action="store_true",
                         help="compare a standard five-model run with all 75 published replies")
    for cmd in ("check", "run"):
        p = sub.add_parser(cmd, help="check local pins" if cmd == "check" else "measure local models")
        p.add_argument("--port", type=int, default=11434, help="Ollama loopback port (default: 11434)")
        p.add_argument("--models", nargs="+", help="exact installed tag(s), default all five")
        p.add_argument("--explore", action="store_true", help="allow other local builds or runtime")
        p.add_argument("--suite", type=Path, default=SUITE, help="task file (default: suite.json)")
        if cmd == "run":
            p.add_argument("--out", type=Path, help=output_help)
            p.add_argument("--repeats", type=int, choices=range(1, 11), default=3,
                           help="trials per task and condition (default: 3)")
            p.add_argument("--probe", action="store_true", help="compare two example strings with baseline")
            p.add_argument("--device", help="optional accelerator or hardware note")
    args = parser.parse_args(argv)
    stamp = datetime.now(timezone.utc).strftime("%Y%m%dT%H%M%S%fZ")
    comparison = None
    if args.command == "demo":
        meta, rows = demo()
    elif args.command == "replay":
        if not (args.folder / "manifest.json").exists():
            raise ValueError("Replay needs a live run folder. To rescore the bundled answers, use demo.")
        if not (args.folder / "complete.json").exists() or load(args.folder / "complete.json") != receipt(args.folder):
            raise ValueError("Incomplete or altered run. Check the manifest and response log.")
        meta = load(args.folder / "manifest.json")
        original = meta.get("source", {}).get("sha256")
        if original and original != source_info()["sha256"]:
            print("Runner files differ from the capture. Replay uses the current scorer and report.",
                  file=sys.stderr)
        records = (args.folder / "responses.jsonl").read_text(encoding="utf-8").splitlines()
        rows = replay(meta, map(json.loads, records))
        if args.compare_demo:
            comparison = compare_demo(meta, rows)
    else:
        suite, pins = load(args.suite), load(PINS)
        validate(suite)
        tags = args.models or list(pins["models"])
        if len(set(tags)) != len(tags) or not 1 <= args.port <= 65535:
            raise ValueError("Use distinct model tags and a valid port")
        api = Local(args.port)
        inventory = api.inventory(pins, tags, args.explore)
        if args.command == "check":
            print(json.dumps(inventory, indent=2))
            return
        meta = dict(**inventory, suite=suite, hardware=hardware(), date=stamp,
                    source=source_info(), port=args.port,
                    device=args.device, repeats=args.repeats, options=OPTIONS,
                    arms=EXAMPLES if args.probe else {"base": ""},
                    mode="Local exploration" if args.explore else "Local run · pinned builds")
    folder = args.out or Path("runs") / (args.command + "-" + stamp)
    try:
        folder.mkdir(mode=0o700, parents=True, exist_ok=False)
    except FileExistsError as exc:
        raise ValueError(f"{folder} already exists. Choose a new --out folder or omit --out.") from exc
    if args.command == "run":
        save(folder / "manifest.json", meta)
        capture(api, meta, folder)
        if api.inventory(pins, tags, args.explore) != inventory:
            raise ValueError("Runtime or models changed during measurement")
        lines = (folder / "responses.jsonl").read_text(encoding="utf-8").splitlines()
        rows = replay(meta, map(json.loads, lines))
        save(folder / "complete.json", receipt(folder))
    save(folder / "scores.json", rows)
    report(meta, rows, folder)
    if comparison:
        save(folder / "comparison.json", comparison)
        print(f'Exact answers: {comparison["exact_answers"]}/{comparison["trials"]} · '
              f'Matching grades: {comparison["matching_grades"]}/{comparison["total_grades"]} · '
              f'Matching full-pass decisions: {comparison["matching_full_pass_decisions"]}/{comparison["trials"]}')
    print("Report:", (folder / "index.html").resolve())


if __name__ == "__main__":
    try:
        main()
    except (ValueError, TypeError, KeyError, OSError, http.client.HTTPException) as exc:
        sys.exit(f"Benchmark stopped: {exc}")
