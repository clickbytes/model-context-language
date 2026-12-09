"""S13. Directly challenge the 59.875-token S4 candidate on the same two-column inputs."""

import argparse
import json

import dual_reads as run
import dual_permutations as dual
import handoff
from handoff_design import messages
from permutation_trial import compact


def prompt(arm, status_column, label):
    dest = 1 - status_column
    literal = json.dumps(label)
    if arm == "words":
        edge = ("starting", "ending")[status_column]
        return f"Return the {dual.ORDINALS[dest]} field of the last row {edge} with {literal} as a JSON scalar, else null."
    if arm == "notation":
        return (
            f"Zero-based columns. Last row where [{status_column}]={literal} → [{dest}]. JSON scalar or null."
        )
    raise ValueError(f"Unknown two-column spelling {arm}")


# Hand-authored keys; note that the valid scalar can be zero, false or a numeric-looking string.
FRESH = [
    ("inversion", 0, "READY", [("READY", "20:30"), ("READY", "02:45"), ("WAIT", "23:55")], "02:45"),
    ("prefix", 1, "READY", [("READY", "004"), ("ALREADY", "009")], "004"),
    ("zero", 0, "OPEN", [("OPEN", 0), ("PENDING", False)], 0),
    ("false", 1, "OPEN", [("OPEN", False), ("PENDING", 0)], False),
    ("one", 1, "OK", [("OK", "0005")], "0005"),
    ("none", 0, "OK", [("NOT_OK", 12), ("ok", 2)], None),
    ("empty", 1, "OK", [], None),
    ("literal", 0, "CLOSED", [("CLOSED", "WAIT"), ("WAIT", "CLOSED")], "WAIT"),
]


def schedule():
    rows = []
    for r in run.contract_grid():
        if r["rep"] != 0 or r["arm"] != "scalar":
            continue
        for arm in ("words", "notation"):
            rows.append(
                dict(
                    id=f"s13-old-{r['case']}-{r['field']}-{arm}",
                    case=r["case"] + "-" + r["field"],
                    split="historical",
                    arm=arm,
                    key=r["key"],
                    messages=messages(prompt(arm, 0, "CONFIRMED"), r["messages"][1]["content"]),
                )
            )
    for name, status, label, pairs, key in FRESH:
        expected = next((v for s, v in reversed(pairs) if s == label), None)
        if compact(expected) != compact(key):
            raise ValueError("Invalid reserve key")
        layout = ("status", "value") if status == 0 else ("value", "status")
        data = compact([[s, v] if status == 0 else [v, s] for s, v in pairs])
        literal = json.dumps(label)
        control = (
            "Each row is ["
            + ",".join(layout)
            + "]. "
            + f"Return the value of the last row whose status equals {literal} as a JSON scalar, or null if none."
        )
        for arm in ("words", "notation", "named"):
            system = control if arm == "named" else prompt(arm, status, label)
            rows.append(
                dict(
                    id=f"s13-new-{name}-{arm}",
                    case=name,
                    split="fresh",
                    arm=arm,
                    key=key,
                    messages=messages(system, data),
                )
            )
    return rows


if __name__ == "__main__":
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("command", choices=("collect", "replay"))
    args = cli.parse_args()
    if args.command == "collect":
        run.collect("s13", schedule())
    else:
        from collections import Counter

        for p in run.PROFILES:
            print(
                p,
                Counter(
                    (r["split"], r["arm"], g)
                    for r, _, g in run.replay("s13", p, schedule(), handoff.read(run.path("s13", p)))
                ),
            )
