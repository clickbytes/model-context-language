"""S38. Compare literal joined answers to source-bound evidence pointers."""

import argparse
from dataclasses import dataclass
from itertools import product
import json
from pathlib import Path
import random
import re

from organic_live import Actor, REPLICATION_FILES
from organic_search import append
from relative_trial import SOURCES
import thread_trial


CASES = tuple(product((199, 211, 223, 227), (1, 3), (0, 1), SOURCES))
TREATMENTS = tuple(product(("rows", "by_source"), ("literal", "object", "tuple")))


@dataclass(frozen=True)
class Interface:
    view: str
    join: str

    def instruction(self, baseline):
        if self.join != "literal":
            lines = baseline.splitlines()
            lines[1] = (
                "When both terminals have been read, cite their source and their IDs in A,B order. "
                "The host looks up the observed counts there and adds them."
            )
            syntax = (
                '{"cite":{"source":"NAME","A":"ID","B":"ID"}}'
                if self.join == "object"
                else '["NAME","ID for A","ID for B"]'
            )
            lines[2] = (
                'One JSON action per turn: {"read":"ID"} or '
                + syntax
                + ". Use disclosed IDs. Up to 8 reads and 10 turns."
            )
            baseline = "\n".join(lines)
        if self.view == "by_source":
            baseline += "\nThe current record and the terminal counts in the ledger are grouped by source."
        return baseline

    def observation(self, obs):
        if self.view == "rows":
            return obs
        by_source = {
            r["source"]: {k: v for k, v in r.items() if k != "source"}
            for r in obs["rows"]
        }
        terminal = {}
        for key, source, count in obs["ledger"]["terminal"]:
            terminal.setdefault(source, []).append([key, count])
        return {
            "id": obs["id"],
            "by_source": by_source,
            "ledger": {"reads": obs["ledger"]["reads"], "terminal": terminal},
        }

    def decode(self, text):
        action, value = thread_trial.decode(text)
        if self.join == "literal" or action == "read":
            return action, value
        try:
            obj = json.loads(text)
        except ValueError:
            return None, None
        if self.join == "object":
            if not isinstance(obj, dict) or set(obj) != {"cite"}:
                return None, None
            cite = obj["cite"]
            if not isinstance(cite, dict) or set(cite) != {"source", "A", "B"}:
                return None, None
            obj = [cite["source"], cite["A"], cite["B"]]
        if (
            isinstance(obj, list)
            and len(obj) == 3
            and all(
                isinstance(s, str) and re.fullmatch(r"[A-Za-z0-9_.-]{1,24}", s)
                for s in obj
            )
        ):
            return "cite", obj
        return None, None

    @staticmethod
    def resolve(facts, pointers):
        source, a, b = pointers
        visible = {key: count for key, name, count in facts if name == source}
        if a not in visible or b not in visible:
            return None
        return {
            "A": [a, visible[a]],
            "B": [b, visible[b]],
            "total": visible[a] + visible[b],
        }


class PointerActor(Actor):
    def public_action(self, answer):
        raw = self.llm.detokenize(answer, special=True).decode(
            "utf-8", errors="replace"
        )
        return raw if self.interface.decode(raw)[0] else "[unparsed output omitted]"


def episode(actor, view, join, *case):
    actor.interface = Interface(view, join)
    return thread_trial.episode(
        actor, "prose", "formula", True, *case, interface=actor.interface
    )


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--profile", required=True, choices=REPLICATION_FILES)
    parser.add_argument("--model", required=True, type=Path)
    parser.add_argument("--output", required=True, type=Path)
    args = parser.parse_args()
    if args.model.name != REPLICATION_FILES[args.profile] or args.output.exists():
        parser.error("Provide the specified checkpoint and new output")
    actor = PointerActor(args.profile, args.model, 4, gpu_layers=-1)
    jobs = list(product(TREATMENTS, CASES))
    random.Random(38).shuffle(jobs)
    with args.output.open("x", encoding="utf-8", newline="\n") as out:
        for form, case in jobs:
            append(out, episode(actor, *form, *case))
    print(f"{len(jobs)} completed first attempts")
