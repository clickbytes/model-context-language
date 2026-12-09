"""S11: distinguish a newly committed event, a matching string, and the final row."""

import argparse
from itertools import permutations

import dual_reads as run
import dual_permutations as dual
import handoff
from handoff_design import messages
from permutation_trial import compact

COLUMNS = ("note", "value", "ref")
LAYOUTS = tuple(permutations(COLUMNS))
NOTES = {
    "booking": [
        ("I confirm this slot. It is final.", "14:20", "Y7", True),
        ("Please confirm whether this slot works.", "19:10", "N8", False),
        ("This slot is booked. Use it for the run.", "06:35", "A2", True),
    ],
    "none": [
        ("The earlier slot was confirmed. This one is only a suggestion.", "07:10", "K1", False),
        ("This slot is tentative. Await approval.", "20:10", "P6", False),
        ("The confirmation was for a different slot. No decision on this one.", "17:30", "T9", False),
    ],
    "release": [
        ("Approved for production. Use the quantity on this row.", 0, "C8", True),
        ("The form displays the word 'confirmed'. This quantity is still under review.", 23, "A5", False),
        ("I cannot confirm this quantity. Keep the existing approval.", 76, "G4", False),
    ],
}
ARMS = ("last", "literal", "short", "defined")


def schedule():
    out = []
    for domain_idx, (family, source) in enumerate(NOTES.items()):
        for idx, rows in enumerate(permutations(source)):
            layout = LAYOUTS[(idx + domain_idx) % 6]
            schema = "Ordered rows [" + ",".join(layout) + "]. "
            prompts = {
                "last": f"Return the last row's {dual.ORDINALS[layout.index('value')]} value as a JSON scalar, or null for [].",
                "literal": schema
                + "Return the value of the last row whose note contains the substring confirm (case-insensitive) as a JSON scalar, or null if none.",
                "short": schema
                + "Return the value of the last confirmation as a JSON scalar, or null if none.",
                "defined": schema
                + "A confirmation commits to the value on its own row. A request, denial, quotation or mention of an earlier confirmation alone makes no new commitment. Return the value of the last confirmation as a JSON scalar, or null if none.",
            }
            task_key = next((r[1] for r in reversed(rows) if r[3]), None)
            literal_key = next((r[1] for r in reversed(rows) if "confirm" in r[0].lower()), None)
            keys = {"last": rows[-1][1], "literal": literal_key, "short": task_key, "defined": task_key}
            data = compact([[r[COLUMNS.index(col)] for col in layout] for r in rows])
            for arm, prompt in prompts.items():
                out.append(
                    dict(
                        id=f"s11-{family}-{idx}-{arm}",
                        case=f"{family}-{idx}",
                        family=family,
                        arm=arm,
                        key=keys[arm],
                        semantic_key=task_key,
                        layout=layout,
                        messages=messages(prompt, data),
                    )
                )
    return out


if __name__ == "__main__":
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("command", choices=("collect", "replay"))
    args = cli.parse_args()
    if args.command == "collect":
        run.collect("s11", schedule())
    else:
        from collections import Counter

        for p in run.PROFILES:
            print(
                p,
                Counter(
                    (r["arm"], g)
                    for r, _, g in run.replay("s11", p, schedule(), handoff.read(run.path("s11", p)))
                ),
            )
