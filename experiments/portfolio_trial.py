"""S20 matched active-offer control and constrained portfolio challenge."""

import argparse
from itertools import combinations
import json
from pathlib import Path

import complexity_ladder as ladder
import dual_reads
from handoff_design import messages
from permutation_trial import compact


CASES = Path(__file__).with_name("portfolio-cases.json")
LEVELS = ("active", "portfolio")
STYLES = ("standard", "notation")
CONTRACT = (
    "Return only the JSON array [list of chosen quote IDs in offer order,total quantity]. "
    "The empty selection is [[],0]."
)
ENGLISH = (
    "Within the specified prefix, consider offers for the target order. For each, find its latest "
    "subsequent release or withdrawal for the same order and quote by a reviewer listed for that "
    "order. Only offers whose latest such decision is a release are eligible. "
    "Choose a subset of eligible offers whose total quantity is as large as possible without exceeding budget. "
    "Use each offer at most once. Break ties by choosing fewer offers, then the lexicographically earliest "
    "sequence of original offer positions in increasing order."
)
PIPELINE = (
    "PREFIX(n) takes the first n events. AFTER(q) lists later rows of that prefix with q's order and quote. "
    "LAST is in source order. An empty LAST never matches. | applies each step. "
    "SUBSETS enumerates selections without replacement, including empty. Rank keys apply left to right.\n"
    "PREFIX(through) | WHERE order=target AND kind=offer AS q\n"
    "| KEEP q IF LAST(AFTER(q) | WHERE kind IN {release,withdraw} AND [order,detail] IN rights).kind=release\n"
    "| SUBSETS | WHERE sum(quantity)<=budget\n"
    "| BEST(max sum(quantity), min count, lexicographic min sorted original offer positions)"
)


def prompt(style, level):
    if level == "active":
        return ladder.prompt(style, "active")
    return "\n".join(
        (ladder.SCHEMA, ENGLISH if style == "standard" else PIPELINE, CONTRACT)
    )


def eligible_offers(packet):
    events = packet["events"][: packet["through"]]
    offers = []
    for pos, (order, kind, quote, units) in enumerate(events):
        if order != packet["target"] or kind != "offer":
            continue
        last = next(
            (
                decision
                for lot, decision, ref, actor in reversed(events[pos + 1 :])
                if lot == order
                and ref == quote
                and decision in ("release", "withdraw")
                and [lot, actor] in packet["rights"]
            ),
            None,
        )
        if last == "release":
            offers.append((pos, quote, units))
    return offers


def solve(offers, budget):
    best_rank = (0, 0, ())
    best = [[], 0]
    for size in range(1, len(offers) + 1):
        for selected in combinations(offers, size):
            units = sum(r[2] for r in selected)
            rank = (-units, size, tuple(r[0] for r in selected))
            if units <= budget and rank < best_rank:
                best_rank = rank
                best = [[r[1] for r in selected], units]
    return best


def schedule():
    rows = []
    for case in json.loads(CASES.read_bytes()):
        packet = {
            key: case[key]
            for key in ("target", "through", "budget", "rights", "events")
        }
        offers = eligible_offers(packet)
        active = list(offers[-1][1:]) if offers else [None, None]
        if compact([active, solve(offers, packet["budget"])]) != compact(
            [case[level] for level in LEVELS]
        ):
            raise ValueError(f"Unmatched handwritten keys for {case['id']}")
        for level in LEVELS:
            for style in STYLES:
                rows.append(
                    dict(
                        id=f"s20-{case['id']}-{level}-{style}",
                        case=case["id"],
                        level=level,
                        style=style,
                        key=case[level],
                        messages=messages(prompt(style, level), compact(packet)),
                    )
                )
    return rows


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("command", choices=("prepare", "collect"))
    args = parser.parse_args()
    rows = schedule()
    if args.command == "collect":
        dual_reads.collect("s20", rows)
    else:
        print(json.dumps(rows, indent=2))
