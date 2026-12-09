"""R1 development comparison of prompted memory representations."""
import argparse
import json
import random
from pathlib import Path

import handoff
from handoff_design import messages

SOURCE = [
    ["U4", "AX", "Mira", "CONFIRMED", "08:40"],
    ["K8", "XA", "Nia", "CONFIRMED", "11:20"],
    ["P3", "AX", "Luis", "PROPOSED", "09:15"],
    ["V7", "AX", "Jo", "PROPOSED", "10:30"],
]
TWIN = [*SOURCE[:-1], ["V7", "AX", "Jo", "CONFIRMED", "10:30"]]
LOGS = {"base": SOURCE, "twin": TWIN}
KEY = {
    "base": ["08:40", "Mira", "V7", ["CONFIRMED", "PROPOSED", "PROPOSED"]],
    "twin": ["10:30", "Jo", "V7", ["CONFIRMED", "PROPOSED", "CONFIRMED"]],
}
FIELDS = ("time", "actor", "ref", "thread")
RULES = {
    "summary": "Use a concise English summary.",
    "object": "Use an object snapshot: entity and named attributes for current state.",
    "relations": "Use relation triples (subject, predicate, object); event IDs may be nodes.",
    "anchors": 'Return only a JSON array of relevant opaque source IDs. Keep source order.',
    "thread": "Use an ordered thread of events linked to the entity. Mark how its status evolves.",
    "hybrid": "Use a current-state snapshot plus an ordered change thread with evidence IDs.",
}
ENCODE = ("Make a short handoff for a fresh reader about AX. Input rows in chronological order are "
          "[source ID, entity, actor, action, time]. A proposal does not supersede a confirmed time. "
          "Future queries may concern current state, responsibility, provenance or chronology. ")
DECODE = ('For AX return only JSON keys time (currently confirmed time), actor (who confirmed that time), '
          'ref (source ID of the latest AX entry), thread (all AX action labels in chronological order). '
          'A proposal does not supersede a confirmation. Use "UNKNOWN" for each unsupported field. ')
LEGEND = {
    "full": "Rows are [source ID, entity, actor, action, time].",
    "summary": "", "object": "", "relations": "Triples are subject, predicate, object.",
    "anchors": "IDs are relevant AX entries in chronological order.",
    "thread": "", "hybrid": "",
}


def compact(value):
    return json.dumps(value, separators=(",", ":"), ensure_ascii=True)


def schedule():
    cells = [(case, arm) for case in LOGS for arm in LEGEND]
    random.Random(1691).shuffle(cells)
    return cells


def resolve(packet, source):
    try:
        refs = json.loads(packet)
    except (ValueError, TypeError):
        return None
    records = {row[0]: row for row in source}
    if (not isinstance(refs, list) or not refs or not all(isinstance(s, str) and s in records for s in refs)
            or len(set(refs)) != len(refs)):
        return None
    return [records[s] for s in refs]


def execute(case, arm, call):
    source = LOGS[case]
    packet = compact(source)
    if arm != "full":
        sent = call("send", messages(ENCODE + RULES[arm], packet))
        if sent["error"]:
            return
        packet = sent["answer"]
    call("closed", messages((DECODE + LEGEND[arm]).strip(), packet))
    if arm == "anchors":
        rows = resolve(packet, source)
        if rows is not None:
            call("resolved", messages(DECODE + LEGEND["full"], compact(rows)))


def run(case, arm, invoke):
    calls = []

    def call(stage, msgs):
        result = invoke(f"r1-{case}-{arm}-{stage}", msgs)
        calls.append(result)
        return result
    execute(case, arm, call)
    return {"case": case, "arm": arm, "calls": calls}


def field_scores(cap, key):
    if cap is None or cap["error"]:
        return ["absent" if cap is None else "transport"] * len(FIELDS)
    try:
        obj = json.loads(cap["answer"])
    except (TypeError, ValueError):
        obj = None
    if not isinstance(obj, dict) or set(obj) != set(FIELDS):
        return ["wrong"] * len(FIELDS)
    return ["pass" if obj[k] == want else "abstain" if obj[k] == "UNKNOWN" else "wrong"
            for k, want in zip(FIELDS, key)]


def replay(rows):
    if [(r["case"], r["arm"]) for r in rows] != schedule():
        raise ValueError("Incomplete or reordered R1 grid")
    matrix = {}
    for row in rows:
        case, arm = row["case"], row["arm"]
        caps = iter(row["calls"])
        stages = {}

        def verify(stage, msgs):
            cap = next(caps)
            handoff.verify_call(cap, f"r1-{case}-{arm}-{stage}", msgs)
            stages[stage] = cap
            return cap
        execute(case, arm, verify)
        if next(caps, None) is not None:
            raise ValueError("Unexpected additional attempt")
        for stage in (["closed", "resolved"] if arm == "anchors" else ["closed"]):
            name = arm + ("+source" if stage == "resolved" else "")
            matrix.setdefault(name, {})[case] = dict(zip(FIELDS, field_scores(stages.get(stage), KEY[case])))
    return matrix


if __name__ == "__main__":
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("command", choices=["collect", "replay"])
    cli.add_argument("archive", type=Path)
    args = cli.parse_args()
    if args.command == "collect":
        handoff.collect(args.archive, schedule(), run, "mcl-r1")
    else:
        print(json.dumps(replay(handoff.read(args.archive)), indent=2))
