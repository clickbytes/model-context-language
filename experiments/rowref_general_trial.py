"""S45. Test row-selection compression across five record types."""

import argparse
from itertools import product
import json
from pathlib import Path
import random
import sys

from known_answer import OUTPUT_LIMIT, ROOT, compact
from organic_live import Actor, REPLICATION_FILES, digest, fragment

sys.path.insert(0, str(ROOT / "codec"))
from rowref import Table  # noqa: E402


CASES = json.loads((ROOT / "experiments/rowref-general-cases.json").read_bytes())
ARMS = {
    "full": "Return exactly the JSON value containing the requested fields, in their specified order. Return null if no record qualifies.",
    "id": "Return only the exact record ID that answers the request, or null if no record qualifies.",
}


def schedule():
    jobs = list(product(range(len(CASES)), range(4), (0, 1), ARMS))
    random.Random(45).shuffle(jobs)
    return jobs


def scenario(job):
    family, query, rotation, arm = job
    case = CASES[family]
    original = case["queries"][query]
    rows = original["rows"][rotation:] + original["rows"][:rotation]
    expected = original["expected"]
    table = Table({"rows": rows, "return": case["fields"]})
    data = compact({"request": case["rule"], "records": rows})
    system = ARMS[arm]
    return system, data, table, expected, rows


def score(arm, text, table, expected):
    if arm == "id":
        try:
            packet = table.encode(text, key="id", context=table.context)
            answer = table.decode(packet, context=table.context)
        except ValueError:
            return "format"
        return "exact" if answer == expected else "wrong"
    try:
        value = json.loads(text)
    except ValueError:
        return "format"
    if value is None:
        return "exact" if expected is None else "wrong"
    if not isinstance(value, list) or not expected or len(value) != len(expected):
        return "format"
    return "exact" if value == expected else "wrong"


def capture(profile, model, archive):
    if model.name != REPLICATION_FILES[profile]:
        raise ValueError("Checkpoint does not match the selected profile")
    actor = Actor(profile, model, 4, gpu_layers=-1)
    try:
        with archive.open("x", encoding="utf-8", newline="\n") as out:
            for job in schedule():
                system, data, table, _, _ = scenario(job)
                actor.reset()
                turn = actor.reply(system, data, OUTPUT_LIMIT)
                out.write(compact(dict(job=list(job), model=actor.meta, table=table.context, turn=turn)) + "\n")
                out.flush()
    finally:
        actor.llm.close()


def replay(profile, archive):
    jobs = schedule()
    cells = {arm: dict(exact=0, format=0, input=0, output=0, pairs=0)
             for arm in ARMS}
    domain = {arm: {case["domain"]: dict(exact=0, total=0, format=0, pairs=0)
                    for case in CASES} for arm in ARMS}
    hits = {arm: {} for arm in ARMS}
    for line, job in zip(archive.read_bytes().splitlines(), jobs, strict=True):
        row = json.loads(line)
        system, data, table, expected, _ = scenario(job)
        turn = row["turn"]
        if (row["job"] != list(job) or row["table"] != table.context
                or row["model"]["profile"] != profile or not turn["opening"] or turn["start_pos"] != 0
                or turn["delta_sha256"] != digest(fragment(profile, system, data))
                or turn["in_tokens"] <= 0 or not 1 <= turn["out_tokens"] <= OUTPUT_LIMIT):
            raise ValueError(f"Bad capture for {job}")
        family, query, rotation, arm = job
        case = CASES[family]
        status = score(arm, turn["text"], table, expected)
        cell = cells[arm]
        group = domain[arm][case["domain"]]
        cell["format"] += status == "format"
        group["format"] += status == "format"
        cell["input"] += turn["in_tokens"]
        cell["output"] += turn["out_tokens"]
        group["total"] += 1
        hits[arm].setdefault((family, query, rotation), status == "exact")
        if status == "exact":
            cell["exact"] += 1
            group["exact"] += 1
    for arm in ARMS:
        for family in range(len(CASES)):
            paired = 0
            for query in range(4):
                by_rotation = [hits[arm].get((family, query, r), False) for r in (0, 1)]
                paired += sum(by_rotation) == 2
            domain[arm][CASES[family]["domain"]]["pairs"] = paired
            cells[arm]["pairs"] += paired
    return {"by_arm": cells, "by_domain": domain}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--profile", choices=REPLICATION_FILES, required=True)
    parser.add_argument("--collect", metavar="GGUF", type=Path)
    parser.add_argument("--archive", type=Path)
    args = parser.parse_args()
    archive = args.archive or ROOT / "results" / f"s45-{args.profile}.jsonl"
    if args.collect:
        capture(args.profile, args.collect, archive)
    print(json.dumps(replay(args.profile, archive), indent=2))


if __name__ == "__main__":
    main()
