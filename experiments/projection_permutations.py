"""Exhaustively search ordered field subsets, then evaluate the frozen choices."""
from collections import defaultdict
from itertools import combinations, permutations, product
import json
import random

import expanded_matrices as design

FIELDS = ("id", "action", "time", "actor")
QUESTIONS = {
    "time": "Return the time of the last CONFIRMED row.",
    "actor": "Return the actor of the last CONFIRMED row.",
    "latest_id": "Return the id of the last row.",
    "support_id": "Return the id of the last CONFIRMED row.",
    "sequence": "Return all action labels in source order.",
}


def system(fields, query):
    return ("AX rows [" + ",".join(fields) + "] in source order. " + QUESTIONS[query] +
            " Return JSON, or null if unsupported.")


def key(rows):
    confirmed = [r for r in rows if r["action"] == "CONFIRMED"]
    curr = confirmed[-1] if confirmed else {}
    return (curr.get("time"), curr.get("actor"), rows[-1]["id"], curr.get("id"),
            tuple(r["action"] for r in rows))


def development():
    return [[r for r in rows if r["entity"] == "AX"] for rows in design.histories()]


def reserved():
    # Two events in development; here all three actors, values, statuses and IDs vary independently.
    result = []
    sample = []
    rng = random.Random(9018)
    for order in permutations(range(3)):
        for statuses in product(("CONFIRMED", "PROPOSED"), repeat=3):
            picks = set(rng.sample(range(512), 2))
            for idx, bits in enumerate(product(range(2), repeat=9)):
                rows = [design.event((("A1", "T9"), ("B4", "U8"), ("C6", "M2"))[i][bits[i]],
                                     "AX", statuses[i], ("Rae", "Eli")[bits[i+3]],
                                     ("15:40", "07:10")[bits[i+6]]) for i in order]
                result.append(rows)
                if idx in picks:
                    sample.append(rows)
    return result, sample


def confidence_counts(worlds, labels, fields):
    buckets = defaultdict(list)
    for rows, label in zip(worlds, labels, strict=True):
        packet = tuple(tuple(r[k] for k in fields) for r in rows)
        buckets[packet].append(label)
    counts = dict.fromkeys(QUESTIONS, 0)
    for values in buckets.values():
        for q, column in zip(QUESTIONS, zip(*values, strict=True), strict=True):
            if len(set(column)) == 1:
                counts[q] += len(values)
    return counts


def coverage(worlds):
    labels = [key(rows) for rows in worlds]
    return {subset: confidence_counts(worlds, labels, subset)
            for size in range(len(FIELDS)+1) for subset in combinations(FIELDS, size)}


def input_size(encoder, worlds, fields):
    packets = [json.dumps(design.project(rows, *fields), separators=(",", ":")) for rows in worlds]
    return sum(len(encoder.encode(packet)) for packet in packets)


def report(encoder):
    dev = development()
    test, sample = reserved()
    train_counts = coverage(dev)
    choices = {}
    candidates = []
    for subset, counts in train_counts.items():
        for fields in permutations(subset):
            n = input_size(encoder, dev, fields)
            costs = {q: n+len(dev)*len(encoder.encode(system(fields, q))) for q in QUESTIONS}
            candidates.append({"fields": fields, "dev_determined": counts, "dev_input": costs})
            for q in QUESTIONS:
                if counts[q] != len(dev):
                    continue
                score = (costs[q], len(fields), fields)
                if q not in choices or score < choices[q]:
                    choices[q] = score
    test_counts = coverage(test)
    for item in candidates:
        subset = tuple(k for k in FIELDS if k in item["fields"])
        item["reserved_determined"] = test_counts[subset]
    winners = {}
    for q, (dev_tokens, _, fields) in choices.items():
        subset = tuple(k for k in FIELDS if k in fields)
        winners[q] = {
            "fields": fields, "development_input_mean": dev_tokens/len(dev),
            "reserved_determined": test_counts[subset][q],
            "reserved_input_mean_sample": input_size(encoder, sample, fields)/len(sample)
                + len(encoder.encode(system(fields, q))),
        }
    return {"development_histories": len(dev), "reserved_histories": len(test),
            "reserved_cost_sample": len(sample), "ordered_candidates": len(candidates),
            "winners": winners, "candidates": candidates}


if __name__ == "__main__":
    import argparse
    from pathlib import Path
    import tiktoken
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("output", type=Path)
    args = cli.parse_args()
    args.output.write_text(json.dumps(report(tiktoken.get_encoding("o200k_base")), indent=2)+"\n",
                           encoding="utf-8", newline="\n")
