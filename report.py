"""Self-contained HTML, including the evidence behind every score."""
from html import escape
from pathlib import Path
from scoring import summarize

METRICS = [("values", "Values"), ("sources", "Sources"), ("format", "Format"),
           ("accepted", "Full pass")]


def esc(value):
    return escape(str(value))


def result(row):
    return "".join(f'<span class="s{int(row[k])}">{label} {"✓" if row[k] else "×"}</span>'
                   for k, label in METRICS)


def table(meta, rows):
    lines = []
    for model in meta["models"]:
        for arm in meta["arms"]:
            block = [r for r in rows if r["model"] == model and r["arm"] == arm]
            s = summarize(block)
            name = esc(model) + (f' · {esc(arm)}' if len(meta["arms"]) > 1 else "")
            cells = "".join(f'<td><b>{s[k]}</b> / {s["n"]}<meter min="0" '
                            f'max="{s["n"]}" value="{s[k]}"></meter></td>' for k, _ in METRICS)
            extra = ""
            if len(meta["arms"]) > 1:
                echoes = sum(r["echo"] for r in block)
                extra = f'<td>{echoes if arm != "base" else "—"}</td>'
            lines.append(f'<tr><th scope="row">{name}</th>{cells}{extra}'
                         f'<td>{s["median_ms"]/1000:.2f} s</td></tr>')
    labels = "".join(f"<th>{label}</th>" for _, label in METRICS)
    probe = "<th>Exact echoes</th>" if len(meta["arms"]) > 1 else ""
    return ('<div class="scroll" tabindex="0"><table><thead><tr><th>Model</th>' + labels +
            probe + '<th>Median time</th></tr></thead><tbody>' + "".join(lines) + '</tbody></table></div>')


def case(task, rows):
    inputs = "".join(f"<li>{esc(r)}</li>" for r in task["records"])
    key = " | ".join(task["values"] + ["[" + ", ".join(task["sources"]) + "]"])
    chunks = []
    for row in rows:
        if row["case"] != task["id"]:
            continue
        name = esc(row["model"])
        label = f'{esc(row["arm"])} · trial {esc(row["repeat"])} · {row["ms"]/1000:.2f} s'
        warning = "" if row["reason"] == "stop" else f' · {esc(row["reason"])}'
        chunks.append(f'<article><div><strong>{name}</strong> <small>{label}{warning}</small></div>'
                      f'<pre>{esc(row["answer"]) or "(empty)"}</pre>{result(row)}</article>')
    return (f'<details><summary>{esc(task["id"])} &nbsp; {esc(task["title"])}</summary>'
            f'<ul>{inputs}</ul><p>{esc(task["question"])}</p><div class="key">'
            f'<b>Expected</b><pre>{esc(key)}</pre>{esc(task["reason"])}</div>'
            + "".join(chunks) + '</details>')


def report(meta, rows, folder):
    tasks = meta["suite"]["tasks"]
    jobs = list(dict.fromkeys(t["job"] for t in tasks))
    groups = [("All tasks", tasks)] + [(j, [t for t in tasks if t["job"] == j]) for j in jobs]
    sections = []
    for i, (title, subset) in enumerate(groups):
        ids = {t["id"] for t in subset}
        block = [r for r in rows if r["case"] in ids]
        sessions = "".join(case(t, block) for t in subset)
        sections.append(f'<section id="job{i}" {"" if i == 0 else "hidden"}>'
                        + table(meta, block) + '<h2>Check the evidence</h2>' + sessions + '</section>')
    options = "".join(f'<option value="job{i}">{esc(title)} ({len(ts)})</option>'
                      for i, (title, ts) in enumerate(groups))
    env = meta["hardware"]
    system = " · ".join(esc(x) for x in [env.get("cpu"), env.get("os"),
                         str(env["memory_gib"])+" GiB" if env.get("memory_gib") else "",
                         meta.get("device"), "Ollama "+meta["runtime"]] if x)
    extra = ""
    if len(meta["arms"]) > 1:
        extra = "<p>Exact echoes count verbatim replies matching the displayed example after trimming.</p>"
    style = Path(__file__).with_name("report.css").read_text(encoding="utf-8")
    page = f"""<!doctype html>
<html lang="en"><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1">
<title>Local AI benchmark · {esc(meta["mode"])}</title><style>{style}</style>
<main><header><div>LOCAL AI BENCHMARK &nbsp; / &nbsp; {esc(meta["date"][:10])}</div>
<h1>Which model fits the job?</h1><p>{esc(meta["mode"])} · {len(rows)} responses</p>
<small>{system}</small></header>
<label>Workload &nbsp; <select onchange="for(const el of document.querySelectorAll('section')) el.hidden=el.id!==this.value">{options}</select></label>
<p>Counts show individual responses. A full pass needs all three values, the exact source set and
the requested format. Median time includes model loading when it occurred.</p>{extra}
{''.join(sections)}
<footer>{esc(meta["repeats"])} trial(s) per task and condition · Small samples can be misleading.
Review failed answers before choosing a model.</footer></main></html>"""
    (folder / "index.html").write_text(page, encoding="utf-8")
    for name in meta["models"]:
        for arm in meta["arms"]:
            s = summarize([r for r in rows if r["model"] == name and r["arm"] == arm])
            print(name, arm, " ".join(f'{k}={s[k]}/{s["n"]}' for k, _ in METRICS),
                  f'median={s["median_ms"]/1000:.2f}s')
