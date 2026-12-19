"""Acceptance rules for short, three-field business answers with citations."""
import re
from statistics import median

ID = r"[A-Z][0-9]+"
VALUE = r"[A-Z0-9._+-]+"
LIST = rf"\[{ID}(?:\s*,\s*{ID})*\]"
TAIL = re.compile(rf"({LIST}(?:\s*,?\s*{LIST})*)$")


def validate(suite):
    if not isinstance(suite.get("instructions"), str) or not suite["instructions"].strip():
        raise ValueError("Supply system instructions")
    if not isinstance(suite.get("tasks"), list) or not suite["tasks"]:
        raise ValueError("At least one task is required")
    ids = set()
    for t in suite["tasks"]:
        key = t["id"]
        if not re.fullmatch(r"[A-Za-z0-9_-]+", key) or key in ids:
            raise ValueError(f"Invalid or duplicate task ID: {key}")
        ids.add(key)
        for field in ("job", "title", "question", "reason"):
            if not isinstance(t[field], str) or not t[field].strip():
                raise ValueError(f"{key}: supply {field}")
        if type(t["seed"]) is not int or not 0 <= t["seed"] <= 2147480000:
            raise ValueError(f"{key}: invalid seed")
        if not isinstance(t["records"], list) or not t["records"]:
            raise ValueError(f"{key}: supply records")
        labels = set()
        for record in t["records"]:
            match = re.fullmatch(rf"\[({ID})\] .+", record)
            if not match or match[1] in labels:
                raise ValueError(f"{key}: each record needs a unique [A1] style ID")
            labels.add(match[1])
        values, refs = t["values"], t["sources"]
        if not isinstance(values, list) or len(values) != 3 or not all(
                isinstance(v, str) and re.fullmatch(VALUE, v) for v in values):
            raise ValueError(f"{key}: use three uppercase single-token values")
        if not isinstance(refs, list) or not refs or len(set(refs)) != len(refs) or not set(refs) <= labels:
            raise ValueError(f"{key}: invalid reference key")


def score(task, text, reason="stop"):
    """Conservative extraction. Never infer missing values from the answer key."""
    raw = text.strip().upper()
    tail = TAIL.search(raw)
    body = raw[:tail.start()].rstrip() if tail else raw
    refs = re.findall(ID, tail[1]) if tail else []
    single_line = "\n" not in body and "\r" not in body
    # Only a final citation block is allowed. Extra bracketed claims invalidate support.
    sources = ("[" not in body and "]" not in body and
               len(set(refs)) == len(refs) and set(refs) == set(task["sources"]))
    if body.endswith(("|", ",")):
        body = body[:-1].rstrip()
    fields = [s.strip() for s in re.split(r"[,|]", body)]
    readable = len(fields) == 3 and single_line and all(re.fullmatch(VALUE, s) for s in fields)
    grammar = rf"{VALUE}\s*\|\s*{VALUE}\s*\|\s*{VALUE}\s*\|\s*{LIST}"
    complete = reason == "stop"
    values = bool(complete and readable and fields == task["values"])
    sources = bool(complete and sources)
    layout = bool(complete and re.fullmatch(grammar, raw) and single_line)
    return dict(values=values, sources=sources, format=layout,
                accepted=values and sources and layout)


def summarize(rows):
    if not rows:
        raise ValueError("Empty comparison")
    return {**{key: sum(x[key] for x in rows) for key in
               ("values", "sources", "format", "accepted")},
            "n": len(rows), "median_ms": median(x["ms"] for x in rows)}
