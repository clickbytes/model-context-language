"""S7. Read the last ID across every three-field layout with planned repeats."""

import argparse
from collections import Counter
import json
import random

import deferred_permutations as handoff_design
import handoff
from handoff_cost import usage, text_size
import permutation_trial as prior
from handoff_design import messages

ARCHIVE = handoff.ROOT / "results/s7-first-attempts.jsonl"
KEYS = {"pending": "007", "approved": "Z2", "empty": None}


def schedule():
    a = {"id": "R1", "status": "APPROVED", "copies": 90}
    b = {"id": "Z2", "status": "APPROVED", "copies": 17}
    c = {"id": "007", "status": "PENDING", "copies": 0}
    cases = {"pending": [a, b, c], "approved": [a, c, b], "empty": []}
    result = []
    for idx, layout in enumerate(handoff_design.LAYOUTS):
        rank = layout.index("id")
        ordinal = ("first", "second", "third")[rank]
        schema = "All rows are P17. Each array is [" + ",".join(layout) + "]."
        arms = {
            "named": schema
            + "\nAmong P17 rows return the id of the last row by array position as a JSON scalar. If none, return null.",
            "ordinal": f"Return the last row's {ordinal} value as a JSON scalar, or null for [].",
            "index": f"Return JSON scalar rows[-1][{rank}] (Python indexing), or null for [].",
        }
        for case, rows in cases.items():
            data = prior.compact([[r[k] for k in layout] for r in rows])
            for arm, system in arms.items():
                for rep in range(1 if case == "empty" else 2):
                    result.append(
                        dict(
                            id=f"s7-{case}-{idx}-{arm}-{rep}",
                            case=case,
                            layout=idx,
                            arm=arm,
                            rep=rep,
                            key=KEYS[case],
                            messages=messages(system, data),
                        )
                    )
    random.Random(9711).shuffle(result)
    return result


def report(caps, encoder):
    rows = schedule()
    expected = {r["id"]: r for r in rows}
    seen = {}
    for c in caps:
        if c["id"] in seen or c["id"] not in expected:
            raise ValueError(f"Unknown or duplicate assignment {c['id']}")
        r = expected[c["id"]]
        handoff.verify_call(c, r["id"], r["messages"])
        seen[c["id"]] = (c, prior.grade(c, r["key"]))
    data = {}
    for arm in ("named", "ordinal", "index"):
        cells = [r for r in rows if r["arm"] == arm]
        calls = [seen[r["id"]][0] for r in cells if r["id"] in seen]
        scores = {r["id"]: seen[r["id"]][1] if r["id"] in seen else "unsent" for r in cells}
        pairs = {}
        for r in cells:
            if r["case"] != "empty":
                pairs.setdefault((r["case"], r["layout"]), []).append(scores[r["id"]])
        data[arm] = dict(
            scores=dict(Counter(scores.values())),
            scheduled=len(cells),
            correct_empty=sum(scores[r["id"]] == "correct" for r in cells if r["case"] == "empty"),
            both_repeats_correct=sum(s == ["correct", "correct"] for s in pairs.values()),
            repeat_disagreements=sum(len(set(s)) > 1 and "unsent" not in s for s in pairs.values()),
            nonempty_pairs=len(pairs),
            l0=sum(len(encoder.encode(c["messages"][0]["content"])) for c in calls),
            app_input=sum(text_size(encoder, c) for c in calls),
            usage=usage(calls),
        )
    return {"physical": usage(caps), "matrix": data}


if __name__ == "__main__":
    from pathlib import Path

    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("command", choices=["collect", "replay"])
    cli.add_argument("--output", type=Path)
    args = cli.parse_args()
    if args.command == "collect":
        prior.collect("s7", ARCHIVE, assignments=schedule(), series="mcl-s7")
    else:
        import tiktoken

        data = report(handoff.read(ARCHIVE), tiktoken.get_encoding("o200k_base"))
        if args.output:
            args.output.write_text(json.dumps(data, indent=2) + "\n", encoding="utf-8", newline="\n")
        else:
            print(json.dumps(data, indent=2))
