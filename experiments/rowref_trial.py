"""S44. Compare full answers with binary row references decoded by the host."""

import argparse
from itertools import product
import json
from pathlib import Path
import random
import sys

from known_answer import CASES, OUTPUT_LIMIT, ROOT, compact, solve
from organic_live import Actor, REPLICATION_FILES, digest, fragment

sys.path.insert(0, str(ROOT / "codec"))
from rowref import Table  # noqa: E402


RAIL = next(case for case in CASES if case["family"] == "rail")
SPEC = json.loads((ROOT / "codec/rail.json").read_bytes())
KEYS = {538: ["X4", 570], 540: ["E7", 582], 541: ["L2", 596], 553: ["B3", 604], 554: None}
CONTRACTS = {
    "full": RAIL["return"] + " Return null if no train is catchable.",
    "index": "Return only the zero-based row index of the chosen train, or null if no train is catchable.",
    "id": "Return only the chosen train ID, or null if no train is catchable.",
}


def schedule(id_followup=False):
    arms = ("id",) if id_followup else ("full", "index")
    jobs = list(product(KEYS, (0, 2), arms))
    random.Random(44).shuffle(jobs)
    return jobs


def scenario(arrival, offset, arm):
    rows = SPEC["rows"][offset:] + SPEC["rows"][:offset]
    data = RAIL["packet"] | {"feeder_arrival": arrival, "trains": rows}
    expected = KEYS[arrival]
    if expected is None:
        if any(t["depart"] >= arrival + data["minimum_transfer"] for t in rows):
            raise ValueError("No-connection key conflicts with the timetable")
    elif solve("rail", data) != expected:
        raise ValueError("Handwritten answer conflicts with the timetable")
    system = "\n".join((RAIL["source"], RAIL["decide"], CONTRACTS[arm]))
    return system, compact(data), Table(SPEC | {"rows": rows})


def score(arm, text, table, expected):
    if arm in ("index", "id"):
        try:
            packet = table.encode(text, context=table.context, key="id" if arm == "id" else None)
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
    if (not isinstance(value, list) or len(value) != 2 or not isinstance(value[0], str)
            or type(value[1]) is not int):
        return "format"
    return "exact" if value == expected else "wrong"


def capture(profile, model, archive, id_followup):
    if model.name != REPLICATION_FILES[profile]:
        raise ValueError("Checkpoint does not match the selected profile")
    actor = Actor(profile, model, 4, gpu_layers=-1)
    try:
        with archive.open("x", encoding="utf-8", newline="\n") as out:
            for arrival, offset, arm in schedule(id_followup):
                system, data, table = scenario(arrival, offset, arm)
                actor.reset()
                turn = actor.reply(system, data, OUTPUT_LIMIT)
                row = dict(arrival=arrival, offset=offset, arm=arm, context=table.context,
                           model=actor.meta, turn=turn)
                out.write(compact(row) + "\n")
                out.flush()
    finally:
        actor.llm.close()


def replay(profile, archive, id_followup=False):
    jobs = schedule(id_followup)
    cells = {arm: dict(exact=0, format_errors=0, input=0, output=0, pairs=0) for _, _, arm in jobs}
    hits = {arm: [] for arm in cells}
    for line, job in zip(archive.read_bytes().splitlines(), jobs, strict=True):
        row = json.loads(line)
        arrival, offset, arm = job
        system, data, table = scenario(*job)
        turn = row["turn"]
        if ((row["arrival"], row["offset"], row["arm"]) != job or row["context"] != table.context
                or row["model"]["profile"] != profile or not turn["opening"] or turn["start_pos"] != 0
                or turn["delta_sha256"] != digest(fragment(profile, system, data))
                or turn["in_tokens"] <= 0 or not 1 <= turn["out_tokens"] <= OUTPUT_LIMIT):
            raise ValueError(f"Bad capture for {job}")
        status = score(arm, turn["text"], table, KEYS[arrival])
        cell = cells[arm]
        cell["format_errors"] += status == "format"
        cell["input"] += turn["in_tokens"]
        cell["output"] += turn["out_tokens"]
        if status == "exact":
            cell["exact"] += 1
            hits[arm].append(arrival)
    for arm, cell in cells.items():
        cell["pairs"] = sum(hits[arm].count(arrival) == 2 for arrival in KEYS)
    return cells


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--profile", choices=REPLICATION_FILES, required=True)
    parser.add_argument("--collect", metavar="GGUF", type=Path)
    parser.add_argument("--archive", type=Path)
    parser.add_argument("--id-followup", action="store_true", help="Run the later ID-only comparison")
    args = parser.parse_args()
    prefix = "s44-id" if args.id_followup else "s44"
    path = args.archive or ROOT / "results" / f"{prefix}-{args.profile}.jsonl"
    if args.collect:
        capture(args.profile, args.collect, path, args.id_followup)
    print(json.dumps(replay(args.profile, path, args.id_followup), indent=2))


if __name__ == "__main__":
    main()
