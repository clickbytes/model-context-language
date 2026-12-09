"""Reproduce the R2 information matrix and the S2 metaprompt matrix offline."""
import argparse
from collections import defaultdict
from itertools import product
import json
from pathlib import Path


def event(ref, entity, action, actor, time, withdrawn=False):
    return dict(id=ref, entity=entity, action=action, actor=actor, time=time, withdrawn=withdrawn)


def histories():
    distractor = event("K8", "XA", "CONFIRMED", "Nia", "11:20")
    for rev, confirm, ta, tb, aa, ab, ia, ib in product(range(2), repeat=8):
        times = ("08:40", "10:30")
        actors = ("Mira", "Jo")
        a = event(("U4", "U5")[ia], "AX", "CONFIRMED", actors[aa], times[ta])
        b = event(("V7", "V8")[ib], "AX", ("PROPOSED", "CONFIRMED")[confirm], actors[ab], times[tb])
        yield [b, distractor, a] if rev else [a, distractor, b]


def project(rows, *fields):
    return [[row[field] for field in fields] for row in rows]


def packets(source):
    rows = [r for r in source if r["entity"] == "AX"]
    current = next(r for r in reversed(rows) if r["action"] == "CONFIRMED")
    ids = [r["id"] for r in rows]
    sequence = [r["action"] for r in rows]
    snapshot = {"time": current["time"], "actor": current["actor"]}
    summary = f'{current["actor"]} confirmed AX for {current["time"]}.'
    triples = sorted([r["id"], k, r[k]] for r in rows for k in ("entity", "action", "time", "actor"))
    thread = project(rows, "action", "time", "actor")
    values = {
        "full": source,
        "summary": summary,
        "summary_cited": summary + f' [{current["id"]}]',
        "snapshot": snapshot,
        "snapshot_cited": {**snapshot, "support": current["id"]},
        "snapshot_two_refs": {**snapshot, "support": current["id"], "latest": ids[-1]},
        "anchors": ids,
        "anchors_action": project(rows, "id", "action"),
        "anchors_action_time": project(rows, "id", "action", "time"),
        "anchors_action_time_actor": project(rows, "id", "action", "time", "actor"),
        "fetch_last": {"anchors": ids, "fetched": [rows[-1]]},
        "fetch_all": {"anchors": ids, "fetched": rows},
        "relations": triples,
        "ordered_relations": triples + [[a, "before", b] for a, b in zip(ids, ids[1:])],
        "thread": thread,
        "snapshot_thread": {"snapshot": snapshot, "thread": project(rows, "id", "action", "time", "actor")},
    }
    return values, (current["time"], current["actor"], ids[-1], tuple(sequence))


def representation_matrix():
    groups = defaultdict(lambda: defaultdict(list))
    sources = list(histories())
    for source in sources:
        values, key = packets(source)
        for arm, packet in values.items():
            groups[arm][json.dumps(packet, sort_keys=True)].append(key)
    matrix = {}
    questions = ("confirmed_time", "confirming_actor", "latest_ref", "action_sequence")
    for arm, buckets in groups.items():
        counts = dict.fromkeys(questions, 0)
        for keys in buckets.values():
            for name, answers in zip(questions, zip(*keys, strict=True), strict=True):
                if len(set(answers)) == 1:
                    counts[name] += len(keys)
        matrix[arm] = counts
    examples, _ = packets(sources[0])
    return {"worlds": len(sources), "questions": questions, "determined_worlds": matrix,
            "example_source": sources[0], "example_packets": examples}


TASKS = {
    "entity_field": ("first", "time", [("entity", "AX")]),
    "filter_order": ("last", "time", [("entity", "AX"), ("action", "CONFIRMED")]),
    "exception_scope": ("last", "time", [("entity", "AX"), ("action", "CONFIRMED"), ("withdrawn", False)]),
    "source_binding": ("last", "id", [("entity", "AX"), ("action", "CONFIRMED")]),
}
COMMON = ('L1 contains events in source order. "first" and "last" use this order. '
          'Conditions in one filter must all hold. Return the selected field as one JSON value. '
          'Return null for an empty selection.')
