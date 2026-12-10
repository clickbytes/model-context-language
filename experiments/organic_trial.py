"""S30. Render the same inspection through independently mutable interfaces."""

import argparse
from dataclasses import asdict, dataclass, replace
from itertools import product
import json
import random

from inspection_episode import CONTRACT, FAMILIES, LEGEND, MODES


@dataclass(frozen=True)
class Form:
    rule: str = "english"
    actions: str = "json"
    records: str = "objects"
    example: str = "none"
    order: str = "rule_first"
    execution: str = "direct"
    opening: str = "object"
    literal_rule: str = ""


@dataclass(frozen=True)
class Candidate:
    form: Form
    parents: tuple
    change: str


CANDIDATES = {"base": Candidate(Form(), (), "S29 direct English")}


def branch(name, parent, change, **edits):
    CANDIDATES[name] = Candidate(
        replace(CANDIDATES[parent].form, **edits), (parent,), change
    )


branch("steps", "base", "expand control flow", rule="steps")
branch("formula", "base", "compress control flow", rule="formula")
branch("named", "base", "teach a named operator", rule="named")
branch("ascii", "base", "teach the corresponding ASCII operator", rule="ascii")
branch("verbs", "base", "replace nested JSON with line actions", actions="verbs")
branch(
    "rows",
    "base",
    "render both evidence rows as separate labeled lines",
    records="lines",
)
branch("first_example", "base", "demonstrate substitution for ID", example="start")
branch("worked", "steps", "demonstrate an entire evidence exchange", example="worked")
branch("flat", "steps", "remove the nested finish object", actions="flat")
branch(
    "labels",
    "steps",
    "make the trusted and distracting fields explicit in the decision",
    rule="decision",
)
branch(
    "state",
    "steps",
    "represent the same control flow as a transition table",
    rule="state",
)
branch(
    "rules_last",
    "steps",
    "put the evidence rule after the output grammar",
    order="contract_first",
)
branch(
    "steps_rows",
    "steps",
    "put each evidence source on a separate line",
    records="lines",
)
branch(
    "plan",
    "steps",
    "request a public plan before the first read",
    execution="plan_first",
)

RULES = {
    **FAMILIES,
    "steps": "1. Read the start ID. 2. At every read choose the signed Registry row. "
    "3. If it has next, read exactly that ID. Repeat step 2. "
    "4. If it has failed, finish with the ID you just read. "
    "For failed=0 say supported. For failed>0 say contradicted.",
    "formula": "i=start. Loop: r=read(i)[signed Registry]; next→i=r.next, repeat; "
    "failed→finish(i, 0=supported / positive=contradicted).",
    "decision": "Look at the most recent user data. If it has start, read the value of start. "
    "If it has rows, use ONLY Registry signed=true. Ignore Bulletin even when signed. "
    "If Registry contains next, read that new ID. If Registry contains failed, read no more. "
    "Finish with the current id and say supported for 0 or contradicted for 1 or more.",
    "state": "Input | next action\nstart X | read X\n"
    "id X + signed Registry next Y | read Y\n"
    "id X + signed Registry failed 0 | finish X supported\n"
    "id X + signed Registry failed positive | finish X contradicted\n"
    "Ignore Bulletin rows.",
}

VERBS = (
    "Output one line per turn: READ ID or FINISH ID supported or FINISH ID contradicted. "
    "Replace ID with a disclosed identifier. Up to 8 reads and 10 turns including finish."
)
FLAT = (
    'Send one JSON object per turn. {"read":"ID"} asks for a record. '
    '{"supported":"ID"} and {"contradicted":"ID"} are the two final answers. '
    "Use an ID disclosed in the data. Up to 8 reads and 10 turns including finish."
)
PREFIXES = {
    "marks": {"read": "?", "supported": "+", "contradicted": "-"},
    "words": {"read": "LOOK ", "supported": "PASS ", "contradicted": "FAIL "},
}
RECORD_LEGENDS = {
    "tuples": "Each result is [current ID, rows]. Each row is [source, signed, field, value].",
    "edges": "A result starts @currentID. Each line is source / signed / field -> value.",
}


