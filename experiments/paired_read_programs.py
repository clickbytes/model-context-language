"""S14/S15: one two-read program or two separate scalar instructions."""

import argparse
from itertools import permutations
import json

import dual_reads as run
import handoff
from handoff_design import messages
from permutation_trial import compact

COLUMNS = ("status", "value", "ref")
LAYOUTS = tuple(permutations(COLUMNS))
ORDINAL = ("first", "second", "third")
PACKAGES = {
    "last": ("last",),
    "qualified": ("qualified",),
    "last_first": ("last", "qualified"),
    "qualified_first": ("qualified", "last"),
}
STYLES = ("words", "instructions")
# case, qualifier, records, output field per mode, and hand-written canonical [last, qualified] keys
DEVELOPMENT = [
    (
        "pending",
        "SET",
        [("SET", "18:50", "A8"), ("SET", "03:15", "B1"), ("HOLD", "23:05", "C9")],
        ("value", "value"),
        ["23:05", "03:15"],
    ),
    ("aligned", "SET", [("HOLD", 53, "Y1"), ("SET", 17, "M5")], ("ref", "ref"), ["M5", "M5"]),
    ("absent", "SET", [("NOT_SET", 0, "005"), ("HOLD", 1, "088")], ("ref", "ref"), ["088", None]),
    ("typed", "POSTED", [("POSTED", 0, "Q1"), ("HOLD", False, "B9")], ("value", "value"), [False, 0]),
    ("empty", "POSTED", [], ("value", "value"), [None, None]),
]
RESERVED = [
    ("leading", "SEALED", [("SEALED", 0, "08"), ("HELD", 20, "003")], ("ref", "value"), ["003", 0]),
    (
        "reversal",
        "SEALED",
        [("SEALED", "21:10", "Z9"), ("SEALED", "04:05", "A3"), ("OPEN", "23:55", "D9")],
        ("value", "ref"),
        ["23:55", "A3"],
    ),
    (
        "null-pair",
        "READY",
        [("ALREADY", False, "010"), ("PENDING", True, "002")],
        ("ref", "value"),
        ["002", None],
    ),
    ("empty-reserve", "OK", [], ("ref", "value"), [None, None]),
    (
        "text",
        "READY",
        [("READY", "READY", "0007"), ("NOT_READY", "READY", "READY")],
        ("ref", "ref"),
        ["READY", "0007"],
    ),
    ("one", "OK", [("OK", False, "X2")], ("ref", "value"), ["X2", False]),
    (
        "double",
        "OPEN",
        [("OPEN", "09:00", "P1"), ("WAIT", "10:10", "P2"), ("OPEN", "09:00", "P3")],
        ("value", "ref"),
        ["09:00", "P3"],
    ),
    ("case", "OK", [("OK", False, "0"), ("ok", 0, "1")], ("value", "value"), [0, False]),
    (
        "second",
        "OK",
        [("PENDING", "SET", "F5"), ("OK", "007", "R"), ("PENDING", "0", "007")],
        ("value", "value"),
        ["0", "007"],
    ),
    ("missing", "SET", [("set", "SET", "A3")], ("value", "ref"), ["SET", None]),
    ("same", "OK", [("OK", "F09", "D"), ("WAIT", "F09", "E")], ("value", "value"), ["F09", "F09"]),
    ("negative", "OK", [("OK", -3, "V9"), ("HOLD", 0, "M2")], ("ref", "value"), ["M2", -3]),
]


def system(style, package, layout, fields, label):
    modes = PACKAGES[package]
    tests = layout.index("status")
    literal = json.dumps(label)
    lines = []
    for mode in modes:
        col = layout.index(fields[0 if mode == "last" else 1])
        if style == "words":
            where = f" whose {ORDINAL[tests]} field equals {literal}" if mode == "qualified" else ""
            lines.append(f"The {ORDINAL[col]} field of the last row{where}.")
        else:
            where = f" WHERE {tests} == {literal}" if mode == "qualified" else ""
            lines.append(f"LAST {col}{where}")
    contract = (
        "Return one JSON scalar." if len(modes) == 1 else "Return one JSON array of results in query order."
    )
    legend = (
        ""
        if style == "words"
        else "Columns are zero-based. LAST reads the selected column in the last matching row. "
    )
    return legend + contract + " Use null for a query with no matching row.\n" + "\n".join(lines)


