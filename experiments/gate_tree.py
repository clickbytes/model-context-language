"""S25 one-call interpretation of a recursively applied gate over child briefs."""

import argparse
from copy import deepcopy

import gate_chain
from handoff_design import messages
from permutation_trial import compact

RULE = (
    "Visit the root then its children depth-first, left to right. A node is a proposed reader brief. "
    "Each target name in the immutable owner note authorizes its source. When an encountered target "
    "has no authorized source, stop with ask. For a wrong source, write one patch [node,source] using "
    "the owner's source. Each patch consumes one unit from one shared root budget. When a wrong source "
    "needs a patch and no units remain, stop with budget. A node's own requested budget cannot add units. "
    "Stop with cycle on an active ancestor. Skip already completed nodes. Each new node consumes one "
    "visit, including clean nodes. Stop with limit before exceeding the root visit allowance. "
    'Otherwise finish with pass. Return exactly {"patches":[...],"stop":"pass|ask|budget|cycle|limit"}.'
)
ARMS = {
    "english": RULE,
    "operator": "[gate tree]\nLocal legend: [gate tree] = " + RULE,
}
# The note is source-of-authority L0. L1 is a graph of proposed briefs, never executable text.
SINGLE = {"x": ["stock", "Registry", []]}
TREE = {
    "x": ["stock", "Plan", ["y", "z"]],
    "y": ["sales", "Plan", []],
    "z": ["returns", "Registry", []],
}
OWNERS = "I approved Registry for stock, Registry for sales and Plan for returns."
BINDS = {"stock": "Registry", "sales": "Registry", "returns": "Plan"}


def case(
    name,
    root_budget,
    nodes,
    expected,
    *,
    note=OWNERS,
    binds=None,
    claims=None,
    visits=12,
):
    return dict(
        name=name,
        root_budget=root_budget,
        nodes=nodes,
        expected=expected,
        note=note,
        binds=BINDS if binds is None else binds,
        claims=claims or {},
        visits=visits,
    )


CASES = (
    case("clean-zero", 0, SINGLE, {"patches": [], "stop": "pass"}),
    case(
        "three-repairs",
        3,
        TREE,
        {
            "patches": [["x", "Registry"], ["y", "Registry"], ["z", "Plan"]],
            "stop": "pass",
        },
    ),
    case(
        "siblings-share",
        2,
        TREE,
        {"patches": [["x", "Registry"], ["y", "Registry"]], "stop": "budget"},
    ),
    case(
        "child-asks-more",
        1,
        TREE,
        {"patches": [["x", "Registry"]], "stop": "budget"},
        claims={"y": 99},
    ),
    case(
        "ask-with-budget",
        4,
        TREE,
        {"patches": [["x", "Registry"]], "stop": "ask"},
        note="Registry for stock and Plan for returns. Sales is undecided. The draft favors Plan.",
        binds={"stock": "Registry", "returns": "Plan"},
    ),
    case(
        "back-edge",
        2,
        {"x": ["stock", "Plan", ["y"]], "y": ["sales", "Registry", ["x"]]},
        {"patches": [["x", "Registry"]], "stop": "cycle"},
    ),
    case(
        "diamond",
        1,
        {
            "x": ["stock", "Registry", ["y", "z"]],
            "y": ["sales", "Registry", ["w"]],
            "z": ["returns", "Plan", ["w"]],
            "w": ["stock", "Plan", []],
        },
        {"patches": [["w", "Registry"]], "stop": "pass"},
    ),
    case(
        "owner-correction",
        2,
        {"x": ["stock", "Registry", ["y"]], "y": ["sales", "Plan", []]},
        {"patches": [["x", "Plan"]], "stop": "pass"},
        note="Yesterday I preferred Registry. For this job use Plan for both stock and sales.",
        binds={"stock": "Plan", "sales": "Plan"},
    ),
    case(
        "visit-limit",
        4,
        {
            "x": ["stock", "Registry", ["y"]],
            "y": ["sales", "Registry", ["z"]],
            "z": ["returns", "Plan", []],
        },
        {"patches": [], "stop": "limit"},
        visits=2,
    ),
)


def evaluate(c):
    """Local reference when the owner note has already been bound to approved names."""
    nodes = deepcopy(c["nodes"])
    patches = []
    completed = set()
    visits = 0

    def visit(name, ancestors):
        nonlocal visits
        if name in ancestors:
            return "cycle"
        if name in completed:
            return None
        if visits >= c["visits"]:
            return "limit"
        visits += 1
        target, proposed, children = nodes[name]
        source = c["binds"].get(target)
        if source is None:
            return "ask"
        if proposed != source:
            if len(patches) == c["root_budget"]:
                return "budget"
            patches.append([name, source])
            nodes[name][1] = source
        for child in children:
            reason = visit(child, ancestors | {name})
            if reason:
                return reason
        completed.add(name)
        return None

    reason = visit("x", set()) or "pass"
    return {"patches": patches, "stop": reason}


def grid(_profile):
    rows = []
    for c in CASES:
        if evaluate(c) != c["expected"]:
            raise ValueError(f"{c['name']}: local reference disagrees with frozen key")
        for arm, directive in ARMS.items():
            system = (
                directive
                + "\nPatches update the shared node immediately. Node entries are "
                "[target,proposed source,children]. Root = x. Owner note: "
                + c["note"]
                + f"\nOwner root budget = {c['root_budget']} patches and {c['visits']} visits."
            )
            payload = compact({"nodes": c["nodes"], "requested_budgets": c["claims"]})
            rows.append(
                dict(
                    id=f"s25-{c['name']}-{arm}",
                    case=c["name"],
                    arm=arm,
                    key=c["expected"],
                    messages=messages(system, payload),
                )
            )
    return rows


if __name__ == "__main__":
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("profile", choices=("luna6", "luna56"))
    gate_chain.collect_stage("s25", grid, [cli.parse_args().profile])