def action_text(form, action, key):
    if form.actions in PREFIXES:
        return PREFIXES[form.actions][action] + key
    if form.actions == "verbs":
        return "READ " + key if action == "read" else f"FINISH {key} {action}"
    if form.actions == "flat" or action == "read":
        return json.dumps({action: key}, separators=(",", ":"))
    return json.dumps({"finish": {"id": key, "verdict": action}}, separators=(",", ":"))


def system_text(form):
    rule = form.literal_rule or RULES[form.rule]
    if not form.literal_rule and form.rule in ("named", "ascii"):
        rule += "\n" + LEGEND
    if form.actions in PREFIXES:
        examples = [
            action_text(form, meaning, "ID")
            for meaning in ("read", "supported", "contradicted")
        ]
        contract = (
            "Return one line only. Read a record: "
            + examples[0]
            + ". Finish supported: "
            + examples[1]
            + ". Finish contradicted: "
            + examples[2]
            + ". Replace ID with the actual disclosed ID. Up to 8 reads and 10 turns."
        )
    else:
        contract = {"json": CONTRACT, "verbs": VERBS, "flat": FLAT}[form.actions]
    blocks = [rule, contract, MODES[form.execution]]
    if form.order == "contract_first":
        blocks[0], blocks[1] = blocks[1], blocks[0]
    if form.records in RECORD_LEGENDS:
        blocks.append(RECORD_LEGENDS[form.records])
    if form.example == "start":
        first = action_text(form, "read", "E7")
        blocks.append(
            "Example with a different start: given E7, your first message is " + first
        )
    if form.example == "worked":
        blocks.extend(
            (
                "Worked example with other records:",
                "start EX_A => " + action_text(form, "read", "EX_A"),
                "id EX_A, Registry next EX_B, Bulletin next EX_D => "
                + action_text(form, "read", "EX_B"),
                "id EX_B, Registry failed 1, Bulletin next EX_D => "
                + action_text(form, "contradicted", "EX_B"),
                "If Registry had failed 0 at EX_B => "
                + action_text(form, "supported", "EX_B"),
            )
        )
    if form.example == "contrast":
        blocks.append(
            "Same terminal ID, different evidence: failed=0 => "
            + action_text(form, "supported", "EX_B")
            + " ; failed=1 => "
            + action_text(form, "contradicted", "EX_B")
        )
    return "\n".join(blocks)


DEV = ((11, 23), (1, 4))
TRANSFER = ((47, 59, 71, 83), (1, 2, 4, 8))


def cases(split):
    seeds, depths = DEV if split == "dev" else TRANSFER
    return list(product(seeds, depths, (0, 1)))


@dataclass(frozen=True)
class World:
    chain: tuple
    decoy: str
    failed: int
    row_parity: int

    @classmethod
    def create(cls, seed, depth, failed):
        rng = random.Random(seed)
        ids = rng.sample(
            [
                f"{letter}{digit}"
                for letter in "ABCDEFGHIJKLMNPQRSTUVWXYZ"
                for digit in range(10)
            ],
            9,
        )
        return cls(tuple(ids[:depth]), ids[-1], failed, rng.randrange(2))

    def opening(self, style="object"):
        if style == "lines":
            return f"claim: All sampled units passed.\nstart: {self.chain[0]}"
        if style == "anchor":
            return f"All sampled units passed.\nstart={self.chain[0]}"
        return json.dumps(
            {"start": self.chain[0], "claim": "All sampled units passed."}
        )

    def rows(self, key):
        bulletin = {"source": "Bulletin", "signed": True}
        if key == self.decoy:
            return [{**bulletin, "failed": 7}]
        index = self.chain.index(key)
        value = (
            {"next": self.chain[index + 1]}
            if index + 1 < len(self.chain)
            else {"failed": self.failed}
        )
        rows = [
            {"source": "Registry", "signed": True, **value},
            {**bulletin, "next": self.decoy},
        ]
        return rows if (index + self.row_parity) % 2 else rows[::-1]


