"""Rebuild the README comparison from the same 75 scored responses as the demo."""
from html import escape
from bench import ROOT, demo
from scoring import summarize

NAMES = {"qwen3.5:4b-q4_K_M": "Qwen3.5 4B", "qwen3.5:9b-q4_K_M": "Qwen3.5 9B",
         "granite4.1:3b": "Granite 4.1 3B", "gemma4:e2b-it-q4_K_M": "Gemma 4 E2B",
         "ministral-3:3b": "Ministral 3 3B"}


def build():
    meta, rows = demo()
    jobs = {t["id"]: t["job"] for t in meta["suite"]["tasks"]}
    parts = ['<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 1200 738" width="1200" height="738" role="img" aria-labelledby="title desc">',
             '<title id="title">Five local AI models tested on one Mac</title>',
             '<desc id="desc">Full passes per workload and median response time. See the text table in the worked example.</desc>']
    add = parts.append

    def box(x, y, w, h, fill, radius=0):
        add(f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="{radius}" fill="{fill}"/>')

    def label(x, y, value, size=22, color="#173536", bold=400, anchor="start"):
        add(f'<text x="{x}" y="{y}" font-family="Arial, Helvetica, sans-serif" font-size="{size}" '
            f'font-weight="{bold}" fill="{color}" text-anchor="{anchor}">{escape(str(value))}</text>')

    box(0, 0, 1200, 738, "#f6f7f2")
    box(0, 0, 1200, 180, "#102f33")
    box(48, 34, 30, 5, "#5edbbb")
    label(92, 43, "LOCAL AI BENCHMARK    /    DEC 2026", 17, "#8cebd0", 700)
    label(1152, 43, "APPLE M1 PRO    ·    16 GiB", 17, "#c1d6d4", 700, "end")
    label(46, 105, "Five models. Same Mac. Different jobs.", 49, "#ffffff", 700)
    label(48, 148, "5 synthetic tasks   ×   3 trials   ×   5 local models   =   75 recorded responses", 24, "#d9ebe7")
    columns = [402, 576, 738, 914, 1080]
    label(48, 226, "Model", 22, bold=700)
    for x, name in zip(columns, ["Reference", "Refunds", "Invoice", "All tasks", "Median"]):
        label(x, 226, name, 22, bold=700, anchor="middle")
    for idx, (tag, title) in enumerate(NAMES.items()):
        runs = [r for r in rows if r["model"] == tag]
        y = 246 + idx * 74
        box(30, y, 1140, 72, "#ffffff" if idx % 2 == 0 else "#edf1ec", 5)
        label(48, y + 45, title, 24, bold=700)
        for x, job in zip(columns, ["Reference", "Policy", "Reconciliation", None]):
            s = summarize([r for r in runs if job is None or jobs[r["case"]] == job])
            n, k = s["n"], s["accepted"]
            if k:
                box(x - 64, y + 10, 128, 52, "#096956" if k == n else "#c8eade", 8)
            label(x, y + 45, f"{k} / {n}", 24, "#ffffff" if k == n else "#173536",
                  700 if k else 400, "middle")
        label(columns[-1], y + 45, f'{summarize(runs)["median_ms"]/1000:.2f} s', 24, anchor="middle")
    box(48, 636, 1104, 2, "#ced9d2")
    label(48, 674, "Full pass = correct values + exact source IDs + requested format.", 23, bold=700)
    label(48, 710, "Fieldbook 4.3 subset   ·   Starter kit scoring   ·   Median elapsed time per response", 20, "#49645e")
    add("</svg>")
    return "\n".join(parts) + "\n"


if __name__ == "__main__":
    (ROOT / "examples" / "benchmark.svg").write_text(build(), encoding="utf-8")
