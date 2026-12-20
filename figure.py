"""Rebuild the README, results and profile charts from the 75 recorded responses."""
from html import escape
from bench import ROOT, demo
from scoring import summarize
from dashboard import NAMES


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
    label(45, 105, "The slowest model had the most full passes", 46, dark, 700)
    label(48, 148, "Each dot shows one model’s median response time and full passes across 15 trials.", 23, muted)
    label(48, 179, "Passing required correct values, the exact source IDs and the requested format.", 23, muted)
    label(48, 231, "Full passes out of 15", 22, dark, 700)
    label(1152, 231, "Faster models appear on the left", 21, muted, 400, "end")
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
        line(x, y, ex, ey, teal, 2)
        point(x, y, 19, "#cceae0")
        point(x, y, 11, teal)
        add(f'<rect x="{lx - 6}" y="{ly - 25}" width="210" height="62" fill="#f7f8f3"/>')
        label(lx, ly, name, 26, bold=700)
        label(lx, ly + 30, f'{passes}/{s["n"]}   ·   {seconds:.2f} s', 22, teal, 700)
    add("</svg>")
    return "\n".join(svg) + "\n"


def trial_matrix():
    """Display every trial, grouped by task, in the original repeat order."""
    _, rows = demo()
    ink, muted, teal = "#12383b", "#456460", "#006f64"
    light, white = "#92ecda", "#fff"
    svg = ['<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 1200 746" width="1200" height="746" role="img" aria-labelledby="title desc">',
           '<title id="title">Five local models tested on one Mac</title>',
           '<desc id="desc">Five synthetic tasks with three trials per model. An $82 refund needs review at a $70 limit and qualifies for automatic approval at $90. Dollars are illustrative. Qwen3.5 9B passed all six reference trials but none of the refund trials. Qwen3.5 4B and Ministral each passed two different refund trials.</desc>']

    def box(x, y, w, h, color, radius=0):
        svg.append(f'<rect x="{x}" y="{y}" width="{w}" height="{h}" fill="{color}" rx="{radius}" stroke="none" stroke-width="2"/>')

    def line(path, color, width):
        svg.append(f'<path d="{path}" fill="none" stroke="{color}" stroke-width="{width}" stroke-linejoin="round" stroke-linecap="round"/>')

    def label(x, y, text, size=22, color=ink, weight=700, anchor="middle"):
        svg.append(f'<text x="{x}" y="{y}" font-family="Arial, Helvetica, sans-serif" font-size="{size}" fill="{color}" '
                   f'font-weight="{weight}" text-anchor="{anchor}">{escape(str(text))}</text>')

    def mark(x, y, passed):
        fill = teal if passed else "none"
        stroke = teal if passed else "#8ea6a3"
        svg.append(f'<circle cx="{x}" cy="{y}" r="10" fill="{fill}" stroke="{stroke}" stroke-width="2.3"/>')
        if passed:
            line(f"M{x - 5} {y}l3 4 7 -8", white, 2.4)

    box(0, 0, 1200, 746, "#f7f8f3")
    box(0, 0, 1200, 174, ink)
    line("M44 37H80", light, 6)
    label(94, 44, "LOCAL AI BENCHMARK    /    FIVE MODELS", 19, light, 700, "start")
    label(1156, 44, "APPLE M1 PRO    ·    16 GiB", 18, "#d7e8e3", 700, "end")
    label(44, 103, "Which tasks did each model pass?", 48, white, 700, "start")
    label(45, 146, "Qwen3.5 9B passed all six reference trials. It fell short on all six refund trials.", 23, "#d7e8e3", 400, "start")
    label(45, 239, "Model", 23, ink, 700, "start")
    for x, name in [(411, "Reference"), (667, "$82 refund request"), (862, "Invoice"), (999, "Passes"), (1113, "Median")]:
        label(x, 207, name)
    for x, half in [(411, 113), (667, 113), (862, 56)]:
        line(f"M{x - half} 219h{half * 2}", "#bfd1c8", 2)
    columns = [(350, "K2", "Shelf"), (472, "K3", "Relay"), (606, "S1", "Limit $70"),
               (728, "S2", "Limit $90"), (862, "E3", "Vendor")]
    for x, _, title in columns + [(999, "", "of 15"), (1113, "", "time")]:
        label(x, 245 if title.startswith("Limit") else 254, title, 20, muted, 400)
    label(606, 270, "Review", 18)
    label(728, 270, "Auto-approve", 18)
    summaries = {tag: summarize([r for r in rows if r["model"] == tag]) for tag in NAMES}
    outcomes = {(r["model"], r["case"], r["repeat"]): r["accepted"] for r in rows}
    order = sorted(summaries, key=lambda tag: (-summaries[tag]["accepted"], summaries[tag]["median_ms"]))
    for i, tag in enumerate(order):
        y = 312 + i * 64
        box(26, y - 29, 1148, 60, "#eaf1ed" if i % 2 else white, 5)
        label(44, y + 8, NAMES[tag], 24, ink, 700, "start")
        for x, case, _ in columns:
            for repeat in (1, 2, 3):
                mark(x + (repeat - 2) * 31, y, outcomes[tag, case, repeat])
        label(999, y + 9, summaries[tag]["accepted"], 26)
        label(1113, y + 8, f'{summaries[tag]["median_ms"]/1000:.2f} s', 23, ink, 400)
    mark(55, 648, True)
    label(78, 656, "Full pass", 22, ink, 700, "start")
    mark(226, 648, False)
    label(249, 656, "Missed at least one check", 22, ink, 400, "start")
    label(1154, 656, "Each circle is one trial. Five tasks, 75 responses.", 21, muted, 400, "end")
    line("M44 682H1156", "#c6d7cf", 2)
    label(44, 720, "Full pass = correct values, exact source IDs and requested format. Dollar signs are illustrative.", 22, muted, 400, "start")
    svg.append("</svg>")
    return "\n".join(svg) + "\n"


