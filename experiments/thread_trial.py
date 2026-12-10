"""S35. Two dependent evidence threads, a join, and optional public bookkeeping."""

import argparse
from itertools import product
import json
from pathlib import Path
import random
import re

from organic_live import Actor, FILES, REPLICATION_FILES, digest
from organic_search import append
from relative_trial import SOURCES

TREATMENTS = tuple(product(("prose", "loop"), ("prose", "formula"), (False, True)))
CASES = tuple(product((151, 157), (1, 4), (0, 1), SOURCES))


def instruction(traversal, ending, memory, source):
    walk = (
        f"Start two inspections at A and B. For each, read its ID. Use the signed {source} row. "
        "When that row gives next, read that ID and continue. When it gives failed, keep this ID "
        "and its failure count for this inspection."
        if traversal == "prose"
        else f"For t in [A,B]: i=start[t]; loop r=read(i)[signed {source}]; "
        "if next in r: i=r.next, repeat; else save t=[i,r.failed], break."
    )
    finish = (
        "Complete both inspections. Return the terminal ID and failure count for A and B, "
        "then add their two failure counts to obtain total."
        if ending == "prose"
        else "When A and B saved: finish(A,B,total=A.count+B.count)."
    )
    wire = (
        'One JSON action per turn: {"read":"ID"} or '
        '{"finish":{"A":["ID",count],"B":["ID",count],"total":sum}}. '
        "Use disclosed IDs. Up to 8 reads and 10 turns."
    )
    note = (
        "\nThe ledger lists previous reads and terminal facts from both sources."
        if memory
        else ""
    )
    return "\n".join((walk, finish, wire)) + note


class Production:
    def __init__(self, seed, depth, swap):
        rng = random.Random(seed)
        ids = iter(
            rng.sample(
                [f"{c}{i}" for c in "ABCDEFGHIJKLMNPQRSTUVWXYZ" for i in range(10)], 32
            )
        )
        self.tracks = {}
        self.location = {}
        for label in "AB":
            root = next(ids)
            levels = [(root, root)] + [(next(ids), next(ids)) for _ in range(depth - 1)]
            self.tracks[label] = levels
            for i, level in enumerate(levels):
                for key in level:
                    self.location[key] = label, i
        self.parity = rng.randrange(2)
        self.swap = swap

    def count(self, label, lane):
        return ((0, 1), (2, 0))[self.swap ^ lane][label == "B"]

    def data(self, key):
        label, i = self.location[key]
        levels = self.tracks[label]
        rows = []
        for lane, source in enumerate(SOURCES):
            fact = (
                {"next": levels[i + 1][lane]}
                if i + 1 < len(levels)
                else {"failed": self.count(label, lane)}
            )
            rows.append({"source": source, "signed": True, **fact})
        return rows if (i + self.parity + (label == "B")) % 2 else rows[::-1]

    def expected(self, source):
        lane = SOURCES.index(source)
        paths = {
            label: [level[lane] for level in levels]
            for label, levels in self.tracks.items()
        }
        key = {
            label: [path[-1], self.count(label, lane)] for label, path in paths.items()
        }
        key["total"] = key["A"][1] + key["B"][1]
        return paths, key


def decode(text):
    try:
        obj = json.loads(text)
    except ValueError:
        return None, None
    if not isinstance(obj, dict) or len(obj) != 1:
        return None, None
    if isinstance(obj.get("read"), str) and re.fullmatch(
        r"[a-zA-Z0-9_.-]{1,24}", obj["read"]
    ):
        return "read", obj["read"]
    end = obj.get("finish")
    if (
        not isinstance(end, dict)
        or set(end) != {"A", "B", "total"}
        or type(end["total"]) is not int
    ):
        return None, None
    for label in "AB":
        pair = end[label]
        if (
            not isinstance(pair, list)
            or len(pair) != 2
            or not isinstance(pair[0], str)
            or not re.fullmatch(r"[a-zA-Z0-9_.-]{1,24}", pair[0])
            or type(pair[1]) is not int
        ):
            return None, None
    return "finish", end


class ThreadActor(Actor):
    def public_action(self, answer):
        raw = self.llm.detokenize(answer, special=True).decode(
            "utf-8", errors="replace"
        )
        return raw if decode(raw)[0] else "[unparsed output omitted]"


def episode(
    actor,
    traversal,
    ending,
    memory,
    seed,
    depth,
    swap,
    source,
    *,
    interface=None,
    stage=None,
):
    if stage is None:
        stage = Production(seed, depth, swap)
    paths, key = stage.expected(source)
    system = instruction(traversal, ending, memory, source)
    if interface:
        system = interface.instruction(system)
    roots = {label: levels[0][0] for label, levels in stage.tracks.items()}
    data = json.dumps({"start": roots})
    disclosed = set(roots.values())
    reads, facts, turns = [], [], []
    answer = None
    host_joins = 0
    cited_source = None
    status = "turn_budget"
    actor.reset()
    for index in range(10):
        turn = actor.reply(system if index == 0 else None, data)
        turns.append(turn)
        if not turn["ended"]:
            status = "token_budget"
            break
        action, value = (
            interface.decode(turn["text"]) if interface else decode(turn["text"])
        )
        if action is None:
            status = "format"
            break
        if action == "cite":
            cited_source = value[0]
            value = interface.resolve(facts, value)
            if value is None:
                status = "unbound"
                break
            host_joins += 1
            action = "finish"
        if action == "finish":
            answer = value
            traversed = {
                label: [k for k in reads if stage.location[k][0] == label]
                for label in "AB"
            }
            correct = value == key and cited_source in (None, source)
            status = (
                "wrong_path"
                if traversed != paths
                else ("exact" if correct else "wrong_finish")
            )
            break
        if value not in disclosed or len(reads) >= 8:
            status = "undisclosed_id" if value not in disclosed else "read_budget"
            break
        rows = stage.data(value)
        reads.append(value)
        disclosed.update(r["next"] for r in rows if "next" in r)
        obs = {"id": value, "rows": rows}
        if memory:
            facts.extend(
                [value, r["source"], r["failed"]]
                for r in rows
                if "failed" in r and r["signed"]
            )
            obs["ledger"] = {"reads": reads, "terminal": facts}
        if interface:
            obs = interface.observation(obs)
        data = json.dumps(obs, separators=(",", ":"))
    extra = (
        {}
        if interface is None
        else {"view": interface.view, "join": interface.join, "host_joins": host_joins}
    )
    return {
        **extra,
        "traversal": traversal,
        "ending": ending,
        "memory": memory,
        "seed": seed,
        "depth": depth,
        "swap": swap,
        "source": source,
        "system_sha256": digest(system),
        "reads": reads,
        "both_terminals": all(path[-1] in reads for path in paths.values()),
        "answer_exact": answer == key,
        "status": status,
        "turns": turns,
        "model": actor.meta,
    }


if __name__ == "__main__":
    files = {**FILES, **REPLICATION_FILES}
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--profile", choices=files, required=True)
    parser.add_argument("--model", type=Path, required=True)
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args()
    if args.model.name != files[args.profile] or args.output.exists():
        parser.error("Provide the specified checkpoint and a fresh output")
    actor = ThreadActor(
        args.profile,
        args.model,
        4,
        gpu_layers=-1 if args.profile in REPLICATION_FILES else 0,
    )
    jobs = list(product(TREATMENTS, CASES))
    random.Random(35).shuffle(jobs)
    with args.output.open("x", encoding="utf-8", newline="\n") as out:
        for form, case in jobs:
            append(out, episode(actor, *form, *case))
    print(f"{len(jobs)} completed first attempts")
