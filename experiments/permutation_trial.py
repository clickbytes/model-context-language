"""S3 frozen assignments, first-attempt collection and offline replay."""
import argparse
from concurrent.futures import FIRST_COMPLETED, ThreadPoolExecutor, wait
from functools import lru_cache
from itertools import permutations
import json
from pathlib import Path
import random

import expanded_matrices as design
import handoff
from handoff_design import messages

ARMS = ("english", "english_steps", "pipeline")
MATERIAL = json.loads((handoff.ROOT / "experiments/expanded-matrices.json").read_bytes())["s2"]
ROW_ORDERS = list(permutations(range(3)))


def compact(value):
    return json.dumps(value, separators=(",", ":"), ensure_ascii=False)


def l0(arm, program, schema=""):
    return "\n".join(filter(None, (design.COMMON, schema, design.LEGENDS[arm], program)))


def answer_key(rows, task):
    order, field, terms = design.TASKS[task]
    matches = [row for row in rows if all(row[k] == v for k, v in terms)]
    if matches:
        return matches[0 if order == "first" else -1][field]
    return None


def assignment(panel, case, arm, system, data, key, **factors):
    return dict(id=f"s3-{panel}-{case}-{arm}", panel=panel, case=case, arm=arm,
                key=key, messages=messages(system, compact(data)), **factors)


def source_order():
    for task, pair in MATERIAL["l1_pairs"].items():
        for variant in ("base", "twin"):
            for idx, order in enumerate(ROW_ORDERS):
                rows = [pair[variant][i] for i in order]
                for arm in ARMS:
                    prog = MATERIAL["programs"][arm][task]
                    yield assignment("a", f"{task}-{variant}-{idx}", arm, l0(arm, prog), rows,
                                     answer_key(rows, task), task=task, variant=variant, order=idx)


def predicate_order():
    task = "exception_scope"
    order, field, terms = design.TASKS[task]
    for variant in ("survivor", "empty"):
        rows = [design.event("L2", "AX", "CONFIRMED", "Paz", "16:45", variant == "empty"),
                design.event("N5", "AX", "CONFIRMED", "Ira", "07:15", True),
                design.event("T8", "XA", "CONFIRMED", "Ren", "22:10"),
                design.event("J1", "AX", "PROPOSED", "Lex", "12:00")]
        for idx, perm in enumerate(permutations(terms)):
            render = design.programs(order, field, perm)
            for arm in ARMS:
                yield assignment("b", f"{variant}-{idx}", arm, l0(arm, render[arm]), rows,
                                 answer_key(rows, task), variant=variant, predicate_order=idx)


def projected_fields():
    task = "filter_order"
    for variant, status in (("proposal", "PROPOSED"), ("confirmed", "CONFIRMED")):
        a = design.event("H2", "AX", "CONFIRMED", "Joy", "14:20")
        b = design.event("D9", "AX", status, "Cam", "06:05")
        for order, rows in (("ab", [a, b]), ("ba", [b, a])):
            for mode, fields in (("anchors_status", ("id", "action")),
                                 ("anchors_time", ("id", "action", "time")), ("full", ())):
                if fields:
                    schema = ("All rows have entity AX. Each row is an array [" + ",".join(fields) +
                              "]. If the selected field is missing, return null.")
                    packet = design.project(rows, *fields)
                else:
                    schema = "Rows are named records. If the selected field is missing, return null."
                    packet = rows
                key = None if mode == "anchors_status" else answer_key(rows, task)
                for arm in ARMS[1:]:
                    prog = MATERIAL["programs"][arm][task]
                    yield assignment("c", f"{variant}-{order}-{mode}", arm, l0(arm, prog, schema),
                                     packet, key, variant=variant, order=order, mode=mode)


@lru_cache(maxsize=3)
def schedule(panel):
    rows = list({"a": source_order, "b": predicate_order, "c": projected_fields}[panel]())
    random.Random({"a": 3941, "b": 3942, "c": 3943}[panel]).shuffle(rows)
    if len({r["id"] for r in rows}) != len(rows):
        raise ValueError("Duplicate S3 assignment")
    return rows


def collect(panel, path, assignments=None, series=None, client_factory=handoff.make_client, workers=4):
    rows = schedule(panel) if assignments is None else assignments
    raw = handoff.ROOT / ".runs" / path.stem
    if raw.exists() or path.exists():
        raise FileExistsError("Choose a fresh archive for a new run")
    raw.mkdir(parents=True)
    invoke = client_factory(raw, series or "mcl-s3-" + panel)
    pending = iter(rows)
    with path.open("x", encoding="utf-8", newline="\n") as out, ThreadPoolExecutor(workers) as pool:
        live = {}
        failures = 0
        stopped = False
        count = 0
        while True:
            while not stopped and len(live) < workers and (row := next(pending, None)) is not None:
                live[pool.submit(invoke, row["id"], row["messages"])] = row
            if not live:
                break
            done, _ = wait(live, return_when=FIRST_COMPLETED)
            for future in sorted(done, key=lambda f: live[f]["id"]):
                row = live.pop(future)
                cap = future.result()
                out.write(json.dumps(cap, ensure_ascii=True) + "\n")
                out.flush()
                count += 1
                failures = failures + 1 if cap["error"] else 0
                if cap["error"]:
                    raw_path = raw / (row["id"] + ".json")
                    raw_text = raw_path.read_text(encoding="utf-8").lower() if raw_path.exists() else ""
                    if failures >= 3 or any(s in raw_text for s in ("usage limit", "quota exceeded")):
                        stopped = True
                if count % 12 == 0 or cap["error"]:
                    print(panel, count, cap["id"], cap["error"] or "returned", flush=True)
        print(panel, count, "of", len(rows), flush=True)


def grade(cap, key):
    if cap["error"]:
        return "transport"
    try:
        value = json.loads(cap["answer"])
    except (ValueError, TypeError):
        return "malformed"
    return "correct" if type(value) is type(key) and value == key else "wrong"


def replay(panel, caps):
    assignments = {r["id"]: r for r in schedule(panel)}
    seen = set()
    scored = []
    for cap in caps:
        ident = cap["id"]
        if ident in seen or ident not in assignments:
            raise ValueError(f"Unknown or repeated capture: {ident}")
        seen.add(ident)
        row = assignments[ident]
        handoff.verify_call(cap, ident, row["messages"])
        scored.append((row, cap, grade(cap, row["key"])))
    return scored


if __name__ == "__main__":
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("command", choices=["collect", "replay"])
    cli.add_argument("panel", choices=["a", "b", "c"])
    cli.add_argument("archive", type=Path)
    args = cli.parse_args()
    if args.command == "collect":
        collect(args.panel, args.archive)
    else:
        from collections import Counter
        print(Counter(score for _, _, score in replay(args.panel, handoff.read(args.archive))))
