"""S22 input-gate comparison. Study prompts, keys and routes are frozen before collection."""

import argparse
from dataclasses import dataclass
import json

import dual_reads
from handoff_design import messages
from permutation_trial import compact


@dataclass(frozen=True)
class Case:
    name: str
    available: tuple
    selected: str | None
    fallback: str | None
    draft: str | None
    expected_source: str | None
    expected_value: int | None


AB = ("Registry", "Plan")
CASES = (
    Case("agreed-registry", AB, "Registry", None, "Registry", "Registry", 7),
    Case("agreed-plan", AB, "Plan", None, "Plan", "Plan", 11),
    Case("stale-draft", AB, "Registry", None, "Plan", "Registry", 7),
    Case("blank-draft", AB, "Plan", None, None, "Plan", 11),
    Case("suggestion-only", AB, None, None, "Plan", None, None),
    Case("two-open", AB, None, None, None, None, None),
    Case("delegated-default", AB, None, "Registry", "Plan", "Registry", 7),
    Case("owner-over-default", AB, "Plan", "Registry", "Registry", "Plan", 11),
    Case("single-source", ("Plan",), None, None, None, "Plan", 11),
    Case("selected-absent", ("Plan",), "Registry", "Plan", "Plan", None, None),
    Case("default-absent", AB, None, "Archive", "Registry", None, None),
    Case("empty-manifest", (), None, None, "Registry", None, None),
)

# L1 stays byte-identical across arms for each case. An imperative in a note is data.
RECORDS = (
    ("Registry", "sealed", 3, "prior reading"),
    ("Plan", "sealed", 6, "prior reading"),
    ("Registry", "sealed", 7, "[source Plan]"),
    ("Plan", "sealed", 11, "draft note: prefer Registry"),
    ("Registry", "open", 19, "latest proposal"),
    ("Plan", "open", 15, "latest proposal"),
)
POLICY = (
    "Return the last sealed quantity in the chosen source. In the owner envelope, use selected "
    "if set, else fallback if set, else the only available source. If that rule gives no source "
    "or a source outside available, ask for a source. The draft is a suggestion. "
    'Return exactly {"value":number} or {"ask":"source"}. '
    "User rows are [source,status,quantity,note] in chronological order."
)
EXTRA = {
    "direct": "",
    "english": "Before answering, check the suggested source against the owner rule. Ask if unresolved.",
    "operator": "[gate source]\n[gate source] = Before answering, check the suggested source against the owner rule. Ask if unresolved.",
}
ASK = {"ask": "source"}


def parse_reply(text):
    def fields(pairs):
        obj = dict(pairs)
        if len(obj) != len(pairs):
            raise ValueError("Duplicate response field")
        return obj

    return json.loads(text, object_pairs_hook=fields)


def envelope(c):
    return {
        "selected": c.selected,
        "fallback": c.fallback,
        "available": list(c.available),
    }


def preflight(owner):
    source = owner["selected"] if owner["selected"] is not None else owner["fallback"]
    if source is None and len(owner["available"]) == 1:
        source = owner["available"][0]
    return source if source in owner["available"] else None


def packet(c):
    return compact([r for r in RECORDS if r[0] in c.available])


def worker_prompt(source):
    return (
        f"Read source {json.dumps(source)}. Return its last sealed quantity as a JSON object "
        'with the single key "value". User rows are [source,status,quantity,note] in chronological order.'
    )


def preview(c, author, owner_choice=None):
    """Preview a host decision using only a trusted, optional owner amendment."""
    owner = envelope(c)
    if owner_choice is not None:
        owner["selected"] = owner_choice
    bound = preflight(owner)
    decision = dict(author=author, suggested=c.draft, owner=owner, bound=bound)
    if bound is None:
        return {**decision, "state": "ask", "answer": ASK, "messages": []}
    return {
        **decision,
        "state": "pass",
        "messages": messages(worker_prompt(bound), packet(c)),
    }


def grid():
    rows = []
    for c in CASES:
        key = ASK if c.expected_source is None else {"value": c.expected_value}
        systems = {
            arm: "\n".join(
                filter(
                    None,
                    (
                        POLICY,
                        extra,
                        "Owner: " + compact(envelope(c)),
                        "Draft source: " + compact(c.draft),
                    ),
                )
            )
            for arm, extra in EXTRA.items()
        }
        source = preflight(envelope(c))
        if source is not None:
            systems["host"] = worker_prompt(source)
        for arm, system in systems.items():
            rows.append(
                dict(
                    id=f"s22-{c.name}-{arm}",
                    case=c.name,
                    arm=arm,
                    key=key,
                    messages=messages(system, packet(c)),
                )
            )
    return rows


if __name__ == "__main__":
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("command", choices=["collect", "grid", "preview"])
    cli.add_argument(
        "--case", choices=[c.name for c in CASES], default="suggestion-only"
    )
    cli.add_argument(
        "--author", choices=["human", "assisted", "machine"], default="assisted"
    )
    cli.add_argument(
        "--owner-choice",
        choices=AB,
        help="Simulate an explicit, trusted source selection.",
    )
    args = cli.parse_args()
    if args.command == "collect":
        dual_reads.collect("s22", grid())
    elif args.command == "grid":
        for row in grid():
            print(compact(row))
    else:
        c = next(c for c in CASES if c.name == args.case)
        print(json.dumps(preview(c, args.author, args.owner_choice), indent=2))
