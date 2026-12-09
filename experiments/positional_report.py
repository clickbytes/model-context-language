"""Reproduce the live 2 × 2 S4 comparison."""

import argparse
from collections import Counter
import json
from pathlib import Path

import handoff
from handoff_cost import text_size, usage
import positional_trial as trial


def report(caps, encoder, *, assignments=trial.schedule, replay=trial.replay):
    scored = replay(caps)
    grid = assignments()
    matrix = {}
    for arm in trial.ARMS:
        rows = [r for r in grid if r["arm"] == arm]
        observed = [(r, c, s) for r, c, s in scored if r["arm"] == arm]
        marks = {r["id"]: s for r, c, s in observed}
        calls = [c for _, c, _ in observed]
        counts = Counter(marks.get(r["id"], "unsent") for r in rows)
        pairs = {}
        for r in rows:
            family = r["case"].split("-")[0]
            pairs.setdefault((family, r["field"]), []).append(r)
        supported = [r for r in rows if r["key"] is not None]
        app = sum(text_size(encoder, c) for c in calls)
        matrix[arm] = {
            "scheduled": len(rows),
            "scores": dict(counts),
            "complete_pairs": sum(
                all(marks.get(r["id"]) == "correct" for r in pair) for pair in pairs.values()
            ),
            "pair_count": len(pairs),
            "supported": [sum(marks.get(r["id"]) == "correct" for r in supported), len(supported)],
            "l0": sum(len(encoder.encode(c["messages"][0]["content"])) for c in calls),
            "app_input": app,
            "app_per_correct": app / counts["correct"] if counts["correct"] else None,
            "usage": usage(calls),
        }
    return {"physical": usage(caps), "matrix": matrix}


def plot(data, output):
    import matplotlib.pyplot as plt

    fig, ax = plt.subplots(figsize=(8, 3.2), layout="constrained")
    matrix = data["matrix"]
    for i, arm in enumerate(trial.ARMS):
        x = matrix[arm]
        n = x["usage"]["calls"]
        if not n:
            continue
        prefix, payload = x["l0"] / n, (x["app_input"] - x["l0"]) / n
        ax.barh(i, prefix, color="#234c66", label="Instruction L0" if i == 0 else None)
        ax.barh(i, payload, left=prefix, color="#62b8a4", label="Payload L1" if i == 0 else None)
        ax.text(
            prefix + payload + 2,
            i,
            f"{prefix + payload:.1f} · {x['scores'].get('correct', 0)}/{x['scheduled']}",
            va="center",
        )
    ax.set_yticks(range(4), [a.replace("_", " ") for a in trial.ARMS])
    ax.invert_yaxis()
    ax.margins(x=0.35)
    ax.spines[:].set_visible(False)
    ax.set_title("S4 · Known question on four new paired histories", loc="left")
    ax.set_xlabel("Mean application input per call (o200k_base tokens)")
    ax.legend(loc="lower right", frameon=False, fontsize=9)
    fig.savefig(output, dpi=160)
    plt.close(fig)


if __name__ == "__main__":
    import tiktoken

    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("--output", type=Path)
    cli.add_argument("--plot", type=Path)
    args = cli.parse_args()
    caps = handoff.read(handoff.ROOT / "results/s4-first-attempts.jsonl")
    result = report(caps, tiktoken.get_encoding("o200k_base"))
    if args.plot:
        plot(result, args.plot)
    if args.output:
        args.output.write_text(json.dumps(result, indent=2) + "\n", encoding="utf-8", newline="\n")
    else:
        print(json.dumps(result, indent=2))
