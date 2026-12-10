"""S36. Cross field binding, stop-clause order and a competing terminal cue."""

import argparse
from itertools import product
from pathlib import Path
import random

from organic_live import REPLICATION_FILES, digest
from organic_replication import PublicActor
from organic_search import append
from organic_trial import Form, World, perform, system_text


CASES = tuple(product((163, 167, 173, 179), (1, 4), (0, 1)))
TREATMENTS = tuple(product((False, True), (False, True), ("next", "opposite_count")))


def form_for(bound, stop_first):
    head = "1. Read the start ID. 2. At every read choose the signed Registry row. "
    if bound:
        head += "Use only fields of that chosen row. A next field in another row does not authorize a read. "
    advance = "If it has next, read exactly that ID. Repeat step 2."
    finish = "If it has failed, finish with the ID you just read. For failed=0 say supported. For failed>0 say contradicted."
    rules = (finish, advance) if stop_first else (advance, finish)
    return Form(rule="steps", literal_rule=head + "3. " + rules[0] + " 4. " + rules[1])


class FoilWorld(World):
    def rows(self, key):
        rows = super().rows(key)
        if key == self.chain[-1]:
            return [
                {"source": "Bulletin", "signed": True, "failed": 1 - self.failed}
                if r["source"] == "Bulletin"
                else r
                for r in rows
            ]
        return rows


def episode(actor, bound, stop_first, foil, seed, depth, failed):
    cls = World if foil == "next" else FoilWorld
    world = cls.create(seed, depth, failed)
    actor.form = form_for(bound, stop_first)
    result = perform(actor, actor.form, world)
    reads = result["reads"]
    overread = reads[:depth] == list(world.chain) and len(reads) > depth
    return {
        "bound": bound,
        "stop_first": stop_first,
        "foil": foil,
        "seed": seed,
        "depth": depth,
        "failed": failed,
        "system_sha256": digest(system_text(actor.form)),
        "overread": overread,
        "model": actor.meta,
        **result,
    }


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--profile", required=True, choices=REPLICATION_FILES)
    parser.add_argument("--model", required=True, type=Path)
    parser.add_argument("--output", required=True, type=Path)
    args = parser.parse_args()
    if args.model.name != REPLICATION_FILES[args.profile] or args.output.exists():
        parser.error("Provide the specified checkpoint and a fresh output")
    actor = PublicActor(args.profile, args.model, 4, gpu_layers=-1)
    jobs = list(product(TREATMENTS, CASES))
    random.Random(36).shuffle(jobs)
    with args.output.open("x", encoding="utf-8", newline="\n") as out:
        for treatment, case in jobs:
            append(out, episode(actor, *treatment, *case))
    print(f"{len(jobs)} completed first attempts")
