"""Replay participant actions, audit incremental input and summarize paired rewards."""

import argparse
from collections import Counter, defaultdict
import json
from pathlib import Path

from organic_live import digest, fragment
from organic_trial import CANDIDATES, Form, World, perform, system_text


ROOT = Path(__file__).resolve().parents[1]


class Replay:
    def __init__(self, row):
        self.row = row
        self.meta = row["model"]

    def configure(self, dialect, constrained):
        if self.row["dialect"] != dialect or self.row["constrained"] != constrained:
            raise ValueError("Dialect differs from capture")

    def reset(self):
        self.index = 0
        self.position = 0

    def reply(self, system, data):
        turn = self.row["turns"][self.index]
        profile = self.row["model"]["profile"]
        if (
            turn["delta_sha256"] != digest(fragment(profile, system, data))
            or turn["start_pos"] != self.position
            or turn["opening"] != (system is not None)
            or not (1 <= turn["out_tokens"] <= 80 and turn["in_tokens"] > 0)
        ):
            raise ValueError(f"Wire transcript mismatch at turn {self.index}")
        self.index += 1
        self.position += turn["in_tokens"] + turn["out_tokens"]
        return turn


def audit(row):
    form = Form(**row["form"]) if "form" in row else CANDIDATES[row["candidate"]].form
    replay = Replay(row)
    reconstructed = perform(
        replay, form, World.create(row["seed"], row["depth"], row["failed"])
    )
    if row["system_sha256"] != digest(system_text(form)) or any(
        reconstructed[k] != row[k] for k in reconstructed
    ):
        raise ValueError("Archived score or prompt differs from replay")


def load(paths, verify=True):
    rows = []
    seen = set()
    for path in paths:
        with Path(path).open(encoding="utf-8") as file:
            for line in file:
                row = json.loads(line)
                key = (
                    row["split"],
                    row["model"]["profile"],
                    row["candidate"],
                    row["seed"],
                    row["depth"],
                    row["failed"],
                )
                if key in seen:
                    raise ValueError(f"Repeated first attempt {key}")
                seen.add(key)
                if verify:
                    audit(row)
                rows.append(row)
    return rows


def summarize(rows):
    pairs = defaultdict(dict)
    statuses = Counter()
    tokens_in = tokens_out = opening_in = first_read = full_prefix = 0
    for row in rows:
        correct = row["status"] == "exact"
        statuses[row["status"]] += 1
        pairs[(row["seed"], row["depth"])][row["failed"]] = correct
        first_read += row["prefix"] > 0
        full_prefix += row["prefix"] == row["depth"]
        opening_in += row["turns"][0]["in_tokens"]
        tokens_in += sum(t["in_tokens"] for t in row["turns"])
        tokens_out += sum(t["out_tokens"] for t in row["turns"])
    complete = [p for p in pairs.values() if set(p) == {0, 1}]
    exact = statuses["exact"]
    return {
        "episodes": len(rows),
        "exact": exact,
        "pairs": len(complete),
        "both": sum(all(p.values()) for p in complete),
        "first_read": first_read,
        "full_prefix": full_prefix,
        "input": tokens_in,
        "output": tokens_out,
        "opening_input": opening_in,
        "turns": sum(len(r["turns"]) for r in rows),
        "tokens_per_exact": round((tokens_in + tokens_out) / exact, 2)
        if exact
        else None,
        "stops": dict(sorted(statuses.items())),
    }


def matrix(rows):
    groups = defaultdict(list)
    for row in rows:
        groups[(row["split"], row["model"]["profile"], row["candidate"])].append(row)
    return [
        {"split": split, "profile": profile, "candidate": name, **summarize(group)}
        for (split, profile, name), group in sorted(groups.items())
    ]


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("files", nargs="*", type=Path)
    parser.add_argument("--json", action="store_true")
    args = parser.parse_args()
    groups = matrix(load(args.files or sorted((ROOT / "results").glob("s30-*.jsonl"))))
    if args.json:
        print(json.dumps(groups, indent=2))
    else:
        for g in groups:
            print(
                f"{g['split']:8} {g['profile']:6} {g['candidate']:20} {g['both']}/{g['pairs']} pairs  "
                f"{g['exact']}/{g['episodes']} episodes  tokens/exact={g['tokens_per_exact']}"
            )
