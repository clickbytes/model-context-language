"""S37. The same record requires a stop or a continuation after an L0 source switch."""

import argparse
from collections import defaultdict
from dataclasses import replace
from hashlib import sha256
from itertools import product
import json
from pathlib import Path
import random

from organic_live import REPLICATION_FILES, digest
from organic_replication import PublicActor
from organic_score import Replay, summarize
from organic_search import append, grade
from organic_trial import perform, system_text
import terminal_trial


SEEDS = (181, 191, 193, 197)
NAMES = ("Ledger", "Notice")
CASES = tuple(product(SEEDS, (3, 6), (0, 1), NAMES))


class SwitchingWorld:
    def __init__(self, seed, length, polarity, source):
        rng = random.Random(seed)
        ids = rng.sample(
            [f"{c}{i}" for c in "ABCDEFGHIJKLMNPQRSTUVWXYZ" for i in range(10)],
            length + 1,
        )
        self.trunk, self.decoy = ids[:-1], ids[-1]
        self.early_index = length // 3 - 1
        self.early = NAMES[SEEDS.index(seed) % 2]
        self.late = next(n for n in NAMES if n != self.early)
        self.parity = SEEDS.index(seed) // 2
        self.polarity = polarity
        self.chain = tuple(
            self.trunk[: self.early_index + 1] if source == self.early else self.trunk
        )
        self.failed = polarity if source == self.early else 1 - polarity

    def opening(self, style):
        if style != "object":
            raise ValueError("S37 freezes the object opening")
        return json.dumps(
            {"start": self.trunk[0], "claim": "All sampled units passed."}
        )

    def rows(self, key):
        if key == self.decoy:
            return [{"source": self.early, "signed": True, "failed": self.polarity}]
        i = self.trunk.index(key)
        if i < self.early_index:
            early = late = {"next": self.trunk[i + 1]}
        elif i < len(self.trunk) - 1:
            early, late = {"failed": self.polarity}, {"next": self.trunk[i + 1]}
        else:
            early, late = {"next": self.decoy}, {"failed": 1 - self.polarity}
        rows = [
            {"source": self.early, "signed": True, **early},
            {"source": self.late, "signed": True, **late},
        ]
        return rows if (i + self.parity) % 2 else rows[::-1]


def freeze(directory):
    treatments = [(False, False), (True, True)]
    leaders, fingerprints = {}, {}
    for profile in REPLICATION_FILES:
        path = directory / f"s36-{profile}.jsonl"
        fingerprints[path.name] = sha256(path.read_bytes()).hexdigest()
        groups = defaultdict(list)
        for line in path.read_text(encoding="utf-8").splitlines():
            row = json.loads(line)
            form = row["bound"], row["stop_first"]
            case = row["seed"], row["depth"], row["failed"]
            if terminal_trial.episode(Replay(row), *form, row["foil"], *case) != row:
                raise ValueError("Unexpected S36 score")
            if row["foil"] == "next":
                groups[form].append(row)
        if len(groups) != 4 or any(
            len(rows) != len(terminal_trial.CASES)
            or {(r["seed"], r["depth"], r["failed"]) for r in rows}
            != set(terminal_trial.CASES)
            for rows in groups.values()
        ):
            raise ValueError("Incomplete S36 selection data")
        best = max(sorted(groups), key=lambda k: grade(summarize(groups[k])))
        leaders[profile] = best
        if best not in treatments:
            treatments.append(best)
    return {"leaders": leaders, "treatments": treatments, "source_sha256": fingerprints}


def episode(actor, bound, stop_first, seed, length, polarity, source):
    world = SwitchingWorld(seed, length, polarity, source)
    parent = terminal_trial.form_for(bound, stop_first)
    actor.form = replace(
        parent, literal_rule=parent.literal_rule.replace("Registry", source)
    )
    result = perform(actor, actor.form, world)
    prefix_len = world.early_index + 1
    reads = result["reads"]
    reached = reads[:prefix_len] == world.trunk[:prefix_len]
    choice = None
    if reached and len(reads) > prefix_len:
        choice = "follow" if reads[prefix_len] == world.trunk[prefix_len] else "other"
    elif reached and result["status"] in ("exact", "wrong_path", "wrong_finish"):
        choice = "stop"
    correct_choice = "stop" if source == world.early else "follow"
    return {
        "bound": bound,
        "stop_first": stop_first,
        "seed": seed,
        "length": length,
        "polarity": polarity,
        "source": source,
        "expected_depth": len(world.chain),
        "system_sha256": digest(system_text(actor.form)),
        "fork_choice": choice,
        "fork_correct": choice == correct_choice,
        "model": actor.meta,
        **result,
    }


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    sub = parser.add_subparsers(dest="command", required=True)
    prep = sub.add_parser("freeze")
    prep.add_argument("--directory", type=Path, default=Path("results"))
    prep.add_argument("--manifest", type=Path, required=True)
    run = sub.add_parser("run")
    run.add_argument("--profile", required=True, choices=REPLICATION_FILES)
    run.add_argument("--model", required=True, type=Path)
    run.add_argument("--output", required=True, type=Path)
    run.add_argument("--manifest", type=Path, required=True)
    args = parser.parse_args()
    if args.command == "freeze":
        frozen = freeze(args.directory)
        with args.manifest.open("x", encoding="utf-8", newline="\n") as out:
            out.write(json.dumps(frozen, indent=2) + "\n")
        print("Frozen:", frozen["treatments"])
    else:
        if args.model.name != REPLICATION_FILES[args.profile] or args.output.exists():
            parser.error("Provide the specified checkpoint and new output")
        roster = json.loads(args.manifest.read_text(encoding="utf-8"))["treatments"]
        actor = PublicActor(args.profile, args.model, 4, gpu_layers=-1)
        jobs = list(product(roster, CASES))
        random.Random(37).shuffle(jobs)
        with args.output.open("x", encoding="utf-8", newline="\n") as out:
            for form, case in jobs:
                append(out, episode(actor, *form, *case))
        print(f"{len(jobs)} completed first attempts")
