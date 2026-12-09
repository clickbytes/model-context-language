"""S12: measure when a semantic predicate can safely be compiled away."""

import argparse
from itertools import permutations, product
import json

import dual_reads as run
import dual_permutations as dual
import handoff
from handoff_design import messages
from permutation_trial import compact

DSL_LEGEND = (
    "Columns are zero-based. LAST outputs the selected column of the last matching row "
    "as a JSON scalar. No match: null."
)
# All keys denote the last approved record in the original source.
CASES = [
    ("late-draft", 0, "value", [("OK", 14, "Q3"), ("DRAFT", 90, "X1")], 14),
    ("clock", 1, "value", [("OK", "21:40", "M3"), ("OK", "01:05", "V2"), ("WAIT", "23:55", "D8")], "01:05"),
    ("none", 2, "ref", [("NOT_OK", 1, "001"), ("WAIT", 2, "002")], None),
    ("tail-ok", 3, "ref", [("DRAFT", 2, "001"), ("OK", 0, "009")], "009"),
    ("empty", 4, "value", [], None),
    ("same-value", 5, "ref", [("OK", 8, "K5"), ("DRAFT", 8, "V4")], "K5"),
]


def theorem():
    worlds = wrong_raw = wrong_filtered = 0
    by_length = {}
    for size in range(5):
        counts = [0, 0, 0]
        for statuses in product((False, True), repeat=size):
            for order in permutations(range(size)):
                expected = next((i for i in reversed(order) if statuses[i]), None)
                filtered = [i for i in order if statuses[i]]
                counts[0] += 1
                counts[1] += (order[-1] if order else None) != expected
                counts[2] += (filtered[-1] if filtered else None) != expected
        by_length[size] = counts
        worlds += counts[0]
        wrong_raw += counts[1]
        wrong_filtered += counts[2]
    return {
        "worlds": worlds,
        "unconditional_on_raw_mismatches": wrong_raw,
        "unconditional_after_stable_filter_mismatches": wrong_filtered,
        "counts_by_length": by_length,
    }


def program(arm, mode, layout, field):
    if arm == "english":
        return dual.instruction("ordinal", mode, layout, field, "OK")
    pos = layout.index(field)
    test = layout.index("status")
    return DSL_LEGEND + "\n" + f"LAST {pos}" + (f' WHERE {test} == "OK"' if mode == "qualified" else "")


def schedule():
    rows = []
    for case, idx, field, source, key in CASES:
        layout = dual.LAYOUTS[idx]
        if compact(dual.keys(source, field, "OK")["qualified"]) != compact(key):
            raise ValueError(f"{case}: inconsistent business key")
        for visibility in ("raw", "prefiltered"):
            packet = source if visibility == "raw" else [r for r in source if r[0] == "OK"]
            command = dual.keys(packet, field, "OK")
            for arm in ("english", "dsl"):
                for mode in dual.MODES:
                    rows.append(
                        dict(
                            id=f"s12-{case}-{visibility}-{arm}-{mode}",
                            case=case,
                            arm=arm,
                            visibility=visibility,
                            mode=mode,
                            key=command[mode],
                            semantic_key=key,
                            messages=messages(program(arm, mode, layout, field), dual.render(packet, layout)),
                        )
                    )
    return rows


if __name__ == "__main__":
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("command", choices=("collect", "replay", "offline"))
    args = cli.parse_args()
    if args.command == "collect":
        run.collect("s12", schedule())
    elif args.command == "offline":
        print(json.dumps(theorem(), indent=2))
    else:
        from collections import Counter

        for p in run.PROFILES:
            print(
                p,
                Counter(
                    (r["arm"], r["mode"], g)
                    for r, _, g in run.replay("s12", p, schedule(), handoff.read(run.path("s12", p)))
                ),
            )
