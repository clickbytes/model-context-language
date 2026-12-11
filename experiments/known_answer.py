"""S43. Measure prompts to the first exact answer on counterfactual problem pairs."""

import argparse
from collections import Counter
from itertools import permutations
import json
from pathlib import Path
import random

from organic_live import Actor, REPLICATION_FILES, digest, fragment


ROOT = Path(__file__).resolve().parents[1]
CASES = json.loads(Path(__file__).with_name("known-answer-cases.json").read_bytes())
ORDERS = ["english", *map("".join, permutations("SDR"))]
LIMIT = 3
OUTPUT_LIMIT = 64


def compact(value):
    return json.dumps(value, ensure_ascii=False, separators=(",", ":"), allow_nan=False)


def solve(family, p):
    if family == "rail":
        ready = p["feeder_arrival"] + p["minimum_transfer"]
        best = min((t["arrive"], t["id"]) for t in p["trains"] if t["depart"] >= ready)
        return [best[1], best[0]]
    if family == "stock":
        units = p["opening"].copy()
        for r in p["rows"]:
            if r["status"] == "posted":
                units[r["depot"]] += r["delta"]
        first, second, *_ = sorted(units, key=lambda k: (-units[k], k))
        return [first, units[first] - units[second]]
    if family == "meeting":
        lo, hi = p["window"]
        busy = [span for person in p["busy"].values() for span in person]
        for start in range(lo, hi - p["duration"] + 1):
            end = start + p["duration"]
            if all(end <= a or b <= start for a, b in busy):
                return [start, end]
    raise ValueError(f"No solution for {family}")


def assignments():
    jobs = []
    for case in CASES:
        for side, expected in enumerate(case["keys"]):
            data = case["packet"] | (case["change"] if side else {})
            if solve(case["family"], data) != expected:
                raise ValueError(f"Incorrect handwritten key for {case['family']}/{side}")
            for order in ORDERS:
                jobs.append((case, side, data, expected, order))
    random.Random(43).shuffle(jobs)
    return jobs


def instruction(case, order):
    clauses = {"S": ("SOURCE", case["source"]), "D": ("DECIDE", case["decide"]),
               "R": ("RETURN", case["return"])}
    if order == "english":
        return "\n".join(sentence for _, sentence in clauses.values())
    return "\n".join(f"[{clauses[k][0]}] {clauses[k][1]}" for k in order)


def request(data, previous):
    message = compact(data)
    if previous:
        message += ("\nThe previous submissions below did not pass. Recheck the original task "
                    "and submit one answer.\nPrevious submissions: " + compact(previous))
    return message


def outcome(raw, expected):
    try:
        value = json.loads(raw)
    except ValueError:
        return "format"
    if (not isinstance(value, list) or len(value) != len(expected)
            or any(type(a) is not type(b) for a, b in zip(value, expected))):
        return "format"
    return "exact" if value == expected else "wrong"


def wrapper_hides_key(raw, expected):
    """Post-hoc diagnostic on rejected answers; the live verifier always stays strict."""
    lines = raw.strip().splitlines()
    if len(lines) >= 3 and lines[0].lower() in {"```", "```json"} and lines[-1] == "```":
        return outcome("\n".join(lines[1:-1]), expected) == "exact"
    try:
        nested = json.loads(raw)
    except ValueError:
        return False
    return (isinstance(nested, list) and len(nested) == 1 and isinstance(nested[0], list)
            and outcome(json.dumps(nested[0]), expected) == "exact")


def collect(profile, model, path):
    if model.name != REPLICATION_FILES[profile]:
        raise ValueError("Checkpoint does not match the selected profile")
    jobs = assignments()
    actor = Actor(profile, model, 4, gpu_layers=-1)
    try:
        with path.open("x", encoding="utf-8", newline="\n") as out:
            for case, side, data, expected, order in jobs:
                turns, previous = [], []
                for _ in range(LIMIT):
                    actor.reset()
                    turn = actor.reply(instruction(case, order), request(data, previous), OUTPUT_LIMIT)
                    turns.append(turn)
                    if outcome(turn["text"], expected) == "exact":
                        break
                    previous.append(turn["text"])
                row = dict(family=case["family"], side=side, order=order, model=actor.meta, turns=turns)
                out.write(compact(row) + "\n")
                out.flush()
    finally:
        actor.llm.close()


def replay(profile, path):
    cells = {order: Counter() for order in ORDERS}
    episodes = []
    lines = path.read_text("utf-8").splitlines()
    for line, (case, side, data, expected, order) in zip(lines, assignments(), strict=True):
        row = json.loads(line)
        label = (case["family"], side, order)
        if (row["family"], row["side"], row["order"]) != label or row["model"]["profile"] != profile:
            raise ValueError(f"Assignment mismatch for {label}")
        turns = row["turns"]
        if not 1 <= len(turns) <= LIMIT:
            raise ValueError(f"Invalid prompt count for {label}")
        previous, statuses = [], []
        cell = cells[order]
        for n, turn in enumerate(turns, 1):
            sent = fragment(profile, instruction(case, order), request(data, previous))
            if (not turn["opening"] or turn["start_pos"] != 0
                    or digest(sent) != turn["delta_sha256"]
                    or turn["in_tokens"] <= 0 or not 1 <= turn["out_tokens"] <= OUTPUT_LIMIT):
                raise ValueError(f"Invalid prompt or token record for {label}")
            status = outcome(turn["text"], expected)
            if (status == "exact" or n == LIMIT) != (n == len(turns)):
                raise ValueError(f"Stopping rule violated for {label}")
            cell["prompts"] += 1
            cell["input"] += turn["in_tokens"]
            cell["output"] += turn["out_tokens"]
            if status == "format":
                cell["format_rejections"] += 1
                if wrapper_hides_key(turn["text"], expected):
                    cell["exact_inside_wrapper"] += 1
            statuses.append(status)
            previous.append(turn["text"])
        first_exact = len(turns) if statuses[-1] == "exact" else None
        cell[first_exact or "unsolved"] += 1
        episodes.append(dict(family=label[0], side=side, order=order, first_exact=first_exact,
                             prompts=len(turns), outcomes=statuses))
    for cell in cells.values():
        solved = sum(cell[n] for n in range(1, LIMIT + 1))
        cell["solved"] = solved
        cell["prompts_per_solution"] = cell["prompts"] / solved if solved else None
    return {"by_order": cells, "episodes": episodes}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--profile", choices=REPLICATION_FILES, required=True)
    parser.add_argument("--collect", metavar="GGUF", type=Path)
    parser.add_argument("--archive", type=Path)
    args = parser.parse_args()
    archive = args.archive or ROOT / "results" / f"s43-{args.profile}.jsonl"
    if args.collect:
        collect(args.profile, args.collect, archive)
    print(json.dumps(replay(args.profile, archive), indent=2))


if __name__ == "__main__":
    main()
