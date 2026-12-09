"""S9/S10: compile two read operations; permute rows and columns; validate on reserved data."""

import argparse
from itertools import permutations
import json

import dual_reads as run
import handoff
from handoff_design import messages
from permutation_trial import compact

FIELDS = ("status", "value", "ref")
LAYOUTS = tuple(permutations(FIELDS))
ORDINALS = ("first", "second", "third")
ARMS = ("named", "ordinal", "indexed")
MODES = ("last", "qualified")
EVENTS = (("CONFIRMED", "16:55", "F1"), ("CONFIRMED", "05:05", "H8"), ("PROPOSED", "23:10", "U4"))


def instruction(arm, mode, layout, field, label):
    if mode not in MODES or len(layout) != len(FIELDS) or set(layout) != set(FIELDS):
        raise ValueError("Expected a known read mode and three distinct schema columns")
    if field not in layout or (mode == "qualified" and not isinstance(label, str)):
        raise ValueError("The requested column must exist and a qualified read needs a status literal")
    dest = layout.index(field)
    test = layout.index("status")
    literal = json.dumps(label, ensure_ascii=False)
    if arm == "named":
        where = f" whose status equals {literal}" if mode == "qualified" else ""
        schema = "Each row is [" + ",".join(layout) + "]. "
        return schema + f"Return the {field} of the last row{where} as a JSON scalar, or null if none."
    if arm == "ordinal":
        if mode == "last":
            return f"Return the last row's {ORDINALS[dest]} value as a JSON scalar, or null for []."
        return (
            f"Return the {ORDINALS[dest]} value of the last row whose {ORDINALS[test]} value equals "
            f"{literal} as a JSON scalar, or null if none."
        )
    if arm == "indexed":
        if mode == "last":
            return f"Return JSON scalar rows[-1][{dest}] (Python indexing), or null for []."
        return (
            f"Return a JSON scalar (Python None = null): "
            f"next((r[{dest}] for r in reversed(rows) if r[{test}]=={literal}),None)"
        )
    raise ValueError(f"Unknown spelling: {arm}")


def render(rows, layout):
    return compact([[r[FIELDS.index(col)] for col in layout] for r in rows])


def keys(rows, field, label):
    idx = FIELDS.index(field)
    last = rows[-1][idx] if rows else None
    filtered = next((r[idx] for r in reversed(rows) if r[0] == label), None)
    return {"last": last, "qualified": filtered}


def assignment(study, case, layout, field, label, rows, answers, mode, arm):
    return dict(
        id=f"{study}-{case}-{mode}-{arm}",
        case=case,
        arm=arm,
        mode=mode,
        field=field,
        layout=layout,
        label=label,
        key=answers[mode],
        divergent=compact(answers["last"]) != compact(answers["qualified"]),
        messages=messages(instruction(arm, mode, layout, field, label), render(rows, layout)),
    )


def screen():
    out = []
    for row_idx, rows in enumerate(permutations(EVENTS)):
        target = keys(rows, "value", "CONFIRMED")
        for col_idx, layout in enumerate(LAYOUTS):
            for mode in MODES:
                for arm in ARMS:
                    out.append(
                        assignment(
                            "s9",
                            f"r{row_idx}c{col_idx}",
                            layout,
                            "value",
                            "CONFIRMED",
                            rows,
                            target,
                            mode,
                            arm,
                        )
                    )
    return out


# Every fixture declares the expected last-row and last-qualifying-row values independently.
# Source tuples are (status, value, ref). Only these tuples are reordered for transmission.
RESERVED = [
    ("empty", 0, "value", "CONFIRMED", [], None, None),
    (
        "substring",
        1,
        "ref",
        "CONFIRMED",
        [("UNCONFIRMED", 0, "001"), ("NOT_CONFIRMED", 1, "007")],
        "007",
        None,
    ),
    (
        "suffix-edit",
        1,
        "ref",
        "CONFIRMED",
        [("CONFIRMED", 0, "001"), ("NOT_CONFIRMED", 1, "007")],
        "007",
        "001",
    ),
    ("typed-zero", 2, "value", "POSTED", [("POSTED", 0, "P5"), ("DRAFT", False, "P9")], False, 0),
    ("typed-false", 2, "value", "POSTED", [("POSTED", False, "P5"), ("DRAFT", 0, "P9")], 0, False),
    ("numeric-text", 3, "ref", "LOCKED", [("LOCKED", 3, "009"), ("OPEN", 4, "090")], "090", "009"),
    (
        "clock",
        4,
        "value",
        "OK",
        [("OK", "21:58", "Z5"), ("OK", "03:20", "B1"), ("WAIT", "23:59", "D4")],
        "23:59",
        "03:20",
    ),
    (
        "clock-swap",
        4,
        "value",
        "OK",
        [("OK", "03:20", "B1"), ("OK", "21:58", "Z5"), ("WAIT", "23:59", "D4")],
        "23:59",
        "21:58",
    ),
    ("literal", 5, "value", "OK", [("OK", "WAIT", "001"), ("WAIT", "OK", "OK")], "OK", "WAIT"),
    ("equal-time", 0, "ref", "OK", [("OK", "12:45", "V7"), ("OK", "12:45", "A3")], "A3", "A3"),
    ("one", 3, "value", "POSTED", [("POSTED", "000", "D3")], "000", "000"),
    ("case", 5, "ref", "OK", [("ok", "OK", "L8"), ("PENDING", "OK", "L9")], "L9", None),
]


def selection(encoder):
    rows = screen()
    scores = {}
    for profile in run.PROFILES:
        hits = run.replay("s9", profile, rows, handoff.read(run.path("s9", profile)))
        scores[profile] = {(r["id"], r["mode"], r["arm"]): g for r, _, g in hits}
    out = {}
    for mode in MODES:
        eligible = []
        for arm in ARMS:
            subset = [r for r in rows if (r["mode"], r["arm"]) == (mode, arm)]
            perfect = all(
                scores[p].get((r["id"] + "-" + p, mode, arm)) == "correct"
                for p in run.PROFILES
                for r in subset
            )
            if perfect:
                tokens = sum(len(encoder.encode(r["messages"][0]["content"])) for r in subset)
                eligible.append((tokens, ARMS.index(arm), arm))
        out[mode] = {"arm": min(eligible)[2] if eligible else "named", "passed_screen": bool(eligible)}
    return out


def validation(selected):
    out = []
    for case, col, field, label, rows, expected_last, expected_qualified in RESERVED:
        target = dict(zip(MODES, (expected_last, expected_qualified), strict=True))
        if compact(keys(rows, field, label)) != compact(target):
            raise ValueError(f"Independent keys disagree for {case}")
        for mode in MODES:
            for arm in dict.fromkeys(("named", selected[mode]["arm"])):
                out.append(assignment("s10", case, LAYOUTS[col], field, label, rows, target, mode, arm))
    return out


if __name__ == "__main__":
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("study", choices=("s9", "s10"))
    cli.add_argument("command", choices=("collect", "replay"))
    args = cli.parse_args()
    if args.study == "s9":
        rows = screen()
    else:
        import tiktoken

        rows = validation(selection(tiktoken.get_encoding("o200k_base")))
    if args.command == "collect":
        run.collect(args.study, rows)
    else:
        from collections import Counter

        for profile in run.PROFILES:
            caps = handoff.read(run.path(args.study, profile))
            print(
                profile,
                Counter((r["arm"], r["mode"], g) for r, _, g in run.replay(args.study, profile, rows, caps)),
            )
