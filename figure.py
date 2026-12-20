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


def speed_plot():
    """Place markers using the unrounded medians. Labels are set for this fixed demo."""
    _, rows = demo()
    svg = ['<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 1200 740" width="1200" height="740" role="img" aria-labelledby="title desc">',
           '<title id="title">Response time and full passes for five local models</title>',
           '<desc id="desc">Each dot represents fifteen trials. Left is faster. Higher means more full passes. The data table is in RESULTS.md.</desc>']
    add = svg.append
    dark, teal, muted = "#12383b", "#007463", "#476464"

    def label(x, y, value, size=22, color=dark, bold=400, anchor="start"):
        add(f'<text x="{x}" y="{y}" font-family="Arial, Helvetica, sans-serif" font-size="{size}" '
            f'font-weight="{bold}" fill="{color}" text-anchor="{anchor}">{escape(str(value))}</text>')

    def point(x, y, r, fill):
        add(f'<circle cx="{x}" cy="{y}" r="{r}" fill="{fill}"/>')

    def line(x1, y1, x2, y2, color="#cddbd5", width=1.5):
        add(f'<path d="M{x1} {y1} L{x2} {y2}" fill="none" stroke="{color}" stroke-width="{width}"/>')

    add('<rect width="1200" height="740" fill="#f7f8f3"/>')
    line(48, 38, 84, 38, teal, 6)
    label(98, 45, "LOCAL AI BENCHMARK     /     5 MODELS", 19, teal, 700)
    label(1152, 45, "APPLE M1 PRO     ·     16 GiB", 19, muted, 700, "end")
    label(45, 105, "How often did a fast answer pass?", 50, dark, 700)
    label(48, 148, "Each model answered five synthetic questions three times. A pass required the right", 23, muted)
    label(48, 179, "values, the exact source IDs and the requested format.", 23, muted)
    label(48, 231, "Full passes out of 15", 22, dark, 700)
    label(1152, 231, "Faster to the left", 21, muted, 400, "end")
    for i in range(9):
        y = 582 - 40 * i
        if i % 2 == 0:
            line(94, y, 1138, y, "#cbdad5" if i else "#759692")
            label(73, y + 7, i, 22, muted, anchor="end")
    for i in range(7):
        x = 94 + 174 * i
        line(x, 262, x, 582, "#dbe4de")
        label(x, 620, f"{i / 5:.1f}", 21, muted, anchor="middle")
    label(616, 661, "Median response time (seconds)", 22, bold=700, anchor="middle")
    line(48, 688, 1152, 688)
    label(48, 721, "Fieldbook 4.3 subset     /     75 recorded responses     /     Starter kit scoring", 19, muted)
    # Label origins and the ends of the leader lines, in SVG units.
    positions = {
        "Qwen3.5 9B": (832, 297, 1050, 302),
        "Qwen3.5 4B": (939, 446, 946, 484),
        "Gemma 4 E2B": (127, 508, 312, 532),
        "Granite 4.1 3B": (660, 540, 635, 558),
        "Ministral 3 3B": (355, 406, 523, 449),
    }
    for tag, name in NAMES.items():
        s = summarize([r for r in rows if r["model"] == tag])
        seconds, passes = s["median_ms"] / 1000, s["accepted"]
        x, y = round(94 + 870 * seconds, 2), 582 - 40 * passes
        lx, ly, ex, ey = positions[name]
        color = teal if passes else "#ae5026"
        line(x, y, ex, ey, color, 2)
        point(x, y, 19, "#cceae0" if passes else "#f7dfcc")
        point(x, y, 11, color)
        add(f'<rect x="{lx - 6}" y="{ly - 25}" width="210" height="62" fill="#f7f8f3"/>')
        label(lx, ly, name, 26, bold=700)
        label(lx, ly + 30, f'{passes}/{s["n"]}   ·   {seconds:.2f} s', 22, color, 700)
    add("</svg>")
    return "\n".join(svg) + "\n"


if __name__ == "__main__":
    (ROOT / "examples" / "benchmark.svg").write_text(build(), encoding="utf-8")
    (ROOT / "examples" / "model-plot.svg").write_text(speed_plot(), encoding="utf-8")
