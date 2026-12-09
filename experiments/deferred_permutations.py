"""S5 real packet construction across all six field layouts and new print records."""

import argparse
from itertools import permutations
import json
from pathlib import Path
import random

import handoff
from handoff_design import messages
import permutation_trial as prior

LAYOUTS = tuple(permutations(("id", "status", "copies")))
QUERIES = {
    "count": ("copies", "the last APPROVED row"),
    "support": ("id", "the last APPROVED row"),
    "latest": ("id", "the last row"),
}
KEYS = {
    "base": (40, "N8", "D6"),
    "twin": (0, "J4", "D6"),
    "empty": (None, None, "D6"),
    "reorder": (0, "J4", "J4"),
}
SENDERS = handoff.ROOT / "results/s5-senders.jsonl"
READERS = handoff.ROOT / "results/s5-readers.jsonl"


def sources():
    def row(ident, job, status, copies, press):
        return dict(id=ident, job=job, status=status, copies=copies, press=press)

    j = row("J4", "P17", "APPROVED", 0, "East")
    s = row("S1", "P17", "PENDING", 90, "West")
    n = row("N8", "P17", "APPROVED", 40, "East")
    d = row("D6", "P17", "PENDING", 7, "North")
    x = row("X2", "P71", "APPROVED", 999, "North")
    y = row("Y5", "P1", "APPROVED", 12, "West")
    base = [y, j, s, x, n, d]
    return {
        "base": base,
        "twin": [y, j, s, x, {**n, "status": "PENDING"}, d],
        "empty": [{**r, "status": "PENDING"} if r["job"] == "P17" else r for r in base],
        "reorder": [y, d, s, x, n, j],
    }


def packet(case, layout):
    return [[row[k] for k in layout] for row in sources()[case] if row["job"] == "P17"]


def writer_id(case, idx):
    return f"s5-{case}-{idx}-send"


def sender_grid():
    out = []
    for case in ("base", "twin"):
        for idx, layout in enumerate(LAYOUTS):
            sys_text = (
                "Make a packet for readers who may ask for approved copies, the approval source, "
                "or the latest entry. Copy every P17 row in source order as ["
                + ",".join(layout)
                + "]. Preserve original values and types. Return only the JSON array of those arrays."
            )
            out.append(
                dict(
                    id=writer_id(case, idx),
                    case=case,
                    layout=idx,
                    messages=messages(sys_text, prior.compact(sources()[case])),
                )
            )
    random.Random(9351).shuffle(out)
    return out


def verify_senders(caps):
    expected = {r["id"]: r for r in sender_grid()}
    seen = {}
    for c in caps:
        if c["id"] in seen or c["id"] not in expected:
            raise ValueError(f"Unknown or duplicate S5 sender {c['id']}")
        handoff.verify_call(c, c["id"], expected[c["id"]]["messages"])
        seen[c["id"]] = c
    return seen


def reader_grid(senders):
    seen = verify_senders(senders)
    out = []

    def add(case, query, mode, idx, schema, body, data):
        out.append(
            dict(
                id=f"s5-{case}-{query}-{mode}-{idx}",
                case=case,
                query=query,
                mode=mode,
                layout=idx,
                key=KEYS[case][list(QUERIES).index(query)],
                messages=messages("\n".join(filter(None, (schema, body))), data),
            )
        )

    for case, rows in sources().items():
        for query, (field, selection) in QUERIES.items():

            def body(output):
                return (
                    f"Among P17 rows return the {field} of {selection} by array position as {output}. "
                    "If none, return null."
                )

            for mode, output in (("plain", "JSON"), ("scalar", "a JSON scalar")):
                add(case, query, mode, "full", "", body(output), prior.compact(rows))
            if case not in ("base", "twin"):
                continue
            for idx, layout in enumerate(LAYOUTS):
                schema = "All rows are P17. Each array is [" + ",".join(layout) + "]."
                add(
                    case,
                    query,
                    "host",
                    idx,
                    schema,
                    body("a JSON scalar"),
                    prior.compact(packet(case, layout)),
                )
                sent = seen.get(writer_id(case, idx))
                if sent and not sent["error"]:
                    add(case, query, "model", idx, schema, body("a JSON scalar"), sent["answer"])
    random.Random(9352).shuffle(out)
    return out


def replay(senders, readers):
    expected = {r["id"]: r for r in reader_grid(senders)}
    seen = set()
    scored = []
    for c in readers:
        if c["id"] not in expected or c["id"] in seen:
            raise ValueError(f"Unknown or duplicate S5 reader {c['id']}")
        seen.add(c["id"])
        r = expected[c["id"]]
        handoff.verify_call(c, c["id"], r["messages"])
        scored.append((r, c, prior.grade(c, r["key"])))
    return scored


if __name__ == "__main__":
    from collections import Counter

    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("command", choices=["send", "read", "replay"])
    args = cli.parse_args()
    if args.command == "send":
        prior.collect("send", SENDERS, assignments=sender_grid(), series="mcl-s5")
    elif args.command == "read":
        prior.collect("read", READERS, assignments=reader_grid(handoff.read(SENDERS)), series="mcl-s5")
    else:
        print(
            Counter(
                (r["mode"], score) for r, _, score in replay(handoff.read(SENDERS), handoff.read(READERS))
            )
        )
