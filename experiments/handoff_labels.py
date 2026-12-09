"""H2d: generic and semantic JSON labels, with and without a decoding sentence."""
import argparse
import json
import random
from pathlib import Path

import handoff
import handoff_followup as h2

VARIANTS = ("generic_help", "named", "named_help")
LABELS = {"generic_help": "time", "named": "confirmed", "named_help": "confirmed"}
ORIGINAL = {"time": "13:20", "open": ["carrier"]}


def schedule():
    cells = [(case, variant) for case in h2.H1B_TWIN for variant in VARIANTS]
    random.Random(1473).shuffle(cells)
    return cells


def sources(previous):
    parents = {r["case"]: r["calls"][-1] for r in previous if r["arm"] == "json"}
    if set(parents) != set(h2.H1B_TWIN):
        raise ValueError("Missing H2c parent")
    for case, cap in parents.items():
        msgs = cap["messages"]
        if json.loads(msgs[1]["content"]) != ORIGINAL:
            raise ValueError("H2c base and twin must collide on the expected state")
        handoff.verify_call(cap, f"h2c-{case}-json-receive", h2.h1.messages(h2.QUESTION, msgs[1]["content"]))
    return parents


def messages(parent, variant):
    packet = parent["messages"][1]["content"]
    field = LABELS[variant]
    if field != "time":
        # Rename only this key, retaining the exact original serialization elsewhere.
        packet = packet.replace('"time":', '"confirmed":', 1)
    extra = f" The {field} field denotes the confirmed dispatch time." if variant.endswith("help") else ""
    return h2.h1.messages(h2.QUESTION + extra, packet)


def run_cell(case, variant, call, parents):
    parent = parents[case]
    cap = call(f"h2d-{case}-{variant}", messages(parent, variant))
    return {"case": case, "variant": variant, "parent": parent["id"], "calls": [cap]}


def replay(rows, parents):
    if [(r["case"], r["variant"]) for r in rows] != schedule():
        raise ValueError("Incomplete or reordered H2d assignments")
    outcomes = {}
    for case, parent in parents.items():
        outcomes[case + "/generic"] = parent["answer"]
    for row in rows:
        case, variant = row["case"], row["variant"]
        parent = parents[case]
        if row["parent"] != parent["id"] or len(row["calls"]) != 1:
            raise ValueError("Wrong H2d ancestry")
        cap = row["calls"][0]
        handoff.verify_call(cap, f"h2d-{case}-{variant}", messages(parent, variant))
        outcomes[case + "/" + variant] = cap["answer"] if not cap["error"] else None
    return outcomes


if __name__ == "__main__":
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("command", choices=["collect", "replay"])
    cli.add_argument("parent", type=Path)
    cli.add_argument("archive", type=Path)
    args = cli.parse_args()
    parents = sources(handoff.read(args.parent))
    if args.command == "collect":
        handoff.collect(args.archive, schedule(), lambda case, var, call: run_cell(case, var, call, parents), "mcl-h2d")
    else:
        print(json.dumps(replay(handoff.read(args.archive), parents), indent=2))
