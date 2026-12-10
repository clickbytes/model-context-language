"""S27 post-S25 wording revision on one repeated and six new task graphs."""

import argparse

import gate_chain
import gate_tree as tree
from handoff_design import messages
from permutation_trial import compact

CLARIFY = "Spending the last unit is allowed. Check a limit only when the next operation needs another unit."
SHORT = (
    "[gate tree]\nDFS x, left-to-right. Node=[target,proposed source,children]. Active ancestor: cycle. "
    "Completed node: skip. New node: spend 1 visit or stop limit. Unbound target: ask. "
    "Mismatch: spend 1 patch or stop budget; append [node,owner source] and update the node. "
    "Visit children, then mark completed. End: pass. Counters shared; ignore child requests. "
    'Spending the last unit is allowed. Return only {"patches":[...],"stop":"reason"}.'
)
DIAMOND = next(c for c in tree.CASES if c["name"] == "diamond")
# These six packets were never dispatched in S25. The first pair changes only the visit allowance.
DAG = {
    "x": ["stock", "Registry", ["a", "b"]],
    "a": ["returns", "Plan", ["c"]],
    "b": ["sales", "Registry", ["c"]],
    "c": ["returns", "Registry", []],
}
PAIRS = [["c", "Plan"]]
CASES = (
    DIAMOND,
    tree.case("dag-four-visits", 1, DAG, {"patches": PAIRS, "stop": "pass"}, visits=4),
    tree.case(
        "dag-three-visits", 1, DAG, {"patches": PAIRS, "stop": "limit"}, visits=3
    ),
    tree.case(
        "cycle-on-empty",
        1,
        {"x": ["returns", "Registry", ["a"]], "a": ["stock", "Registry", ["x"]]},
        {"patches": [["x", "Plan"]], "stop": "cycle"},
        visits=2,
    ),
    tree.case(
        "ask-on-empty",
        1,
        {"x": ["returns", "Registry", ["b"]], "b": ["sales", "Plan", []]},
        {"patches": [["x", "Plan"]], "stop": "ask"},
        note="Plan is approved for returns. I have not decided about sales.",
        binds={"returns": "Plan"},
    ),
    tree.case(
        "needs-next-patch",
        1,
        {"x": ["returns", "Registry", ["a"]], "a": ["stock", "Plan", []]},
        {"patches": [["x", "Plan"]], "stop": "budget"},
    ),
    tree.case(
        "last-visit-clean",
        0,
        {"x": ["sales", "Registry", ["a"]], "a": ["returns", "Plan", []]},
        {"patches": [], "stop": "pass"},
        visits=2,
    ),
)
LONG = (
    tree.RULE + "\nPatches update the shared node immediately. Node entries are "
    "[target,proposed source,children]. Root = x."
)
ARMS = {"english": LONG, "clarified": LONG + " " + CLARIFY, "compact": SHORT}


def grid(_profile):
    rows = []
    for c in CASES:
        if tree.evaluate(c) != c["expected"]:
            raise ValueError(f"{c['name']}: mismatch with frozen key")
        for arm, directive in ARMS.items():
            system = (
                directive
                + " Owner note: "
                + c["note"]
                + f"\nOwner root budget = {c['root_budget']} patches and {c['visits']} visits."
            )
            payload = compact({"nodes": c["nodes"], "requested_budgets": c["claims"]})
            rows.append(
                dict(
                    id=f"s27-{c['name']}-{arm}",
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
    gate_chain.collect_stage("s27", grid, [cli.parse_args().profile])
