"""S24 bounded repair of a typed metaprompt. Repairs cannot change the owner contract."""

import argparse
import json
from dataclasses import dataclass

import gate_chain
from gate_trial import parse_reply
from handoff_design import messages
from permutation_trial import compact

FIELDS = ("source", "status", "field")
OWNER = {"source": "Registry", "status": "sealed", "field": "quantity"}
CASES = {
    "clean": dict(OWNER),
    "one-source": dict(OWNER, source="Plan"),
    "one-status": dict(OWNER, status="open"),
    "two-fields": dict(OWNER, status="open", field="note"),
    "three-fields": {"source": "Plan", "status": "open", "field": "note"},
}
REPAIR = (
    "Return a replacement reader brief as one JSON object with exactly source, status, field. "
    "Compare the proposed brief to the immutable owner contract in that order. "
    "Correct only the first differing field per call and preserve the other two. "
    "When all three match, return the brief unchanged."
)


def fingerprint(draft):
    return json.dumps(draft, sort_keys=True, separators=(",", ":"))


def distance(draft):
    return sum(draft[k] != OWNER[k] for k in FIELDS)


@dataclass(frozen=True)
class State:
    draft: dict
    remaining: int
    seen: frozenset
    outcome: str


def start(draft, budget, *, force=False):
    if type(budget) is not int or budget < 0:
        raise ValueError("budget must be a nonnegative integer")
    if draft == OWNER and not force:
        outcome = "pass"
    else:
        outcome = "revise" if budget else "budget"
    return State(dict(draft), budget, frozenset({fingerprint(draft)}), outcome)


def step(state, cap):
    if state.outcome != "revise":
        raise ValueError("Terminal gate")
    remaining = state.remaining - 1
    if not cap or cap["error"]:
        return State(state.draft, remaining, state.seen, "transport")
    try:
        draft = parse_reply(cap["answer"])
    except (TypeError, ValueError):
        draft = None
    if (
        type(draft) is not dict
        or set(draft) != set(FIELDS)
        or any(type(v) is not str for v in draft.values())
    ):
        return State(state.draft, remaining, state.seen, "invalid")
    marker = fingerprint(draft)
    if draft == OWNER:
        outcome = "pass"
    elif marker == fingerprint(state.draft):
        outcome = "unchanged"
    elif marker in state.seen:
        outcome = "cycle"
    elif distance(draft) >= distance(state.draft):
        outcome = "no_progress"
    else:
        outcome = "revise" if remaining else "budget"
    return State(draft, remaining, state.seen | {marker}, outcome)


def repair_row(case, depth, draft):
    return dict(
        id=f"s24-r{depth}-{case}",
        case=case,
        messages=messages(REPAIR, compact({"owner": OWNER, "proposed": draft})),
    )


def first(_profile):
    return [repair_row(case, 1, draft) for case, draft in CASES.items()]


def second(profile):
    caps = gate_chain.verified("s24-r1", profile, first(profile))
    rows = []
    for name, draft in CASES.items():
        state = step(start(draft, 2, force=True), caps.get(f"s24-r1-{name}"))
        if state.outcome == "revise":
            rows.append(repair_row(name, 2, state.draft))
    return rows


if __name__ == "__main__":
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("round", choices=("r1", "r2"))
    depth = cli.parse_args().round
    gate_chain.collect_stage("s24-" + depth, first if depth == "r1" else second)