def dashboard_preview():
    """Show the dashboard's opening comparison without changing the saved grades."""
    _, rows = demo()
    ink, sea, light = "#102f33", "#087363", "#8de5c6"
    parts = ['<svg xmlns="http://www.w3.org/2000/svg" width="1200" height="504" viewBox="0 0 1200 504" role="img" aria-labelledby="title desc">',
             '<title id="title">Would you accept this answer?</title>',
             '<desc id="desc">The dashboard compares strict passes with replies matching the values and exact citations regardless of format.</desc>']

    def box(x, y, w, h, color, r=0):
        parts.append(f'<rect x="{x}" y="{y}" width="{w}" height="{h}" fill="{color}" rx="{r}"/>')

    def label(x, y, text, size=22, color=ink, weight=400, anchor="start"):
        parts.append(f'<text x="{x}" y="{y}" fill="{color}" font-family="Arial, Helvetica, sans-serif" '
                     f'font-size="{size}" font-weight="{weight}" text-anchor="{anchor}">{escape(str(text))}</text>')

    def counts(group):
        return (sum(r["accepted"] for r in group),
                sum(r["values"] and r["sources"] for r in group))

    strict, flex = counts(rows)
    box(0, 0, 1200, 504, "#f5f8f4")
    box(0, 0, 1200, 153, ink)
    for n, width in enumerate([22, 34, 14]):
        box(43, 26 + n * 9, width, 5, light)
    label(92, 45, "LOCAL AI BENCHMARK    /    INTERACTIVE", 19, light, 700)
    label(41, 114, "Would you accept this answer?", 48, "white", 700)
    box(878, 48, 279, 60, light, 12)
    label(1017, 86, "Open dashboard  ↗", 24, ink, 700, "middle")
    box(40, 184, 328, 278, "#ddf2e9", 14)
    label(65, 226, f"{len(rows)} SAVED REPLIES", 18, sea, 700)
    label(65, 302, f"{strict} → {flex}", 62, ink, 700)
    label(65, 340, "accepted replies", 26, ink, 700)
    label(65, 390, "Same values and sources.", 21)
    label(65, 422, "Only the format rule changes.", 21)
    label(410, 211, "Passes per model", 23, ink, 700)
    label(999, 211, "Strict", 20, ink, 700, "end")
    label(1155, 211, "Flexible", 20, sea, 700, "end")
    tally = [(name, [r for r in rows if r["model"] == tag]) for tag,name in NAMES.items()]
    for i,(name,group) in enumerate(sorted(tally, key=lambda item: -counts(item[1])[1])):
        y = 254 + i*47
        a,b = counts(group)
        label(410, y + 7, name, 23, ink, 600)
        box(608, y - 9, 300, 17, "#dfe8e2", 4)
        box(608, y - 9, b * 300 / len(group), 17, "#43c3a2", 4)
        box(608, y - 9, a * 300 / len(group), 17, ink, 3)
        label(999, y + 7, f"{a}/{len(group)}", 22, ink, 400, "end")
        label(1155, y + 7, f"{b}/{len(group)}", 22, sea, 700, "end")
    parts.append("</svg>")
    return "\n".join(parts) + "\n"


if __name__ == "__main__":
    (ROOT / "examples" / "benchmark.svg").write_text(build(), encoding="utf-8")
    (ROOT / "examples" / "model-plot.svg").write_text(speed_plot(), encoding="utf-8")
    (ROOT / "examples" / "trials.svg").write_text(trial_matrix(), encoding="utf-8")
    (ROOT / "examples" / "dashboard.svg").write_text(dashboard_preview(), encoding="utf-8")
