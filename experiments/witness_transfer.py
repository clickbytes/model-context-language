"""S18: cross two packet representations with two frozen metaprompt spellings."""

import argparse
from collections import Counter
import json
from pathlib import Path

import dual_reads as run
import handoff
from handoff_cost import text_size, usage
from handoff_design import messages
import paired_read_programs as pair
from permutation_trial import compact

# Independent source histories in [status, value, ref] order and hand-written paired keys.
CASES = (
    (
        "long-tail",
        "SET",
        (
            ("OPEN", 0, "R1"),
            ("SET", 9, "R2"),
            ("HOLD", 3, "R3"),
            ("HOLD", 5, "R4"),
            ("VOID", 8, "R5"),
            ("OPEN", 2, "R6"),
            ("HOLD", 7, "R7"),
        ),
        ("ref", "value"),
        ["R7", 9],
    ),
    (
        "two-commits",
        "FINAL",
        (
            ("FINAL", "23:55", "Z8"),
            ("MAYBE", "18:50", "R2"),
            ("FINAL", "01:40", "A1"),
            ("MAYBE", "23:59", "Z9"),
        ),
        ("value", "ref"),
        ["23:59", "A1"],
    ),
    (
        "missing",
        "POST",
        (("posted", 3, "K1"), ("POSTED", 6, "K2"), ("PENDING", 7, "K3")),
        ("value", "ref"),
        [7, None],
    ),
    (
        "same-row",
        "YES",
        (("YES", 2, "000"), ("WAIT", 8, "002"), ("YES", False, "007")),
        ("ref", "value"),
        ["007", False],
    ),
    (
        "equal-values",
        "PASS",
        (("PASS", "Q", "1"), ("WAIT", "Q", "2"), ("OPEN", "Q", "3")),
        ("value", "value"),
        ["Q", "Q"],
    ),
    (
        "booleans",
        "OK",
        (("OK", False, "A"), ("HOLD", 1, "B"), ("OKAY", 0, "C")),
        ("value", "value"),
        [0, False],
    ),
    ("empty", "OK", (), ("ref", "value"), [None, None]),
    (
        "quoted",
        'A"B',
        (("A", "B", "X"), ('A"B', "żółty", "Y"), ("NOT", 'A"B', "Z")),
        ("ref", "value"),
        ["Z", "żółty"],
    ),
)


def schedule():
    grid = []
    for i, (case, label, rows, fields, key) in enumerate(CASES):
        layout = pair.LAYOUTS[i % len(pair.LAYOUTS)]
        qualifying = [j for j, r in enumerate(rows) if r[0] == label]
        keep = set(qualifying[-1:])
        if rows:
            keep.add(len(rows) - 1)
        for representation, source in (
            ("full", rows),
            ("witness", [rows[j] for j in sorted(keep)]),
        ):
            payload = compact(
                [[r[pair.COLUMNS.index(col)] for col in layout] for r in source]
            )
            for style in pair.STYLES:
                sys = pair.system(style, "last_first", layout, fields, label)
                grid.append(
                    dict(
                        id=f"s18-{case}-{representation}-{style}",
                        case=case,
                        style=style,
                        representation=representation,
                        key=key,
                        messages=messages(sys, payload),
                    )
                )
    return grid


def report(encoder):
    base = schedule()
    result = {"profiles": {}, "scheduled": len(base) * len(run.PROFILES)}
    for profile in run.PROFILES:
        rows = {r["id"]: r for r in run.profiled("s18", profile, base)}
        caps = handoff.read(run.path("s18", profile))
        if len(caps) != len(rows) or {c["id"] for c in caps} != set(rows):
            raise ValueError(f"{profile}: incomplete or repeated first attempts")
        matrix = {}
        decisions = {}
        for style in pair.STYLES:
            scores = {}
            for rep in ("full", "witness"):
                observations = [
                    c
                    for c in caps
                    if (rows[c["id"]]["style"], rows[c["id"]]["representation"])
                    == (style, rep)
                ]
                grades = Counter()
                for c in observations:
                    row = rows[c["id"]]
                    handoff.verify_call(
                        c, row["id"], row["messages"], model=run.PROFILES[profile]
                    )
                    try:
                        ok = pair.same(json.loads(c["answer"]), row["key"])
                    except (ValueError, TypeError):
                        ok = False
                    grades[
                        "transport" if c["error"] else "correct" if ok else "wrong"
                    ] += 1
                    scores[(row["case"], rep)] = ok and not c["error"]
                matrix[f"{style}/{rep}"] = {
                    "scores": dict(grades),
                    "scheduled": len(observations),
                    "application_input": sum(
                        text_size(encoder, c) for c in observations
                    ),
                    "transport_usage": usage(observations),
                }
            decisions[style] = {
                "full_only_correct": [
                    c[0]
                    for c in CASES
                    if scores[c[0], "full"] and not scores[c[0], "witness"]
                ],
                "witness_only_correct": [
                    c[0]
                    for c in CASES
                    if scores[c[0], "witness"] and not scores[c[0], "full"]
                ],
            }
        result["profiles"][profile] = {
            "matrix": matrix,
            "discordances": decisions,
            "physical": usage(caps),
        }
    result["gate_by_style"] = {
        s: all(
            p["matrix"][s + "/witness"]["scores"].get("correct") == len(CASES)
            and p["matrix"][s + "/witness"]["application_input"]
            < p["matrix"][s + "/full"]["application_input"]
            for p in result["profiles"].values()
        )
        for s in pair.STYLES
    }
    return result


if __name__ == "__main__":
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("command", choices=("collect", "report"))
    cli.add_argument(
        "--output", type=Path, default=handoff.ROOT / "results/dual-read-witness.json"
    )
    args = cli.parse_args()
    if args.command == "collect":
        run.collect("s18", schedule())
    else:
        import tiktoken

        data = report(tiktoken.get_encoding("o200k_base"))
        args.output.write_text(
            json.dumps(data, indent=2) + "\n", encoding="utf-8", newline="\n"
        )
        print(json.dumps(data["gate_by_style"]))
