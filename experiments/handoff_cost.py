"""Report reference text footprints and observed stage usage for H1."""
import argparse
from collections import Counter
import json
from pathlib import Path

import handoff
import handoff_design as design


def text_size(encoder, cap):
    return sum(len(encoder.encode(m["content"])) for m in cap["messages"])


def usage(caps):
    u = Counter()
    for c in caps:
        vals = c["usage"]
        if not vals:
            u["missing_usage"] += 1
        else:
            u["uncached"] += vals["input_tokens"] - vals.get("cached_input_tokens", 0)
            u["cached"] += vals.get("cached_input_tokens", 0)
            u["output"] += vals["output_tokens"]
        u["calls"] += 1
        u["seconds"] += c["seconds"]
    return {k: round(u[k], 3) for k in ("calls", "missing_usage", "uncached", "cached", "output", "seconds")}


def summarize(rows, encoder):
    scores = handoff.replay(rows)
    out = {}
    for arm in design.ARMS:
        subset = [r for r in rows if r["arm"] == arm]
        caps = [c for r in subset for c in r["calls"]]
        receivers = [c for c in caps if c["id"].endswith("-receive")]
        senders = [c for c in caps if c["id"].endswith("-send")]
        usable = sum(scores[r["case"] + "/" + arm] for r in subset)
        all_usage = usage(caps)
        costs = {k: all_usage[k] / usable if usable and not all_usage["missing_usage"] else None
                 for k in ("uncached", "cached", "output")}
        out[arm] = {
            "scheduled": len(subset), "usable": usable,
            "contrasts": sum(scores["base/" + arm] and scores[case + "/" + arm]
                             for case in design.CASES if case != "base"),
            "receiver_L0_L1": sum(text_size(encoder, c) for c in receivers),
            "receiver_L1": sum(len(encoder.encode(c["messages"][1]["content"])) for c in receivers),
            "sender": usage(senders), "receiver": usage(receivers), "total": all_usage,
            "tokens_per_usable": costs,
        }
    return out


if __name__ == "__main__":
    import tiktoken
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("archive", type=Path)
    args = parser.parse_args()
    print(json.dumps(summarize(handoff.read(args.archive), tiktoken.get_encoding("o200k_base")), indent=2))
