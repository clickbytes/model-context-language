"""S21 post-hoc check of one extra English sentence on the unqualified read."""

import argparse
import json

import complexity_ladder as ladder
import dual_reads
from handoff_design import messages
from permutation_trial import compact
import portfolio_trial


LEVELS = ("repeat", "transfer")
STYLES = ("standard", "explicit", "notation")
FAILED_CASES = {"boundary-in", "boundary-out", "interleaved", "restore"}
SENTENCE = "Later releases and withdrawals do not change which offer was entered last."


def prompt(style, level):
    if style == "explicit":
        return "\n".join(
            (ladder.SCHEMA, ladder.STANDARD["offer"] + " " + SENTENCE, ladder.OUTPUT)
        )
    return ladder.prompt(style, "offer")


def schedule():
    rows = []
    for level, path in (("repeat", ladder.CASES), ("transfer", portfolio_trial.CASES)):
        for case in json.loads(path.read_bytes()):
            if level == "repeat" and case["id"] not in FAILED_CASES:
                continue
            packet = {
                k: v
                for k, v in case.items()
                if k in {"target", "through", "budget", "rights", "events"}
            }
            target_offers = [
                r
                for r in packet["events"][: packet["through"]]
                if r[:2] == [packet["target"], "offer"]
            ]
            key = target_offers[-1][2:] if target_offers else [None, None]
            if compact(key) != compact(ladder.oracle(packet)[0]):
                raise ValueError(f"Different positional keys for {case['id']}")
            for style in STYLES:
                rows.append(
                    dict(
                        id=f"s21-{case['id']}-{level}-{style}",
                        case=case["id"],
                        level=level,
                        style=style,
                        key=key,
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
        dual_reads.collect("s21", rows)
    else:
        print(json.dumps(rows, indent=2))
