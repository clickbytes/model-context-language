"""Replay S5 packet fidelity, reader scores and the cost of reusable handoffs."""

from collections import Counter
import json
from math import ceil

import deferred_permutations as trial
import handoff
from handoff_cost import text_size, usage


def total(caps, encoder):
    return sum(text_size(encoder, c) for c in caps)


def packet_matches(answer, expected):
    try:
        rows = json.loads(answer)
    except (ValueError, TypeError):
        return False
    # JSON serialization also distinguishes integers from booleans.
    return json.dumps(rows, ensure_ascii=True) == json.dumps(expected, ensure_ascii=True)


def wrapped_value(row, cap, grade):
    if grade != "wrong":
        return False
    value = json.loads(cap["answer"])
    name = trial.QUERIES[row["query"]][0]
    return (
        isinstance(value, dict)
        and set(value) == {name}
        and type(value[name]) is type(row["key"])
        and value[name] == row["key"]
    )


def report(senders, readers, encoder):
    seen = trial.verify_senders(senders)
    scored = trial.replay(senders, readers)
    direct = [(r, c, s) for r, c, s in scored if r["mode"] == "scalar" and r["case"] in ("base", "twin")]
    direct_caps = [c for _, c, _ in direct]
    full_input = total(direct_caps, encoder)
    control = {}
    for mode in ("plain", "scalar"):
        cells = [(r, c, s) for r, c, s in scored if r["mode"] == mode]
        control[mode] = {
            "scheduled": 12,
            "scores": dict(Counter(s for _, _, s in cells)),
            "correct_value_in_singleton": sum(wrapped_value(r, c, s) for r, c, s in cells),
            "app_input": total([c for _, c, _ in cells], encoder),
            "usage": usage([c for _, c, _ in cells]),
        }
    layouts = []
    for idx, layout in enumerate(trial.LAYOUTS):
        enc = [
            seen[trial.writer_id(case, idx)]
            for case in ("base", "twin")
            if trial.writer_id(case, idx) in seen
        ]
        fidelity = sum(
            packet_matches(seen[trial.writer_id(case, idx)]["answer"], trial.packet(case, layout))
            for case in ("base", "twin")
            if trial.writer_id(case, idx) in seen
        )
        out = {
            "fields": layout,
            "sender_fidelity": [fidelity, 2],
            "sender_input": total(enc, encoder),
            "sender_usage": usage(enc),
        }
        for mode in ("host", "model"):
            cells = [(r, c, s) for r, c, s in scored if r["mode"] == mode and r["layout"] == idx]
            calls = [c for _, c, _ in cells]
            receiver = total(calls, encoder)
            send_cost = out["sender_input"] if mode == "model" else 0
            counts = Counter(s for _, _, s in cells)
            if len(cells) < 6:
                counts["unsent"] = 6 - len(cells)
            savings = full_input / 6 - receiver / 6
            out[mode] = {
                "scheduled": 6,
                "scores": dict(counts),
                "receiver_input": receiver,
                "standalone_input": send_cost + receiver,
                "usage": usage((enc if mode == "model" else []) + calls),
                "reads_to_break_even": max(1, ceil(send_cost / 2 / savings))
                if savings > 0 and counts["correct"] == 6 and len(direct_caps) == 6
                else None,
            }
        layouts.append(out)
    return {
        "physical": usage(senders + readers),
        "direct_contract": control,
        "shared_direct": {
            "scheduled": 6,
            "scores": dict(Counter(s for _, _, s in direct)),
            "input": full_input,
            "usage": usage(direct_caps),
        },
        "by_layout": layouts,
    }


def plot(result, output):
    import matplotlib.pyplot as plt

    fig, ax = plt.subplots(figsize=(8, 4), layout="constrained")
    rows = result["by_layout"]
    for mode, offset, color in (("host", -0.17, "#247769"), ("model", 0.17, "#365c79")):
        ax.barh(
            [i + offset for i in range(len(rows))],
            [r[mode]["standalone_input"] for r in rows],
            height=0.30,
            color=color,
            label="Host projection" if mode == "host" else "Model writes packet",
        )
    ax.axvline(
        result["shared_direct"]["input"],
        color="#ac611e",
        linestyle="--",
        linewidth=2,
        label="Direct full records",
    )
    ax.set_yticks(range(len(rows)), [", ".join(r["fields"]) for r in rows])
    ax.set(
        xlabel="Application input tokens for two packets and six reads",
        title="S5 · Cost of all six column orders",
    )
    ax.invert_yaxis()
    ax.spines[:].set_visible(False)
    fig.legend(loc="outside lower center", ncol=3, frameon=False)
    fig.savefig(output, dpi=160)
    plt.close(fig)


if __name__ == "__main__":
    import argparse
    from pathlib import Path
    import tiktoken

    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("--output", type=Path)
    cli.add_argument("--plot", type=Path)
    args = cli.parse_args()
    output = report(
        handoff.read(trial.SENDERS), handoff.read(trial.READERS), tiktoken.get_encoding("o200k_base")
    )
    if args.plot:
        plot(output, args.plot)
    if args.output:
        args.output.write_text(json.dumps(output, indent=2) + "\n", encoding="utf-8", newline="\n")
    else:
        print(json.dumps(output, indent=2))
