"""Collect S41 first attempts. Replay costs, paired partitions and reuse offline."""

import argparse
from collections import Counter
import gc
import json
from pathlib import Path
import random

from organic_live import Actor, REPLICATION_FILES, digest, fragment


ROOT = Path(__file__).resolve().parents[1]
CASES = json.loads((ROOT / "experiments/topic-cases.json").read_text("utf-8"))
SHARED = (
    "\nA topic is the outcome the user wants. Group messages seeking the same outcome. "
    "Invent a short name per group. Include each input ID exactly once. "
    'Return only a JSON array of objects like {"topic":"name","events":["id"]}.'
)
SYSTEM = {
    "english": "Discover the topics in thread_1." + SHARED,
    "call": "discover(thread_1, topics)" + SHARED,
    "history": "Find all earlier event IDs seeking the same outcome as the new message. "
    "Return only a JSON array of those IDs. Return [] for a new outcome.",
}
SYSTEM["map"] = SYSTEM["history"]
PROFILES = ("qwen35", "gemma4")
ARMS = ("english", "call", "history", "map")


def compact(value):
    return json.dumps(value, ensure_ascii=False, separators=(",", ":"), allow_nan=False)


def world(index, version):
    case = CASES[index]
    rng = random.Random(4100 + index)
    ids = rng.sample([f"E{i}" for i in range(10, 99)], 5)
    records = list(zip(ids, [*case["a"], *case["b"], case["switch"][version]]))
    rng.shuffle(records)
    groups = [set(ids[:2]), set(ids[2:4])]
    groups[version].add(ids[4])
    target = {"a": groups[0], "b": groups[1], None: set()}[case["match"]]
    return dict(records), groups, target


def partition(value, ids):
    if not isinstance(value, list) or not value:
        return None
    result = []
    seen = []
    for group in value:
        if not isinstance(group, dict) or set(group) != {"topic", "events"}:
            return None
        name, events = group["topic"], group["events"]
        if not isinstance(name, str) or not name.strip() or not isinstance(events, list):
            return None
        if not events or any(not isinstance(i, str) for i in events):
            return None
        seen.extend(events)
        result.append(frozenset(events))
    return set(result) if Counter(seen) == Counter(list(ids)) else None


def read_ids(value, target):
    return (
        isinstance(value, list)
        and all(isinstance(i, str) for i in value)
        and Counter(value) == Counter(target)
    )


def prompt(index, version, arm, captures):
    records, _, _ = world(index, version)
    origin_ok = True
    if arm in ("call", "english"):
        data = {"thread_1": records}
    else:
        if arm == "history":
            data = {"thread_1": records}
        else:
            origin = captures[index, 0, "call"]
            origin_ok = partition(origin["answer"], records) is not None
            data = {"topic_map": origin["answer"] if origin_ok else []}
        data["new_message"] = CASES[index]["query"]
    return compact(data), origin_ok


def roster(arms, versions):
    jobs = [(i, v, arm) for i in range(len(CASES)) for v in versions for arm in arms]
    random.Random(41).shuffle(jobs)
    return jobs


JOBS = roster(ARMS[:2], (0, 1)) + roster(ARMS[2:], (0,))


def archive(profile, directory=ROOT / "results"):
    return directory / f"s41-{profile}.jsonl"


def collect(profile, model, directory):
    actor = Actor(profile, model, 4, gpu_layers=-1)
    captures = {}
    with archive(profile, directory).open("x", encoding="utf-8", newline="\n") as out:
        for index, version, arm in JOBS:
            data, _ = prompt(index, version, arm, captures)
            actor.reset()
            trace = actor.reply(SYSTEM[arm], data, max_output=192)
            raw = trace.pop("text")
            try:
                answer = json.loads(raw)
            except ValueError:
                answer = None
            row = {
                "case": CASES[index]["case"], "version": version, "arm": arm,
                "model": actor.meta, "answer": answer, "output_sha256": digest(raw),
                **trace,
            }
            out.write(compact(row) + "\n")
            out.flush()
            captures[index, version, arm] = row
    actor.llm.close()
    print(f"{profile}: {len(captures)} first attempts", flush=True)


def replay(profile, directory=ROOT / "results"):
    rows = [json.loads(line) for line in archive(profile, directory).read_text("utf-8").splitlines()]
    if len(rows) != len(JOBS):
        raise ValueError(f"{profile}: incomplete archive ({len(rows)}/{len(JOBS)})")
    captures = {}
    by_arm = {arm: {"ok": [], "valid": 0, "in": 0, "out": 0} for arm in ARMS}
    for row, (idx, ver, arm) in zip(rows, JOBS, strict=True):
        if (row["case"], row["version"], row["arm"], row["model"]["profile"]) != (
            CASES[idx]["case"], ver, arm, profile
        ):
            raise ValueError("Assignment changed")
        data, eligible = prompt(idx, ver, arm, captures)
        if digest(fragment(profile, SYSTEM[arm], data)) != row["delta_sha256"]:
            raise ValueError("Prompt changed")
        if not row["opening"] or row["start_pos"] != 0:
            raise ValueError("Episode did not start with one fresh metaprompt")
        records, groups, target = world(idx, ver)
        if arm in ARMS[:2]:
            pred = partition(row["answer"], records)
            valid = pred is not None
            ok = pred == set(map(frozenset, groups))
        else:
            value = row["answer"]
            valid = (
                isinstance(value, list)
                and all(isinstance(i, str) and i in records for i in value)
                and len(value) == len(set(value))
            )
            ok = eligible and read_ids(value, target)
        cell = by_arm[arm]
        cell["valid"] += valid
        cell["in"] += row["in_tokens"]
        cell["out"] += row["out_tokens"]
        if ok:
            cell["ok"].append([idx, ver])
        captures[idx, ver, arm] = row
    for arm in ARMS[:2]:
        correct = by_arm[arm]["ok"]
        by_arm[arm]["pairs"] = sum(
            [i, 0] in correct and [i, 1] in correct for i in range(len(CASES))
        )
    for arm in ARMS[2:]:
        correct = by_arm[arm]["ok"]
        by_arm[arm]["known"] = sum(CASES[i]["match"] is not None for i, _ in correct)
        by_arm[arm]["new"] = len(correct) - by_arm[arm]["known"]
    base = [captures[i, 0, "call"] for i in range(len(CASES))]
    return {
        "arms": by_arm,
        "build_in": sum(r["in_tokens"] for r in base),
        "build_out": sum(r["out_tokens"] for r in base),
        "capped": sum(not r["ended"] for r in rows),
    }


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--collect", type=Path, help="directory containing both frozen GGUFs")
    parser.add_argument("--directory", type=Path, default=ROOT / "results")
    args = parser.parse_args()
    if args.collect:
        for p in PROFILES:
            found = list(args.collect.rglob(REPLICATION_FILES[p]))
            if len(found) != 1:
                parser.error(f"Expected exactly one {REPLICATION_FILES[p]}")
            collect(p, found[0], args.directory)
            gc.collect()
    print(json.dumps({p: replay(p, args.directory) for p in PROFILES}, indent=2))


if __name__ == "__main__":
    main()
