"""Package saved parser results for a public example or standalone local dashboard."""
from datetime import datetime
import json
from pathlib import Path

NAMES = {"qwen3.5:4b-q4_K_M": "Qwen3.5 4B", "qwen3.5:9b-q4_K_M": "Qwen3.5 9B",
         "granite4.1:3b": "Granite 4.1 3B", "gemma4:e2b-it-q4_K_M": "Gemma 4 E2B",
         "ministral-3:3b": "Ministral 3 3B"}

DOCS = Path(__file__).resolve().parent / "docs"
ASSETS = ("docs/index.html", "docs/style.css", "docs/score.js", "docs/app.js")


def display_date(value):
    # Live manifests retain the original compact UTC instant. Demo dates are day-only.
    if value.endswith("Z"):
        instant = datetime.strptime(value, "%Y%m%dT%H%M%S%fZ")
        return instant.strftime("%Y-%m-%d %H:%M:%S UTC")
    return value


def workload_label(job, subset):
    # Only relabel the shipped workloads. Custom suite names should survive replay.
    ids = frozenset(t["id"] for t in subset)
    if job == "Policy" and ids == {"S1", "S2"}:
        return "Refunds"
    if job == "Reconciliation" and ids == {"E3"}:
        return "Invoice"
    return job


def dataset(meta, rows):
    tasks = meta["suite"]["tasks"]
    keys = list(dict.fromkeys(t["job"] for t in tasks))
    jobs = [workload_label(k, [t for t in tasks if t["job"] == k]) for k in keys]
    models = [{"tag": tag, "name": NAMES.get(tag, tag)} for tag in meta["models"]]
    indices = {m["tag"]: i for i, m in enumerate(models)}
    fields = ("case", "repeat", "arm", "ms", "reason", "answer", "values", "sources",
              "format", "accepted")
    demo = meta.get("recorded_example", False)
    hardware = meta["hardware"]
    info = [display_date(meta["date"]), hardware.get("cpu"), hardware.get("os"),
            "Ollama " + meta["runtime"]]
    return {
        "label": "Fieldbook 4.3 · Recorded sample" if demo else "Local run",
        "origin": " · ".join(str(x) for x in info if x),
        "description": ("These 75 saved replies come from five selected synthetic tasks on one "
                        "Mac. Three trials per task do not establish a general model ranking."
                        if demo else "This local report contains your run data. Review it before sharing."),
        "jobs": jobs, "models": models, "arms": list(meta["arms"]),
        "tasks": [dict(t, jobIndex=keys.index(t["job"])) for t in tasks],
        "rows": [dict({key: r[key] for key in fields}, modelIndex=indices[r["model"]])
                 for r in rows],
    }


def script(meta, rows):
    # No user-provided HTML or closing script tags can cross into the page.
    data = json.dumps(dataset(meta, rows), ensure_ascii=True, allow_nan=False,
                      separators=(",", ":")).replace("<", r"\u003c")
    return "const benchmarkData = " + data + ";\n"


def standalone(meta, rows):
    page = (DOCS / "index.html").read_text(encoding="utf-8")
    css = (DOCS / "style.css").read_text(encoding="utf-8")
    page = page.replace('<link rel="stylesheet" href="style.css">', f"<style>{css}</style>")
    for name in ("score.js", "app.js"):
        code = (DOCS / name).read_text(encoding="utf-8")
        page = page.replace(f'<script src="{name}"></script>', f"<script>{code}</script>")
    return page.replace('<script src="example.js"></script>', f"<script>{script(meta, rows)}</script>")


if __name__ == "__main__":
    # There is deliberately no run-path option on the public export command.
    from bench import demo
    (DOCS / "example.js").write_text(script(*demo()), encoding="utf-8")