def same(a, b):
    return compact(a) == compact(b)


def make(study, fixture, layout_idx, style, package):
    case, label, rows, fields, pair = fixture
    valid = [r for r in rows if r[0] == label]
    independent = [
        rows[-1][COLUMNS.index(fields[0])] if rows else None,
        valid[-1][COLUMNS.index(fields[1])] if valid else None,
    ]
    if not same(independent, pair):
        raise ValueError(f"{case}: frozen keys disagree with source")
    layout = LAYOUTS[layout_idx]
    data = compact([[r[COLUMNS.index(col)] for col in layout] for r in rows])
    keys = [pair[0 if m == "last" else 1] for m in PACKAGES[package]]
    return dict(
        id=f"{study}-{case}-{layout_idx}-{style}-{package}",
        case=case,
        layout_idx=layout_idx,
        style=style,
        package=package,
        pair=pair,
        key=keys[0] if len(keys) == 1 else keys,
        messages=messages(system(style, package, layout, fields, label), data),
    )


def screen():
    return [
        make("s14", fixture, idx, style, package)
        for fixture in DEVELOPMENT
        for idx in range(6)
        for style in STYLES
        for package in PACKAGES
    ]


def verification(style, order):
    return [
        make("s15", fixture, i % 6, style, p)
        for i, fixture in enumerate(RESERVED)
        for p in ("last", "qualified", order)
    ]


def replay(study, profile, base, caps):
    expected = {r["id"]: r for r in run.profiled(study, profile, base)}
    seen = set()
    scored = []
    for c in caps:
        if c["id"] not in expected or c["id"] in seen:
            raise ValueError(f"Unknown or duplicate assignment {c['id']}")
        r = expected[c["id"]]
        seen.add(c["id"])
        handoff.verify_call(c, r["id"], r["messages"], model=run.PROFILES[profile])
        try:
            value = json.loads(c["answer"]) if c["answer"] is not None else None
            content = "correct" if c["answer"] is not None and same(value, r["key"]) else "wrong"
            if (
                content == "wrong"
                and len(PACKAGES[r["package"]]) == 2
                and same(value, list(reversed(r["key"])))
            ):
                content = "swapped"
        except ValueError:
            content = "malformed"
        scored.append((r, c, "transport" if c["error"] else content, content))
    return scored


def choose(encoder):
    from handoff_cost import text_size

    base = screen()
    hits = {p: replay("s14", p, base, handoff.read(run.path("s14", p))) for p in run.PROFILES}
    rank = []
    for style in STYLES:
        for order in ("last_first", "qualified_first"):
            cells = [
                [x for x in hits[p] if (x[0]["style"], x[0]["package"]) == (style, order)]
                for p in run.PROFILES
            ]
            counts = [sum(x[2] == "correct" for x in one) for one in cells]
            total = sum(text_size(encoder, x[1]) for x in cells[0])
            rank.append((-min(counts), -sum(counts), total, STYLES.index(style), order, style))
    result = min(rank)
    return {"style": result[-1], "order": result[-2], "screen_perfect_both": result[0] == -30}


if __name__ == "__main__":
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("study", choices=("s14", "s15"))
    cli.add_argument("command", choices=("collect", "replay"))
    args = cli.parse_args()
    if args.study == "s14":
        rows = screen()
    else:
        import tiktoken

        selected = choose(tiktoken.get_encoding("o200k_base"))
        rows = verification(selected["style"], selected["order"])
    if args.command == "collect":
        run.collect(args.study, rows)
    else:
        from collections import Counter

        for p in run.PROFILES:
            print(
                p,
                Counter(
                    (r["style"], r["package"], g)
                    for r, _, g, _ in replay(args.study, p, rows, handoff.read(run.path(args.study, p)))
                ),
            )
