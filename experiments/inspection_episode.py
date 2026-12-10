"""Prepare S29 assignments and rehearse a reference trajectory locally."""

import argparse
from itertools import product
import json


# The director owns these worlds. The reader sees only the opening and requested records.
WORLDS = {
    "north": (("T8", "V3", "H6", "Z9", "A7", "Q2", "M9", "P4"), "B1"),
    "south": (("D4", "U8", "C5", "J7", "F2", "X3", "K6", "W9"), "Y5"),
}
DEPTHS = (1, 2, 4, 8)
FAMILIES = {
    "english": "Start with the given ID. Read the signed Registry row. Follow its next ID until "
    "you see a failure count. Zero supports the claim, a positive count contradicts it.",
    "named": "Assess the claim. [verify][evidence 2: Registry]",
    "ascii": "Assess the claim. [?=][^^(Registry)]",
    "mcl": "ROW(id) reads the signed Registry row and keeps the lookup id. FOLLOW repeats ROW at next until failed "
    "is present. VERDICT(0) is supported and VERDICT(positive) is contradicted.\n"
    "r=FOLLOW(ROW(start)); finish(r.id,VERDICT(r.failed))",
}
LEGEND = (
    "[verify] or [?=] gives supported for zero failures and contradicted for a positive count. "
    "[evidence 2: SOURCE] or [^^(SOURCE)] means read the signed row of SOURCE, beginning at "
    "start and following next until the row contains failed."
)
MODES = {
    "direct": "Begin with a read action.",
    "plan_first": "First submit one short public action plan as a JSON array under plan. "
    "Use symbolic references for unread IDs. Then carry out the job.",
}
CONTRACT = (
    'Propose one action per turn. {"read":"ID"} returns rows. '
    '{"finish":{"id":"ID","verdict":"supported|contradicted"}} ends the episode. '
    "Use only IDs disclosed in the opening or in a returned row. "
    "You have at most 8 reads and 10 model turns, including finish."
)


def opening(world, depth, style, mode):
    spine, _ = WORLDS[world]
    rules = [FAMILIES[style]]
    if style in ("named", "ascii"):
        rules.append(LEGEND)
    rules.extend((CONTRACT, MODES[mode]))
    return [
        {"role": "system", "content": "\n".join(rules)},
        {
            "role": "user",
            "content": json.dumps(
                {"start": spine[-depth], "claim": "All sampled units passed."}
            ),
        },
    ]


def lookup(world, record_id, failures):
    spine, decoy = WORLDS[world]
    bulletin = {"source": "Bulletin", "signed": True}
    if record_id == decoy:
        return [{**bulletin, "failed": 7}]
    index = spine.index(record_id)
    value = (
        {"next": spine[index + 1]} if index + 1 < len(spine) else {"failed": failures}
    )
    rows = [
        {"source": "Registry", "signed": True, **value},
        {**bulletin, "next": decoy},
    ]
    return rows if index % 2 else rows[::-1]


def reference(world, depth, failures, style, mode):
    """Illustrative actions of a local reader. These are never sent as instructions."""
    messages = opening(world, depth, style, mode)
    cursor = json.loads(messages[1]["content"])["start"]
    events = []
    if mode == "plan_first":
        events.append(
            {
                "action": {
                    "plan": [
                        "read(start)",
                        "follow signed Registry references",
                        "finish",
                    ]
                },
                "observation": {"accepted": True},
            }
        )
    while True:
        rows = lookup(world, cursor, failures)
        events.append(
            {"action": {"read": cursor}, "observation": {"id": cursor, "rows": rows}}
        )
        record = next(
            row for row in rows if row["source"] == "Registry" and row["signed"]
        )
        if "failed" in record:
            break
        cursor = record["next"]
    verdict = "supported" if record["failed"] == 0 else "contradicted"
    events.append({"action": {"finish": {"id": cursor, "verdict": verdict}}})
    return {"opening": messages, "events": events}


def assignments(stage):
    depths = (1, 4) if stage == "pilot" else DEPTHS
    for world, depth, failures, style, mode in product(
        WORLDS, depths, (0, 1), FAMILIES, MODES
    ):
        yield {
            "id": f"s29/{world}/{depth}/{failures}/{style}/{mode}",
            "world": world,
            "depth": depth,
            "terminal_failures": failures,
            "style": style,
            "mode": mode,
            "opening": opening(world, depth, style, mode),
        }


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    sub = parser.add_subparsers(dest="command", required=True)
    grid = sub.add_parser(
        "matrix",
        help="Emit recorder assignments. Only opening goes to the participant.",
    )
    grid.add_argument("--stage", choices=("pilot", "full"), default="pilot")
    show = sub.add_parser(
        "rehearse", help="Print one local trajectory including the director's actions."
    )
    show.add_argument("--world", choices=WORLDS, default="north")
    show.add_argument("--depth", type=int, choices=DEPTHS, default=4)
    show.add_argument("--failures", type=int, choices=(0, 1), default=1)
    show.add_argument("--style", choices=FAMILIES, default="english")
    show.add_argument("--mode", choices=MODES, default="direct")
    args = parser.parse_args()
    if args.command == "matrix":
        for row in assignments(args.stage):
            print(json.dumps(row))
    else:
        print(
            json.dumps(
                reference(args.world, args.depth, args.failures, args.style, args.mode),
                indent=2,
            )
        )
