"""Reward-guided mutation and crossover of S30 forms on the development split."""

import argparse
from collections import Counter, defaultdict
from dataclasses import asdict, fields, replace
import json
from pathlib import Path
import random

from organic_live import Actor, FILES, collect, digest
from organic_score import load, summarize
from organic_trial import CANDIDATES, Form, cases


DOMAINS = {
    "rule": ("english", "steps", "formula", "named", "ascii", "decision", "state"),
    "actions": ("json", "verbs", "flat", "words", "marks"),
    "records": ("objects", "lines", "tuples", "edges"),
    "example": ("none", "start", "contrast", "worked"),
    "order": ("rule_first", "contract_first"),
    "opening": ("object", "lines", "anchor"),
    "execution": ("direct", "plan_first"),
}

# Each clause can gain words or become symbolic independently of the others.
CLAUSES = (
    (
        "Read start.",
        "First request the identifier in the opening start field.",
        "start → read(start).",
    ),
    (
        "Use signed Registry only.",
        "Select the signed row named Registry in the newest reply. Ignore Bulletin.",
        "r := rows[source=Registry & signed].",
    ),
    (
        "If next exists, read it.",
        "If that row contains a next field, request its value exactly once and inspect the new reply.",
        "r.next → read(r.next), loop.",
    ),
    (
        "If failed exists, finish at the current ID: 0 supported, positive contradicted.",
        "As soon as Registry reports failed, stop requesting records. Return the ID of this record. Zero failures supports the claim and one or more contradicts it.",
        "r.failed → finish(current, 0:supported | >0:contradicted).",
    ),
)
FOCUS = {
    "format": ("actions", "example", "order", "literal_rule"),
    "undisclosed_id": ("example", "opening", "records", "actions"),
    "wrong_finish": ("example", "rule", "literal_rule", "actions"),
    "wrong_path": ("records", "rule", "literal_rule"),
    "read_budget": ("records", "literal_rule", "example", "rule"),
    "token_budget": ("actions", "example", "rule"),
    "missing_plan": ("execution", "example"),
}


def ident(form):
    return "mix-" + digest(json.dumps(asdict(form), sort_keys=True))[:12]


def grade(s):
    # Cost can break a tie only if both alternatives actually succeeded.
    return (s["both"], s["exact"], -(s["tokens_per_exact"] or 0))


def progress(s):
    return s["full_prefix"], s["first_read"]


def mutated(form, axis, rng):
    if axis == "literal_rule":
        return replace(
            form, literal_rule=" ".join(rng.choice(group) for group in CLAUSES)
        )
    values = [v for v in DOMAINS[axis] if v != getattr(form, axis)]
    changes = {axis: rng.choice(values)}
    if axis == "rule":
        changes["literal_rule"] = ""
    return replace(form, **changes)


def compatible(form):
    return form.execution != "plan_first" or form.actions == "json"


def child(parent, other, seen, rng, strategy, posterior, parent_rows):
    all_axes = (*DOMAINS, "literal_rule")
    failures = Counter(r["status"] for r in parent_rows if r["status"] != "exact")
    common = failures.most_common(1)[0][0] if failures else "exact"
    focused = FOCUS.get(common, all_axes)
    for attempt in range(160):
        if strategy == "crossover" and attempt < 30:
            edits = {
                f.name: getattr(other, f.name)
                for f in fields(Form)
                if rng.random() < 0.5
            }
            new, axis = replace(parent, **edits), "crossover"
        else:
            available = focused if strategy == "repair" and attempt < 40 else all_axes
            axis = max(available, key=lambda a: rng.betavariate(*posterior[a]))
            new = mutated(parent, axis, rng)
        if compatible(new) and new not in seen:
            return new, axis, common
    raise RuntimeError("No unused compatible child was proposed")


def append(stream, record):
    stream.write(json.dumps(record, ensure_ascii=False) + "\n")
    stream.flush()


def search(actor, previous, rounds, captures, ledger, seed=30, sample=collect):
    rng = random.Random(seed)
    archive = defaultdict(list)
    forms = {}
    for r in previous:
        if r["split"] != "dev" or r["model"] != actor.meta:
            raise ValueError(
                "Selection requires development observations from the exact profile"
            )
        name = r["candidate"]
        forms[name] = Form(**r["form"]) if "form" in r else CANDIDATES[name].form
        archive[name].append(r)
    expected = set(cases("dev"))
    if not forms or any(
        {(r["seed"], r["depth"], r["failed"]) for r in rows} != expected
        for rows in archive.values()
    ):
        raise ValueError("Every parent requires all paired development episodes")
    stats = {name: summarize(rows) for name, rows in archive.items()}
    posterior = defaultdict(lambda: [1, 1])

    def by_name(name):
        return grade(stats[name]), progress(stats[name])

    for generation in range(1, rounds + 1):
        ranked = sorted(forms, key=by_name, reverse=True)
        champion = ranked[0]
        # A second parent samples the upper half, preserving multiple ways to progress.
        alternative = rng.choice(ranked[1 : max(2, (len(ranked) + 1) // 2)])
        scheduled = []
        seen = set(forms.values())
        for strategy in ("repair", "explore", "crossover"):
            parent = alternative if strategy == "explore" else champion
            new, axis, signal = child(
                forms[parent],
                forms[alternative],
                seen,
                rng,
                strategy,
                posterior,
                archive[parent],
            )
            seen.add(new)
            name = ident(new)
            scheduled.append((name, new, parent, axis))
            append(
                ledger,
                {
                    "event": "propose",
                    "generation": generation,
                    "candidate": name,
                    "strategy": strategy,
                    "axis": axis,
                    "signal": signal,
                    "parent": parent,
                    "second_parent": alternative if axis == "crossover" else None,
                    "parent_grade": grade(stats[parent]),
                    "form": asdict(new),
                    "prior": list(posterior[axis]),
                },
            )
        work = [
            (name, form, case)
            for name, form, _, _ in scheduled
            for case in cases("dev")
        ]
        rng.shuffle(work)
        for name, form, case in work:
            r = sample(actor, name, form, "dev", case)
            append(captures, r)
            archive[name].append(r)
        for name, form, parent, axis in scheduled:
            forms[name], stats[name] = form, summarize(archive[name])
            old, new = grade(stats[parent]), grade(stats[name])
            reward = int(new > old) - int(new < old)
            if reward:
                posterior[axis][0 if reward > 0 else 1] += 1
            append(
                ledger,
                {
                    "event": "update",
                    "generation": generation,
                    "candidate": name,
                    "parent": parent,
                    "axis": axis,
                    "child_grade": new,
                    "reward": reward,
                    "posterior": list(posterior[axis]),
                },
            )


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--profile", required=True, choices=FILES)
    parser.add_argument("--model", required=True, type=Path)
    parser.add_argument("--previous", required=True, nargs="+", type=Path)
    parser.add_argument("--rounds", required=True, type=int)
    parser.add_argument("--output", required=True, type=Path)
    parser.add_argument("--ledger", required=True, type=Path)
    parser.add_argument("--threads", type=int, default=4)
    args = parser.parse_args()
    if (
        args.model.name != FILES[args.profile]
        or args.output.exists()
        or args.ledger.exists()
        or args.rounds < 1
    ):
        parser.error(
            "Provide the specified checkpoint, fresh output paths and a positive round count"
        )
    previous = load(args.previous)
    actor = Actor(args.profile, args.model, args.threads)
    with (
        args.output.open("x", encoding="utf-8", newline="\n") as out,
        args.ledger.open("x", encoding="utf-8", newline="\n") as ledger,
    ):
        search(actor, previous, args.rounds, out, ledger)
