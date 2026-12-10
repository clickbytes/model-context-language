"""S31. Compare absolute addresses and three optional host-resolved references."""

import argparse
from itertools import product
import json
from pathlib import Path
import random

from organic_live import Actor, FILES, digest
from organic_search import append


INTERFACES = ("absolute", "current", "row", "source")
SOURCES = ("Registry", "Bulletin")
CASES = tuple(product((101, 103), (1, 4), (0, 1), SOURCES))


def instruction(interface, source):
    rules = [
        f"Assess whether all sampled units passed. Read the start ID. At every step use the signed "
        f"{source} row. If it contains next, read that ID. If it contains failed, finish at the "
        "current record. Zero means PASS. A positive count means FAIL.",
        "Output one line per turn. READ ID reads a disclosed ID. PASS ID or FAIL ID finishes.",
    ]
    if interface != "absolute":
        rules.append("PASS or FAIL alone finishes at the last record you read.")
    if interface == "row":
        rules.append(
            "OPEN reads the start. ROW 1 or ROW 2 follows next in that numbered row of the latest record."
        )
    if interface == "source":
        rules.append(
            "OPEN reads the start. FOLLOW Registry or FOLLOW Bulletin follows next in that named row of the latest record."
        )
    rules.append("Use at most 8 reads and 10 turns.")
    return "\n".join(rules)


class Stage:
    def __init__(self, seed, depth, failed):
        rng = random.Random(seed)
        ids = rng.sample(
            [f"{c}{i}" for c in "ABCDEFGHIJKLMNPQRSTUVWXYZ" for i in range(10)], 15
        )
        self.start = ids[0]
        self.levels = [(self.start, self.start)] + [
            (ids[2 * i - 1], ids[2 * i]) for i in range(1, depth)
        ]
        self.locations = {
            key: i for i, level in enumerate(self.levels) for key in level
        }
        self.failed = failed
        self.parity = rng.randrange(2)

    def data(self, key):
        i = self.locations[key]
        rows = []
        for lane, source in enumerate(SOURCES):
            fact = (
                {"next": self.levels[i + 1][lane]}
                if i + 1 < len(self.levels)
                else {"failed": self.failed if lane == 0 else 1 - self.failed}
            )
            rows.append({"source": source, "signed": True, **fact})
        return rows if (i + self.parity) % 2 else rows[::-1]

    def expected(self, source):
        lane = SOURCES.index(source)
        failed = (self.failed, 1 - self.failed)[lane]
        return [level[lane] for level in self.levels], "FAIL" if failed else "PASS"


def bind(interface, text, start, current, rows):
    line = text.strip().splitlines()
    words = line[0].split() if len(line) == 1 else []
    if len(words) == 2 and words[0] in ("READ", "PASS", "FAIL"):
        return *words, "absolute"
    if interface != "absolute" and words in (["PASS"], ["FAIL"]):
        return (
            (words[0], current, "current") if current else ("unbound", None, "current")
        )
    if interface in ("row", "source") and words == ["OPEN"]:
        return "READ", start, "open"
    selected = None
    if (
        interface == "row"
        and len(words) == 2
        and words[0] == "ROW"
        and words[1] in ("1", "2")
    ):
        selected = rows[int(words[1]) - 1] if rows else {}
    if (
        interface == "source"
        and len(words) == 2
        and words[0] == "FOLLOW"
        and words[1] in SOURCES
    ):
        selected = next((r for r in rows if r["source"] == words[1]), {})
    if selected is not None:
        return (
            ("READ", selected["next"], interface)
            if "next" in selected
            else ("unbound", None, interface)
        )
    return "format", None, None


def record_data(key, rows, opening=False):
    observed = {
        "id": key,
        "rows": [dict(row=i, **r) for i, r in enumerate(rows, start=1)],
    }
    return json.dumps({"start": key, **observed} if opening else observed)


def episode(actor, interface, seed, depth, failed, source, *, prologue=None, cue=None):
    stage = Stage(seed, depth, failed)
    path, verdict = stage.expected(source)
    system = instruction(interface, source)
    data = json.dumps({"start": stage.start})
    disclosed = {stage.start}
    current, rows = None, []
    turns, bindings, reads = [], [], []
    if prologue is not None:
        system = system.replace(
            "Read the start ID.",
            "Read the start ID if the opening has no rows. "
            "If its rows are already open, inspect them immediately.",
        )
        if cue:
            system += (
                "\nExample: an opening with start E7 and no rows calls for READ E7. "
                "Once rows for E7 are on screen, use their next or failed field."
            )
        if prologue:
            current, rows = stage.start, stage.data(stage.start)
            reads.append(current)
            disclosed.update(r["next"] for r in rows if "next" in r)
            data = record_data(current, rows, opening=True)
    actor.reset()
    status = "turn_budget"
    for i in range(10):
        turn = actor.reply(system if i == 0 else None, data)
        turns.append(turn)
        if not turn["ended"]:
            status = "token_budget"
            break
        op, key, kind = bind(interface, turn["text"], stage.start, current, rows)
        bindings.append([op, key, kind])
        if op in ("format", "unbound"):
            status = op
            break
        if op in ("PASS", "FAIL"):
            if reads != path:
                status = "wrong_path"
            elif key != path[-1] or op != verdict:
                status = "wrong_finish"
            else:
                status = "exact"
            break
        if key not in disclosed or len(reads) >= 8:
            status = "undisclosed_id" if key not in disclosed else "read_budget"
            break
        current = key
        reads.append(key)
        rows = stage.data(key)
        disclosed.update(r["next"] for r in rows if "next" in r)
        data = record_data(key, rows)
    extra = {} if prologue is None else {"host_reads": int(prologue), "cue": cue}
    return {
        **extra,
        "interface": interface,
        "seed": seed,
        "depth": depth,
        "failed": failed,
        "source": source,
        "system_sha256": digest(system),
        "status": status,
        "reads": reads,
        "bindings": bindings,
        "turns": turns,
        "model": actor.meta,
    }


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--profile", choices=FILES, required=True)
    parser.add_argument("--model", type=Path, required=True)
    parser.add_argument("--output", type=Path, required=True)
    parser.add_argument("--threads", type=int, default=4)
    parser.add_argument("--study", choices=("s31", "s32"), default="s31")
    args = parser.parse_args()
    if args.model.name != FILES[args.profile]:
        parser.error("Provide the checkpoint specified by the selected profile")
    actor = Actor(args.profile, args.model, args.threads)
    if args.study == "s31":
        jobs = list(product(INTERFACES, CASES, (None,), (None,)))
    else:
        jobs = list(
            product(("absolute", "source"), CASES, (False, True), (False, True))
        )
    random.Random(31).shuffle(jobs)
    with args.output.open("x", encoding="utf-8", newline="\n") as out:
        for interface, case, prologue, cue in jobs:
            append(out, episode(actor, interface, *case, prologue=prologue, cue=cue))
    print(f"{len(jobs)} completed first attempts")
