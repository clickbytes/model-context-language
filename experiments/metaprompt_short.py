"""M1s: compare complete shorter metaprompts on unchanged and counterfactual data."""
import argparse
import copy
import json
import random
from pathlib import Path

import handoff
import m0

ARMS = {
    "original": m0.instructions("english"),
    **{arm: (m0.ROOT / "candidates/m1s" / (arm + ".txt")).read_text(encoding="utf-8").strip()
       for arm in ("terse", "compact")},
}
KEY = dict(m0.KEY, zero=("READY", 0), other=("SHORT", -1), permuted=("READY", 5), cancel=("AUDIT", None))


def packets():
    cases = copy.deepcopy(m0.CASES)
    for name in ("zero", "other", "permuted", "cancel"):
        packet = copy.deepcopy(cases["base"])
        if name == "other":
            packet["lot"] = "L8"
            for source, units in (("harbor", 3), ("quay", 4)):
                rows = packet[source]["rows"]
                rows[:] = [row for row in rows if row["lot"] != "L8"]
                rows.insert(0, {"lot": "L8", "units": units, "revision": "r3"})
        elif name == "permuted":
            for source in ("harbor", "quay"):
                packet[source]["rows"] = packet[source]["rows"][1:] + packet[source]["rows"][:1]
        else:
            row = next(r for r in packet["quay"]["rows"] if r["lot"] == packet["lot"])
            row["units"] = 14
            if name == "cancel":
                row["revision"] = "r5"
        cases[name] = packet
    return cases


def schedule():
    cells = [(case, arm) for case in KEY for arm in ARMS]
    random.Random(1110).shuffle(cells)
    return cells


def messages(case, arm):
    user = json.dumps(packets()[case], sort_keys=True, separators=(",", ":"))
    return [{"role": "system", "content": ARMS[arm]}, {"role": "user", "content": user}]


def run(case, arm, call):
    return {"case": case, "arm": arm, "calls": [call(f"m1s-{case}-{arm}", messages(case, arm))]}


def replay(rows):
    if [(r["case"], r["arm"]) for r in rows] != schedule():
        raise ValueError("Incomplete or reordered M1s assignments")
    passed = {arm: [] for arm in ARMS}
    for row in rows:
        case, arm = row["case"], row["arm"]
        cap, = row["calls"]
        handoff.verify_call(cap, f"m1s-{case}-{arm}", messages(case, arm))
        if not cap["error"] and m0.correct(cap["answer"], KEY[case]):
            passed[arm].append(case)
    return passed


if __name__ == "__main__":
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("command", choices=["collect", "replay"])
    cli.add_argument("archive", type=Path)
    args = cli.parse_args()
    if args.command == "collect":
        handoff.collect(args.archive, schedule(), run, "m1s")
    else:
        print(json.dumps(replay(handoff.read(args.archive)), indent=2))
