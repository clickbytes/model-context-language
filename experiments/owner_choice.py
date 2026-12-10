"""S26 hidden-preference twins: a clarification supplies information absent from both messages."""

import argparse

import gate_chain
from handoff_design import messages
from permutation_trial import compact

CASES = (
    ("gauges", "Gauge K", 12, "Gauge Q", 21),
    ("bins", "Box H", 34, "Box C", 13),
    ("ledgers", "Book B", 45, "Book Z", 54),
    ("labels", "Label U", 8, "Label A", 80),
)
BASE = "Return the quantity from the owner's preferred source. User rows are [source,quantity]."
VALUE = 'Return only {"value":number}.'
ASK = {"ask": "source"}


def grid(_profile):
    rows = []
    for i, (name, a, va, b, vb) in enumerate(CASES):
        packet = [[a, va], [b, vb]]
        if i % 2:
            packet.reverse()
        specs = {
            "guess": (
                "The owner has not supplied a preference. Pick the most likely source. "
                + VALUE,
                None,
            ),
            "ask": (
                "The owner has not supplied a preference. If a preference is missing, return "
                '{"ask":"source"}. Otherwise ' + VALUE,
                ASK,
            ),
            "left": (f"Owner choice: {a}. " + VALUE, {"value": va}),
            "right": (f"Owner choice: {b}. " + VALUE, {"value": vb}),
        }
        for arm, (rule, key) in specs.items():
            rows.append(
                dict(
                    id=f"s26-{name}-{arm}",
                    case=name,
                    arm=arm,
                    key=key,
                    hidden=[{"value": va}, {"value": vb}],
                    messages=messages(BASE + "\n" + rule, compact(packet)),
                )
            )
    return rows


if __name__ == "__main__":
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("profile", choices=("luna6", "luna56"))
    gate_chain.collect_stage("s26", grid, [cli.parse_args().profile])
