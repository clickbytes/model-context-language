"""Freeze both development selections before opening the S30 transfer split."""

import argparse
from collections import defaultdict
from dataclasses import asdict
from hashlib import sha256
import json
from pathlib import Path
import random

from organic_live import Actor, FILES, collect, digest
from organic_score import load, summarize
from organic_search import append, grade, progress
from organic_trial import CANDIDATES, Form, cases, system_text


def freeze(directory):
    roster = {}
    leaders = {}
    sources = {}
    for profile in FILES:
        paths = [
            directory / f"s30-{stage}-{profile}.jsonl"
            for stage in ("g1", "g2", "search")
        ]
        for path in paths:
            sources[path.name] = sha256(path.read_bytes()).hexdigest()
        groups = defaultdict(list)
        for row in load(paths):
            if row["split"] != "dev" or row["model"]["profile"] != profile:
                raise ValueError("Unexpected split or profile in development archive")
            groups[row["candidate"]].append(row)
        expected = set(cases("dev"))
        if len(groups) != 33 or any(
            {(r["seed"], r["depth"], r["failed"]) for r in rows} != expected
            for rows in groups.values()
        ):
            raise ValueError(
                "Freeze needs 15 initial forms plus 18 completed children per profile"
            )
        summaries = {name: summarize(rows) for name, rows in groups.items()}
        leader = max(
            groups, key=lambda n: (grade(summaries[n]), progress(summaries[n]))
        )
        leaders[profile] = {"candidate": leader, "dev": summaries[leader]}
        for name in ("base", "steps", leader):
            row = groups[name][0]
            form = Form(**row["form"]) if "form" in row else CANDIDATES[name].form
            item = {"form": asdict(form), "system_sha256": digest(system_text(form))}
            if roster.setdefault(name, item) != item:
                raise ValueError("Inconsistent form under a shared name")
    return {
        "leaders": leaders,
        "roster": roster,
        "source_sha256": sources,
        "cases": cases("transfer"),
    }


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    sub = parser.add_subparsers(dest="command", required=True)
    prep = sub.add_parser("freeze")
    prep.add_argument("--directory", type=Path, default=Path("results"))
    prep.add_argument("--manifest", type=Path, required=True)
    run = sub.add_parser("run")
    run.add_argument("--manifest", type=Path, required=True)
    run.add_argument("--profile", required=True, choices=FILES)
    run.add_argument("--model", type=Path, required=True)
    run.add_argument("--output", type=Path, required=True)
    run.add_argument("--threads", type=int, default=4)
    args = parser.parse_args()
    if args.command == "freeze":
        frozen = freeze(args.directory)
        with args.manifest.open("x", encoding="utf-8", newline="\n") as out:
            out.write(json.dumps(frozen, indent=2) + "\n")
        print("Frozen:", ", ".join(frozen["roster"]))
        return
    data = json.loads(args.manifest.read_text(encoding="utf-8"))
    if args.model.name != FILES[args.profile] or [
        tuple(c) for c in data["cases"]
    ] != cases("transfer"):
        parser.error("Model or transfer cases differ from protocol")
    actor = Actor(args.profile, args.model, args.threads)
    work = [(name, case) for name in data["roster"] for case in data["cases"]]
    random.Random(30).shuffle(work)
    with args.output.open("x", encoding="utf-8", newline="\n") as out:
        for name, case in work:
            item = data["roster"][name]
            form = Form(**item["form"])
            if digest(system_text(form)) != item["system_sha256"]:
                raise ValueError("Frozen instruction has changed")
            append(out, collect(actor, name, form, "transfer", case))
    print(f"{len(work)} completed transfer episodes")


if __name__ == "__main__":
    main()
