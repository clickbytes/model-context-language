"""S19 frozen metaprompt arms on the same ledger as query complexity increases."""

import argparse
import json
from pathlib import Path

import dual_reads
from handoff_design import messages
from permutation_trial import compact


CASES = Path(__file__).with_name("complexity-cases.json")
LEVELS = ("offer", "released", "active")
STYLES = ("standard", "steps", "notation")

SCHEMA = (
    "Events are chronological rows [order,kind,quote,detail]. An offer's detail is its integer quantity. "
    "A release or withdraw row's detail is the reviewer. Quote IDs are unique per order among offers. "
    "rights lists [order,reviewer] pairs. target is the requested order. through is the number of events "
    "to consider from the start. Match strings exactly."
)
OUTPUT = "Return only the JSON array [quote,quantity] for the chosen offer, or [null,null] if none qualifies."

STANDARD = {
    "offer": "Within the specified prefix, give the latest offer for the target order.",
    "released": (
        "Within the specified prefix, give the latest offer for the target order that was subsequently "
        "released for the same order and quote within that period. Any reviewer counts and withdrawals "
        "have no effect. Rank offers by when they were offered."
    ),
    "active": (
        "Within the specified prefix, give the latest offer for the target order whose most recent "
        "subsequent decision for the same order and quote within that period is a release by a reviewer "
        "listed for that order. Consider only release and withdraw decisions by listed reviewers. "
        "A later authorized release can restore a withdrawn offer. Rank by when the offers were made."
    ),
}

STEPS = {
    "offer": "1. Take the specified prefix.\n2. Keep offers for target.\n3. Choose the last of those offers.",
    "released": (
        "1. Take the specified prefix.\n2. Find offers for target.\n"
        "3. For each, look at later events for its order and quote. Keep the offer if any is a release, "
        "regardless of reviewer or withdrawals.\n4. Choose the last retained offer in original offer order."
    ),
    "active": (
        "1. Take the specified prefix.\n2. Find offers for target.\n"
        "3. For each, list later releases and withdrawals for its order and quote. Keep decisions "
        "whose [order,reviewer] is in rights.\n4. Keep the offer if that list ends in release.\n"
        "5. Choose the last retained offer in original offer order."
    ),
}

BASE = "PREFIX(n) takes the first n events. LAST takes the last remaining row in source order. | applies each step."
AFTER = " AFTER(q) lists later rows of the prefix with q's order and quote."
PROGRAMS = {
    "offer": "PREFIX(through) | WHERE order=target AND kind=offer | LAST",
    "released": (
        "PREFIX(through) | WHERE order=target AND kind=offer AS q\n"
        "| KEEP q IF ANY(AFTER(q), kind=release) | LAST"
    ),
    "active": (
        "PREFIX(through) | WHERE order=target AND kind=offer AS q\n"
        "| KEEP q IF LAST(AFTER(q) | WHERE kind IN {release,withdraw} AND [order,detail] IN rights).kind=release | LAST"
    ),
}


def prompt(style, level):
    if style == "standard":
        instructions = STANDARD[level]
    elif style == "steps":
        instructions = STEPS[level]
    else:
        legend = BASE + (AFTER if level != "offer" else "")
        if level == "active":
            legend += " An empty LAST never matches a kind."
        instructions = legend + "\n" + PROGRAMS[level]
    return "\n".join((SCHEMA, instructions, OUTPUT))


def oracle(packet):
    """Track release history and current authorized state independently for each offer."""
    offered = {}
    released = set()
    active = set()
    allowed = {who for order, who in packet["rights"] if order == packet["target"]}
    for order, kind, quote, detail in packet["events"][: packet["through"]]:
        if order != packet["target"]:
            continue
        if kind == "offer":
            if quote in offered:
                raise ValueError(f"Repeated offer {quote} in order {order}")
            offered[quote] = detail
        elif quote in offered:
            if kind == "release":
                released.add(quote)
            if detail in allowed:
                if kind == "release":
                    active.add(quote)
                elif kind == "withdraw":
                    active.discard(quote)
    answers = []
    for eligible in (offered, released, active):
        chosen = next((q for q in reversed(offered) if q in eligible), None)
        answers.append(
            [chosen, offered[chosen]] if chosen is not None else [None, None]
        )
    return answers


def schedule():
    grid = []
    for case in json.loads(CASES.read_bytes()):
        packet = {key: case[key] for key in ("target", "through", "rights", "events")}
        if compact(oracle(packet)) != compact(case["keys"]):
            raise ValueError(f"Handwritten keys disagree with replay for {case['id']}")
        payload = compact(packet)
        for level, key in zip(LEVELS, case["keys"], strict=True):
            for style in STYLES:
                grid.append(
                    dict(
                        id=f"s19-{case['id']}-{level}-{style}",
                        case=case["id"],
                        level=level,
                        style=style,
                        key=key,
                        messages=messages(prompt(style, level), payload),
                    )
                )
    return grid


if __name__ == "__main__":
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("command", choices=("prepare", "collect"))
    args = cli.parse_args()
    rows = schedule()
    if args.command == "collect":
        dual_reads.collect("s19", rows)
    else:
        print(json.dumps(rows, indent=2))
