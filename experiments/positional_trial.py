"""S4 first answers on new histories, full and query-specific inputs."""
import argparse
from functools import lru_cache
import json
from pathlib import Path
import random

import expanded_matrices as design
import handoff
from handoff_design import messages
import permutation_trial as prior

ARMS = ("full_english", "full_position", "projected_english", "projected_position")
KEYS = {
    "clock-base": ("05:10", "R2"), "clock-twin": ("21:50", "R8"),
    "proposal-base": ("07:35", "I1"), "proposal-twin": ("23:05", "I3"),
    "empty-base": (None, None), "empty-twin": ("19:40", "005"),
    "equal-base": ("12:45", "A6"), "equal-twin": ("12:45", "G3"),
}
SCHEMAS = {"time": ("action", "time"), "id": ("action", "id")}


def sources():
    def row(ref, target, time, status="CONFIRMED"):
        return design.event(ref, target, status, "Rae", time)
    d1, d2 = row("X7", "XA", "23:55"), row("X1", "AZ", "02:08")
    late, early = row("R8", "AX", "21:50"), row("R2", "AX", "05:10")
    proposal = [d1, row("I1", "AX", "07:35"), row("I3", "AX", "23:05", "PROPOSED"), d2]
    empty = [row("005", "AX", "19:40", "PROPOSED"), d2, row("011", "AX", "01:25", "PROPOSED"), d1]
    a, b = row("G3", "AX", "12:45"), row("A6", "AX", "12:45")
    tail = row("P9", "AX", "23:00", "PROPOSED")
    return {
        "clock-base": [late, d1, early, d2], "clock-twin": [early, d1, late, d2],
        "proposal-base": proposal, "proposal-twin": [*proposal[:2], {**proposal[2], "action":"CONFIRMED"}, d2],
        "empty-base": empty, "empty-twin": [{**empty[0], "action":"CONFIRMED"}, *empty[1:]],
        "equal-base": [d2, a, d1, b, tail], "equal-twin": [d2, b, d1, a, tail],
    }


@lru_cache(maxsize=1)
def schedule():
    assignments = []
    for case, rows in sources().items():
        for i, (field, task) in enumerate((("time", "filter_order"), ("id", "source_binding"))):
            key = KEYS[case][i]
            if prior.answer_key(rows, task) != key:
                raise ValueError(f"{case}: hand-written key disagrees with source")
            for arm in ARMS:
                projected = arm.startswith("projected")
                fields = SCHEMAS[field]
                schema = ("All rows have entity AX. Each array is [" + ",".join(fields) + "].") if projected else ""
                if arm.endswith("english"):
                    prog = prior.MATERIAL["programs"]["english"][task]
                    sys_text = prior.l0("english", prog, schema)
                else:
                    prog = (f"Among AX rows with action=CONFIRMED return the {field} of the last "
                            "by array position as JSON. If none, return null.")
                    sys_text = "\n".join(filter(None, (schema, prog)))
                data = design.project([r for r in rows if r["entity"] == "AX"], *fields) if projected else rows
                assignments.append({"id":f"s4-{case}-{field}-{arm}", "case":case, "field":field, "arm":arm,
                                    "key":key, "messages":messages(sys_text, prior.compact(data))})
    random.Random(9019).shuffle(assignments)
    return assignments


def replay(caps):
    assignments = {r["id"]:r for r in schedule()}
    seen = set()
    scored = []
    for c in caps:
        ident = c["id"]
        if ident not in assignments or ident in seen:
            raise ValueError(f"Unknown or repeated capture: {ident}")
        seen.add(ident)
        r = assignments[ident]
        handoff.verify_call(c, ident, r["messages"])
        scored.append((r, c, prior.grade(c, r["key"])))
    return scored


if __name__ == "__main__":
    from collections import Counter
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("command", choices=["collect", "replay"])
    cli.add_argument("archive", type=Path)
    args = cli.parse_args()
    if args.command == "collect":
        prior.collect("s4", args.archive, assignments=schedule(), series="mcl-s4")
    else:
        print(Counter((r["arm"], score) for r, _, score in replay(handoff.read(args.archive))))
