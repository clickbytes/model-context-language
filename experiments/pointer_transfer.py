"""S39. Freeze S38's high-profile choices and transfer them to fresh two-thread jobs."""

import argparse
from collections import defaultdict
from hashlib import sha256
from itertools import product
import json
from pathlib import Path
import random

from organic_live import FILES, REPLICATION_FILES
from organic_score import Replay
from organic_search import append
from pointer_trial import Interface, PointerActor
import pointer_trial
from relative_trial import SOURCES
import thread_trial


ALIASES = {"Registry": "Atlas", "Bulletin": "Cedar"}
CASES = tuple(product((229, 233, 239, 241), (2, 4), (0, 1), ALIASES.values()))


class Production(thread_trial.Production):
    def data(self, key):
        return [{**row, "source": ALIASES[row["source"]]} for row in super().data(key)]

    def expected(self, source):
        return super().expected(next(k for k in SOURCES if ALIASES[k] == source))


def metrics(rows):
    pairs = defaultdict(list)
    for r in rows:
        pairs[(r["seed"], r["depth"], r["swap"])].append(r["status"] == "exact")
    exact = sum(r["status"] == "exact" for r in rows)
    inp = sum(t["in_tokens"] for r in rows for t in r["turns"])
    out = sum(t["out_tokens"] for r in rows for t in r["turns"])
    return {
        "episodes": len(rows),
        "exact": exact,
        "switch_pairs": len(pairs),
        "switches": sum(len(a) == 2 and all(a) for a in pairs.values()),
        "input": inp,
        "output": out,
        "host_joins": sum(r["host_joins"] for r in rows),
        "both_terminals": sum(r["both_terminals"] for r in rows),
        "tokens_per_exact": round((inp + out) / exact, 2) if exact else None,
    }


def freeze(directory):
    treatments = [("rows", "literal")]
    leaders, fingerprints = {}, {}
    for profile in REPLICATION_FILES:
        path = directory / f"s38-{profile}.jsonl"
        fingerprints[path.name] = sha256(path.read_bytes()).hexdigest()
        groups = defaultdict(list)
        for line in path.read_text(encoding="utf-8").splitlines():
            row = json.loads(line)
            form = row["view"], row["join"]
            case = row["seed"], row["depth"], row["swap"], row["source"]
            if pointer_trial.episode(Replay(row), *form, *case) != row:
                raise ValueError("S38 score does not replay")
            groups[form].append(row)
        if set(groups) != set(pointer_trial.TREATMENTS) or any(
            len(rs) != 32
            or {(r["seed"], r["depth"], r["swap"], r["source"]) for r in rs}
            != set(pointer_trial.CASES)
            for rs in groups.values()
        ):
            raise ValueError("Incomplete S38 selection data")

        def rank(k):
            s = metrics(groups[k])
            return s["switches"], s["exact"], -(s["tokens_per_exact"] or 0)

        best = max(sorted(groups), key=rank)
        leaders[profile] = best
        if best not in treatments:
            treatments.append(best)
    return {"treatments": treatments, "leaders": leaders, "source_sha256": fingerprints}


def episode(actor, view, join, seed, depth, swap, source):
    actor.interface = Interface(view, join)
    return thread_trial.episode(
        actor,
        "prose",
        "formula",
        True,
        seed,
        depth,
        swap,
        source,
        interface=actor.interface,
        stage=Production(seed, depth, swap),
    )


if __name__ == "__main__":
    files = {**FILES, **REPLICATION_FILES}
    parser = argparse.ArgumentParser(description=__doc__)
    sub = parser.add_subparsers(dest="command", required=True)
    prep = sub.add_parser("freeze")
    prep.add_argument("--directory", type=Path, default=Path("results"))
    prep.add_argument("--manifest", type=Path, required=True)
    run = sub.add_parser("run")
    run.add_argument("--profile", required=True, choices=files)
    run.add_argument("--model", required=True, type=Path)
    run.add_argument("--manifest", required=True, type=Path)
    run.add_argument("--output", required=True, type=Path)
    args = parser.parse_args()
    if args.command == "freeze":
        frozen = freeze(args.directory)
        with args.manifest.open("x", encoding="utf-8", newline="\n") as out:
            out.write(json.dumps(frozen, indent=2) + "\n")
        print("Frozen:", frozen["treatments"])
    else:
        if args.model.name != files[args.profile] or args.output.exists():
            parser.error("Provide the specified checkpoint and new output")
        roster = json.loads(args.manifest.read_text(encoding="utf-8"))["treatments"]
        actor = PointerActor(
            args.profile,
            args.model,
            4,
            gpu_layers=-1 if args.profile in REPLICATION_FILES else 0,
        )
        jobs = list(product(roster, CASES))
        random.Random(39).shuffle(jobs)
        with args.output.open("x", encoding="utf-8", newline="\n") as out:
            for form, case in jobs:
                append(out, episode(actor, *form, *case))
        print(f"{len(jobs)} completed first attempts")
