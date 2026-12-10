"""S40. Distinguish the start of a thread from its terminal evidence pointer."""

import argparse
from dataclasses import dataclass
from itertools import product
import json
from pathlib import Path
import random

from organic_live import REPLICATION_FILES
from organic_search import append
from pointer_trial import Interface, PointerActor
from pointer_transfer import ALIASES, Production
import thread_trial


CASES = tuple(product((251, 257), (2, 4), (0, 1), ALIASES.values()))
TREATMENTS = tuple(product((False, True), (False, True)))


@dataclass(frozen=True)
class Anchors(Interface):
    named_ends: bool
    sentence: bool

    def instruction(self, baseline):
        text = super().instruction(baseline)
        if self.named_ends:
            text = text.replace(
                '"A":"ID","B":"ID"', '"A_terminal_id":"ID","B_terminal_id":"ID"'
            )
        if self.sentence:
            text += (
                "\nFor each citation copy the ID of the record that actually contained failed for "
                "that thread. A start ID is valid only when that very record contained failed."
            )
        return text

    def decode(self, text):
        if not self.named_ends:
            return super().decode(text)
        try:
            obj = json.loads(text)
        except ValueError:
            return None, None
        if isinstance(obj, dict) and set(obj) == {"cite"}:
            cite = obj["cite"]
            if not isinstance(cite, dict) or set(cite) != {
                "source",
                "A_terminal_id",
                "B_terminal_id",
            }:
                return None, None
            text = json.dumps(
                {
                    "cite": {
                        "source": cite["source"],
                        "A": cite["A_terminal_id"],
                        "B": cite["B_terminal_id"],
                    }
                }
            )
        return super().decode(text)


def episode(actor, named_ends, sentence, seed, depth, swap, source):
    actor.interface = Anchors("rows", "object", named_ends, sentence)
    stage = Production(seed, depth, swap)
    result = thread_trial.episode(
        actor,
        "prose",
        "formula",
        True,
        seed,
        depth,
        swap,
        source,
        interface=actor.interface,
        stage=stage,
    )
    op, value = actor.interface.decode(result["turns"][-1]["text"])
    roots = [stage.tracks[k][0][0] for k in "AB"]
    return {
        "named_ends": named_ends,
        "sentence": sentence,
        "cited_both_starts": op == "cite" and value[1:] == roots,
        **result,
    }


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--profile", choices=REPLICATION_FILES, required=True)
    parser.add_argument("--model", type=Path, required=True)
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args()
    if args.model.name != REPLICATION_FILES[args.profile] or args.output.exists():
        parser.error("Provide the specified checkpoint and new output")
    actor = PointerActor(args.profile, args.model, 4, gpu_layers=-1)
    jobs = list(product(TREATMENTS, CASES))
    random.Random(40).shuffle(jobs)
    with args.output.open("x", encoding="utf-8", newline="\n") as out:
        for design, case in jobs:
            append(out, episode(actor, *design, *case))
    print(f"{len(jobs)} completed first attempts")