LEGENDS = {
    "english": "",
    "english_steps": "",
    "pipeline": "Follow operations from left to right.",
    "half_brackets": "Apply the bracketed selections, then follow the arrows from left to right.",
    "brackets": "Apply bracketed operations from left to right.",
    "brackets_one_alias": "Apply bracketed operations from left to right. @ means get the named field.",
    "brackets_aliases": ("Apply bracketed operations from left to right. < starts from a collection, "
                         "? filters, ^ takes the first row, $ takes the last row, @ gets the named field."),
    "prefix": "Read each parenthesized operation with its arguments. Evaluate the inner collection first.",
}


def programs(order, field, conditions):
    clauses = [(k, json.dumps(v) if isinstance(v, bool) else v) for k, v in conditions]
    terms = [f"{k}={v}" for k, v in clauses]
    words = " and ".join(terms)
    args = " ".join(terms)
    bracket = f"[from events][where {args}]"
    predicates = " ".join(f"({k} {v})" for k, v in clauses)
    return {
        "english": f"Return the {field} of the {order} event where {words}.",
        "english_steps": f"Start with events. Keep rows where {words}. Take the {order} row. Return its {field}.",
        "pipeline": f"events → where({', '.join(terms)}) → {order} → get({field})",
        "half_brackets": f"{bracket} → {order} → get({field})",
        "brackets": f"{bracket}[{order}][get {field}]",
        "brackets_one_alias": f"{bracket}[{order}][@ {field}]",
        "brackets_aliases": f"[< events][? {args}][{'^' if order == 'first' else '$'}][@ {field}]",
        "prefix": f"(get {field} ({order} (where {predicates} events)))",
    }


def syntax_matrix(tokenizer):
    # Each twin changes one field of a base packet. The exception base has two confirmations.
    cases = {}
    first = event("U4", "AX", "CONFIRMED", "Mira", "08:40")
    last = event("V7", "AX", "CONFIRMED", "Jo", "10:30")
    distractor = event("K8", "XA", "CONFIRMED", "Nia", "11:20")
    changes = {
        "entity_field": (0, "entity", "XA", ["08:40", "10:30"]),
        "filter_order": (1, "action", "PROPOSED", ["10:30", "08:40"]),
        "exception_scope": (1, "withdrawn", True, ["10:30", "08:40"]),
        "source_binding": (1, "id", "V8", ["V7", "V8"]),
    }
    matrix = {name: {} for name in LEGENDS}
    for task, (order, field, conditions) in TASKS.items():
        base = [first, last, distractor]
        index, changed, value, keys = changes[task]
        twin = list(base)
        twin[index] = {**base[index], changed: value}
        cases[task] = {"base": base, "twin": twin, "keys": keys}
        for packet, expected in zip((base, twin), keys, strict=True):
            eligible = [r for r in packet if all(r[k] == v for k, v in conditions)]
            assert eligible[0 if order == "first" else -1][field] == expected
        for arm, program in programs(order, field, conditions).items():
            matrix[arm][task] = program
    sizes = {}
    for arm, cells in matrix.items():
        sizes[arm] = {}
        for task, program in cells.items():
            instruction = "\n".join(part for part in (COMMON, LEGENDS[arm], program) if part)
            sizes[arm][task] = len(tokenizer.encode(instruction))
    return {"common_l0": COMMON, "legends": LEGENDS, "programs": matrix, "l1_pairs": cases,
            "l0_assembly": "Join nonempty common_l0, arm legend and cell program with one LF.",
            "tokenizer": tokenizer.name, "l0_tokens": sizes}


if __name__ == "__main__":
    import tiktoken
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("--output", type=Path)
    args = cli.parse_args()
    result = {"r2": representation_matrix(), "s2": syntax_matrix(tiktoken.get_encoding("o200k_base"))}
    payload = json.dumps(result, indent=2, ensure_ascii=False)
    if args.output:
        args.output.write_text(payload + "\n", encoding="utf-8", newline="\n")
    else:
        print(json.dumps(result, indent=2, ensure_ascii=True))
