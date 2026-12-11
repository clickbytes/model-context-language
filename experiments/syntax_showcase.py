"""S46. Paired, complete examples of eight tasks in four instruction renderings."""

import argparse
from hashlib import file_digest
from itertools import combinations, product
import json
from pathlib import Path
import random

from known_answer import ROOT, compact
from organic_live import Actor, REPLICATION_FILES, digest, fragment


RULES = {
    "verify": "Read the source named selected. Return true when its failed count is zero, otherwise false.",
    "history": "Find the last row with status SEALED in source order. Return its value, or null when no row matches.",
    "select": "Among eligible offers choose the lowest price, breaking ties by alphabetically smallest ID. Return its ID or null.",
    "optimize": "Choose a subset of offers without replacement maximizing total units at or below budget. Break ties by fewer offers, then alphabetically smallest sorted ID list. Return that sorted ID list.",
    "reconcile": "Look up the selected lot in both stock and demand. Return stock minus demand as an integer.",
    "traverse": "Starting at root, follow next until a terminal value. Return that value. Return the string cycle on revisiting a node. Stop with the string limit before visiting more than max_visits nodes.",
    "topics": "Group messages by their explicit goal field. Return groups as arrays of IDs sorted alphabetically inside each group. Sort groups by their first ID. Ignore wording and source order.",
    "handoff": "Read events in source order. Return the value of the last CONFIRMED event for the selected target, or null. A PROPOSED event does not supersede confirmation.",
}
SHORT = {"verify": "VERIFY selected", "history": 'LAST value WHERE status="SEALED"',
         "select": "WHERE eligible | SORT(price,id) | FIRST id",
         "optimize": "SUBSETS | SUM(units)<=budget | BEST(max sum,min count,lex IDs) | IDs",
         "reconcile": "stock[selected] - demand[selected]",
         "traverse": "WALK(root,next,max_visits)", "topics": "discover(messages, goals)",
         "handoff": 'LAST value WHERE target=selected AND kind="CONFIRMED"'}
ARMS = ("english", "named", "ascii", "program")
CAP = 160


def fixture(task, side, split):
    # Transfer changes names, quantities and graph shape without changing instructions.
    n = 7 if split == "transfer" else 0
    a, b, c = ("R9", "M4", "V2") if n else ("A", "B", "C")
    if task == "verify":
        return dict(selected=b if side else a, sources={a: {"failed": 1 + n}, b: {"failed": 0}})
    if task == "history":
        return {"rows": [{"status": "SEALED", "value": n},
                         {"status": "SEALED" if side else "PENDING", "value": 20 + n}]}
    if task == "select":
        return {"offers": [{"id": a, "eligible": bool(side), "price": 1 + n},
                           {"id": b, "eligible": True, "price": 3 + n},
                           {"id": c, "eligible": True, "price": 4 + n}]}
    if task == "optimize":
        return {"budget": (9 if side else 10) + n,
                "offers": [{"id": a, "units": 10 + n}, {"id": b, "units": 6 + n},
                           {"id": c, "units": 4}]}
    if task == "reconcile":
        return {"selected": b if side else a, "stock": {a: 14 + n, b: 6 + n},
                "demand": {a: 9, b: 10}}
    if task == "traverse":
        nodes = {a: {"next": b}, b: {"next": a} if side else {"value": n}}
        if n:
            nodes = {a: {"next": c}, c: {"next": b}, **{b: nodes[b]}}
        return {"root": a, "max_visits": 4, "nodes": nodes}
    if task == "topics":
        return {"messages": [{"id": a, "text": "The link expired", "goal": "invoice"},
                             {"id": b, "text": "Send the receipt", "goal": "account" if side else "invoice"},
                             {"id": c, "text": "The link expired", "goal": "account"}]}
    return {"selected": a, "events": [
        {"target": a, "kind": "CONFIRMED", "value": "10:00"},
        {"target": b, "kind": "CONFIRMED", "value": "09:00"},
        {"target": a, "kind": "CONFIRMED" if side else "PROPOSED", "value": "11:30" if n else "11:00"}]}


def oracle(task, p):
    if task == "verify":
        return p["sources"][p["selected"]]["failed"] == 0
    if task == "history":
        return next((r["value"] for r in reversed(p["rows"]) if r["status"] == "SEALED"), None)
    if task == "select":
        return next((r["id"] for r in sorted(p["offers"], key=lambda r: (r["price"], r["id"]))
                     if r["eligible"]), None)
    if task == "optimize":
        options = [subset for count in range(len(p["offers"]) + 1)
                   for subset in combinations(p["offers"], count)
                   if sum(r["units"] for r in subset) <= p["budget"]]
        best = min(options, key=lambda s: (-sum(r["units"] for r in s), len(s),
                                          sorted(r["id"] for r in s)))
        return sorted(r["id"] for r in best)
    if task == "reconcile":
        return p["stock"][p["selected"]] - p["demand"][p["selected"]]
    if task == "traverse":
        seen, node = set(), p["root"]
        while True:
            if node in seen:
                return "cycle"
            if len(seen) == p["max_visits"]:
                return "limit"
            seen.add(node)
            row = p["nodes"][node]
            if "value" in row:
                return row["value"]
            node = row["next"]
    if task == "topics":
        groups = {}
        for r in p["messages"]:
            groups.setdefault(r["goal"], []).append(r["id"])
        return sorted([sorted(ids) for ids in groups.values()], key=lambda g: g[0])
    return next((r["value"] for r in reversed(p["events"])
                 if r["target"] == p["selected"] and r["kind"] == "CONFIRMED"), None)