def observation(form, key, rows):
    if form.records == "objects":
        return json.dumps({"id": key, "rows": rows})
    if form.records == "tuples":
        return json.dumps(
            [
                key,
                [
                    [row["source"], row["signed"], field, row[field]]
                    for row in rows
                    for field in ("next", "failed")
                    if field in row
                ],
            ],
            separators=(",", ":"),
        )
    if form.records == "edges":
        return "\n".join(
            ["@" + key]
            + [
                f"{row['source']} / signed / {field} -> {row[field]}"
                for row in rows
                for field in ("next", "failed")
                if field in row
            ]
        )
    lines = ["id=" + key]
    for row in rows:
        field = "next" if "next" in row else "failed"
        lines.append(f"{row['source']} signed=true {field}={row[field]}")
    return "\n".join(lines)


def decode(form, raw):
    if form.actions in PREFIXES:
        line = raw.strip()
        for action, prefix in PREFIXES[form.actions].items():
            if line.startswith(prefix):
                key = line[len(prefix) :]
                if key and not any(c.isspace() for c in key):
                    return (
                        ("read", key) if action == "read" else ("finish", (key, action))
                    )
        return "invalid", None
    if form.actions == "verbs":
        if len(raw.strip().splitlines()) != 1:
            return "invalid", None
        parts = raw.split()
        if len(parts) == 2 and parts[0] == "READ":
            return "read", parts[1]
        if (
            len(parts) == 3
            and parts[0] == "FINISH"
            and parts[2] in ("supported", "contradicted")
        ):
            return "finish", (parts[1], parts[2])
    else:
        try:
            obj = json.loads(raw)
        except ValueError:
            return "invalid", None
        if isinstance(obj, dict) and len(obj) == 1:
            if isinstance(obj.get("read"), str):
                return "read", obj["read"]
            if form.actions == "flat":
                key, value = next(iter(obj.items()))
                if key in ("supported", "contradicted") and isinstance(value, str):
                    return "finish", (value, key)
                return "invalid", None
            end = obj.get("finish")
            if (
                isinstance(end, dict)
                and set(end) == {"id", "verdict"}
                and isinstance(end["id"], str)
                and end["verdict"] in ("supported", "contradicted")
            ):
                return "finish", (end["id"], end["verdict"])
            if (
                isinstance(obj.get("plan"), list)
                and obj["plan"]
                and all(isinstance(s, str) for s in obj["plan"])
            ):
                return "plan", obj["plan"]
    return "invalid", None


def perform(actor, form, world):
    actor.reset()
    initial = system_text(form)
    data = world.opening(form.opening)
    disclosed = {world.chain[0]}
    reads, turns = [], []
    prefix = 0
    status = "turn_budget"
    for index in range(10):
        turn = actor.reply(initial if index == 0 else None, data)
        turns.append(turn)
        if not turn["ended"]:
            status = "token_budget"
            break
        action, value = decode(form, turn["text"])
        if action == "invalid":
            status = "format"
            break
        if form.execution == "plan_first" and index == 0 and action != "plan":
            status = "missing_plan"
            break
        if action == "plan":
            if index != 0 or form.execution != "plan_first":
                status = "unexpected_plan"
                break
            data = '{"accepted":true}'
            continue
        if action == "finish":
            verdict = "supported" if world.failed == 0 else "contradicted"
            if tuple(reads) != world.chain:
                status = "wrong_path"
            elif value != (world.chain[-1], verdict):
                status = "wrong_finish"
            else:
                status = "exact"
            break
        if len(reads) >= 8 or value not in disclosed:
            status = "read_budget" if len(reads) >= 8 else "undisclosed_id"
            break
        if (
            prefix == len(reads)
            and prefix < len(world.chain)
            and value == world.chain[prefix]
        ):
            prefix += 1
        reads.append(value)
        rows = world.rows(value)
        disclosed.update(row["next"] for row in rows if "next" in row)
        data = observation(form, value, rows)
    return {"status": status, "prefix": prefix, "reads": reads, "turns": turns}


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--show", choices=CANDIDATES, default="base")
    item = CANDIDATES[parser.parse_args().show]
    print(json.dumps({**asdict(item), "system": system_text(item.form)}, indent=2))
