"""Offline reproduction of handoff outcomes, call attribution and receiver costs."""
import argparse
import json
from pathlib import Path

import handoff
import handoff_cost as costs
import handoff_design as first
import handoff_dialect as dialect
import handoff_dialect_live as dialect_live
import handoff_encoder as enc
import handoff_followup as follow
import handoff_host_codec as codec
import handoff_ids as ids
import handoff_labels as labels
import handoff_lookup as lookup
import handoff_transfer as transfer
import handoff_two_queries as two

SERIES = ("h1", "h1b", "h1c", "h2c", "h2d", "h3", "h4-design", "h4-live", "h5", "h7")


def two_reader_cost(rows, scores, tokenizer, arms=first.ARMS):
    result = {}
    for arm in arms:
        subset = [r for r in rows if r["arm"] == arm]
        calls = [c for r in subset for c in r["calls"]]
        send = [c for c in calls if c["id"].endswith("-send")]
        recv = [c for c in calls if not c["id"].endswith("-send")]
        usable = sum(scores[r["case"] + "/" + arm]["both"] for r in subset)
        total = costs.usage(calls)
        result[arm] = {
            "usable_two_reader_jobs": usable,
            "sender_L0_L1": sum(costs.text_size(tokenizer, c) for c in send),
            "receiver_L0_L1": sum(costs.text_size(tokenizer, c) for c in recv),
            "receiver_L1": sum(len(tokenizer.encode(c["messages"][1]["content"])) for c in recv),
            "sender": costs.usage(send), "receiver": costs.usage(recv), "total": total,
            "per_usable": {k: total[k] / usable if usable and not total["missing_usage"] else None
                           for k in ("uncached", "cached", "output")},
        }
    return result


def normalized_counts(rows, keys, stages):
    result = {a: [0, 0] for a in first.ARMS}
    for r in rows:
        for c in r["calls"]:
            if c["id"].rsplit("-", 1)[1] in stages:
                result[r["arm"]][1] += 1
                result[r["arm"]][0] += not c["error"] and enc.normalized(c["answer"], keys[r["case"]])
    return result


def report(directory, tokenizer):
    archives = {s: handoff.read(directory / (s + "-first-attempts.jsonl")) for s in SERIES}
    a, b, c, probe, cue, job, designers, live, source, domains = [archives[s] for s in SERIES]
    h1 = costs.summarize(a, tokenizer)
    h1b = ids.replay(b)
    h1c = enc.replay(c, b)
    saved = follow.base_senders(b, "h2c", c)
    h2 = follow.replay(probe, saved, "h2c", follow.H1B_TWIN, follow.H1B_KEYS)
    h2d = labels.replay(cue, labels.sources(probe))
    h3 = two.replay(job)
    design = dialect.select(designers, tokenizer)
    spec = design["spec"]
    h4 = dialect_live.replay(live, spec)
    chosen, _, parent = lookup.selected(designers, live, tokenizer)
    h5 = lookup.replay(source, chosen, spec, parent)
    h6 = codec.replay(live, spec, tokenizer)
    h7 = transfer.replay(domains, spec)
    physical = {s: [cap for row in rows for cap in row["calls"]] for s, rows in archives.items()}
    all_caps = [cap for chunk in physical.values() for cap in chunk]
    if len({c["id"] for c in all_caps}) != len(all_caps):
        raise ValueError("A physical call was counted twice")
    by_id = {cap["id"]: cap for cap in all_caps}
    route_cost = {}
    coverage = {}
    for r in source:
        case = r["case"]
        enc_cap = parent if case == "base" else by_id["h5-twin-send"]
        encoder_input = costs.text_size(tokenizer, enc_cap)
        covered_full = costs.text_size(tokenizer, by_id[f"h5-{case}-R24-full"])
        covered_compact = costs.text_size(tokenizer, by_id[f"h5-{case}-R24-compact"])
        saving = covered_full - covered_compact
        coverage[case] = {"encoder_input": encoder_input, "saving_per_covered_read": saving,
                          "extra_compact_input_per_uncovered_reactive_read":
                              costs.text_size(tokenizer, by_id[f"h5-{case}-R42-compact"]),
                          "minimum_covered_reads_for_strict_text_saving": encoder_input // saving + 1 if saving > 0 else None}
    for name in ("full", "packet_only", "reactive", "schema"):
        encoders = [] if name == "full" else [parent, by_id["h5-twin-send"]]
        readers = [by_id[i] for cell in h5.values() for i in cell["routes"][name]["calls"]]
        route_cost[name] = {"correct": sum(cell["routes"][name]["correct"] for cell in h5.values()),
                            "reader_calls": len(readers), "logical": costs.usage(encoders + readers),
                            "encoder_L0_L1": sum(costs.text_size(tokenizer, cap) for cap in encoders),
                            "reader_L0_L1": sum(costs.text_size(tokenizer, cap) for cap in readers)}
    transfer_cost = {}
    for arm in transfer.ARMS:
        readers = [cap for cap in physical["h7"] if "-" + arm + "-" in cap["id"]]
        extractors = [cap for cap in physical["h7"] if cap["id"].endswith("-source")]
        transfer_cost[arm] = {"usable": sum(v["source"] and v[arm + "/dispatch"] and v[arm + "/proposal"]
                                            for v in h7.values()),
                              "logical": costs.usage(extractors + readers),
                              "receiver_L0_L1": sum(costs.text_size(tokenizer, cap) for cap in readers)}
    return {
        "physical": {s: costs.usage(caps) for s, caps in physical.items()},
        "total": costs.usage(all_caps),
        "H1": h1, "H1_normalized": normalized_counts(a, first.KEY, {"receive"}),
        "H1b_exact": h1b, "H1b_normalized": normalized_counts(b, ids.KEYS, {"original", "ids"}),
        "H1c_exact": h1c, "H2c": h2, "H2d": h2d, "H3": h3,
        "H3_accounting": two_reader_cost(job, h3, tokenizer),
        "H4_design": design, "H4": h4, "H4_accounting": two_reader_cost(live, h4, tokenizer, dialect_live.ARMS),
        "H5": h5, "H5_accounting": route_cost, "H5_break_even": coverage,
        "H6": h6, "H7": h7, "H7_accounting": transfer_cost,
    }


if __name__ == "__main__":
    import tiktoken
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("--results", type=Path, default=handoff.ROOT / "results")
    cli.add_argument("--section", help="print a single report key, e.g. H3_accounting or total")
    args = cli.parse_args()
    output = report(args.results, tiktoken.get_encoding("o200k_base"))
    print(json.dumps(output[args.section] if args.section else output, indent=2))