def instruction(task, arm):
    contract = "Return only the JSON value of the answer, without Markdown."
    rule = RULES[task]
    if arm == "english":
        return rule + "\n" + contract
    if arm == "named":
        return f"[{task}]\nLocal legend: [{task}] means: {rule}\n{contract}"
    if arm == "ascii":
        return f"[@]\nLocal legend: [@] means: {rule}\n{contract}"
    return f"{SHORT[task]}\nLocal definition of this program: {rule}\n{contract}"


def schedule(split):
    jobs = list(product(RULES, (0, 1), ARMS))
    random.Random("S46-" + split).shuffle(jobs)
    return jobs


def grade(raw, expected):
    try:
        value = json.loads(raw)
    except ValueError:
        return "format"
    return "exact" if compact(value) == compact(expected) else "wrong"


def collect(profile, model, split, path):
    if model.name != REPLICATION_FILES[profile]:
        raise ValueError("Wrong checkpoint")
    actor = Actor(profile, model, 4, gpu_layers=-1)
    try:
        with path.open("x", encoding="utf-8", newline="\n") as out:
            for task, side, arm in schedule(split):
                data = fixture(task, side, split)
                actor.reset()
                system = instruction(task, arm)
                turn = actor.reply(system, compact(data), CAP)
                row = dict(task=task, side=side, arm=arm, split=split, model=actor.meta,
                           instruction=system, data=data, expected=oracle(task, data), turn=turn)
                out.write(compact(row) + "\n")
                out.flush()
    finally:
        actor.llm.close()


def replay(profile, split, path):
    cells = {arm: dict(exact=0, format=0, pairs=0, input=0, output=0, calls=0) for arm in ARMS}
    hits = set()
    for line, job in zip(path.read_bytes().splitlines(), schedule(split), strict=True):
        row = json.loads(line)
        task, side, arm = job
        data, system = fixture(task, side, split), instruction(task, arm)
        turn = row["turn"]
        if ((row["task"], row["side"], row["arm"]) != job or row["split"] != split
                or row["model"]["profile"] != profile or row["data"] != data
                or row["instruction"] != system or compact(row["expected"]) != compact(oracle(task, data))
                or turn["delta_sha256"] != digest(fragment(profile, system, compact(data)))
                or not turn["opening"] or turn["start_pos"] != 0
                or turn["in_tokens"] <= 0 or not 1 <= turn["out_tokens"] <= CAP):
            raise ValueError(f"Corrupt assignment {job}")
        status = grade(turn["text"], row["expected"])
        cell = cells[arm]
        cell["calls"] += 1
        cell["exact"] += status == "exact"
        cell["format"] += status == "format"
        cell["input"] += turn["in_tokens"]
        cell["output"] += turn["out_tokens"]
        if status == "exact":
            hits.add(job)
    for arm in ARMS:
        cells[arm]["pairs"] = sum(all((task, side, arm) in hits for side in (0, 1)) for task in RULES)
    return cells


def audit_tokenizer(profile, model):
    """Verify every archived native input against its actual GGUF tokenizer."""
    from llama_cpp import Llama

    with model.open("rb") as source:
        checksum = file_digest(source, "sha256").hexdigest()
    llm = Llama(model_path=str(model), vocab_only=True, verbose=False)
    checked, input_tokens = 0, 0
    try:
        for split in ("development", "transfer"):
            path = ROOT / "results" / f"s46-{split}-{profile}.jsonl"
            replay(profile, split, path)
            for line in path.read_bytes().splitlines():
                row = json.loads(line)
                if row["model"]["sha256"] != checksum:
                    raise ValueError("Checkpoint mismatch")
                rendered = fragment(profile, row["instruction"], compact(row["data"]))
                native = llm.tokenize(rendered.encode(), add_bos=False, special=True)
                if len(native) != row["turn"]["in_tokens"]:
                    raise ValueError("Native input count mismatch")
                checked += 1
                input_tokens += len(native)
    finally:
        llm.close()
    return dict(profile=profile, checkpoint_sha256=checksum, checked=checked, input_tokens=input_tokens)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--profile", choices=REPLICATION_FILES, required=True)
    parser.add_argument("--split", choices=("development", "transfer"), required=True)
    parser.add_argument("--collect", type=Path)
    parser.add_argument("--audit-tokenizer", type=Path)
    args = parser.parse_args()
    path = ROOT / "results" / f"s46-{args.split}-{args.profile}.jsonl"
    if args.collect:
        collect(args.profile, args.collect, args.split, path)
    result = (audit_tokenizer(args.profile, args.audit_tokenizer) if args.audit_tokenizer
              else replay(args.profile, args.split, path))
    print(json.dumps(result, indent=2))


if __name__ == "__main__":
    main()
