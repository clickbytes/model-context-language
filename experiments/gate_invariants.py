"""Exhaustive local check of the shared patch budget on four-node forward DAGs."""

from itertools import combinations, product

import gate_tree


NAMES = ("x", "y", "z", "w")
EDGES = tuple(combinations(NAMES, 2))


def visit_order(edges):
    seen = set()
    order = []
    stack = [("x", ())]
    while stack:
        node, ancestors = stack.pop()
        if node in seen:
            continue
        seen.add(node)
        order.append((node, ancestors))
        children = [b for a, b in edges if a == node]
        stack.extend((child, (*ancestors, node)) for child in reversed(children))
    return order


def run(order, mismatches, budget, visits, policy):
    patches = []
    stop = "pass"
    for i, (node, ancestors) in enumerate(order):
        if i >= visits:
            stop = "limit"
            break
        if node in mismatches:
            used = len(patches)
            if policy == "per_branch":
                used = sum(a in mismatches for a in ancestors)
            if used >= budget:
                stop = "budget"
                break
            patches.append([node, "Registry"])
            if policy == "stop_on_last" and len(patches) == budget:
                stop = "budget"
                break
    return {"patches": patches, "stop": stop}


def enumerate_graphs():
    cases = graphs = 0
    alternatives = {
        k: {"different": 0, "over_budget": 0, "false_pass": 0, "false_stop": 0}
        for k in ("per_branch", "stop_on_last")
    }
    for flags in product((False, True), repeat=len(EDGES)):
        edges = [edge for edge, keep in zip(EDGES, flags) if keep]
        order = visit_order(edges)
        if len(order) != len(NAMES):
            continue
        graphs += 1
        for damaged in product((False, True), repeat=len(NAMES)):
            mismatches = {name for name, flag in zip(NAMES, damaged) if flag}
            nodes = {
                a: [
                    "stock",
                    "Plan" if a in mismatches else "Registry",
                    [y for x, y in edges if x == a],
                ]
                for a in NAMES
            }
            for budget, visits in product(range(5), repeat=2):
                cases += 1
                reference = run(order, mismatches, budget, visits, "global")
                actual = gate_tree.evaluate(
                    {
                        "nodes": nodes,
                        "binds": {"stock": "Registry"},
                        "root_budget": budget,
                        "visits": visits,
                    }
                )
                if actual != reference:
                    raise ValueError(
                        f"Recursive and preorder references differ on {nodes}, {budget}, {visits}"
                    )
                for policy, counts in alternatives.items():
                    result = run(order, mismatches, budget, visits, policy)
                    counts["different"] += result != reference
                    counts["over_budget"] += len(result["patches"]) > budget
                    counts["false_pass"] += (
                        result["stop"] == "pass" and reference["stop"] != "pass"
                    )
                    counts["false_stop"] += (
                        result["stop"] != "pass" and reference["stop"] == "pass"
                    )
    return dict(
        graphs=graphs,
        cases=cases,
        independent_agreement=cases,
        alternatives=alternatives,
    )
