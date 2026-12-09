"""Reproduce the R1 matrix, cost accounting and journal figure."""
import argparse
from collections import Counter
import json
from pathlib import Path

import handoff
from handoff_cost import usage, text_size
import representation_matrix as trial


def report(rows, tokenizer):
    scored = trial.replay(rows)
    all_calls = [c for row in rows for c in row["calls"]]
    if len({c["id"] for c in all_calls}) != len(all_calls):
        raise ValueError("Nonunique physical captures")
    matrix = {}
    for arm, cases in scored.items():
        resolved = arm == "anchors+source"
        data_arm = "anchors" if resolved else arm
        read_stage = "-resolved" if resolved else "-closed"
        calls = [c for row in rows if row["arm"] == data_arm for c in row["calls"]
                 if c["id"].endswith(("-send", read_stage))]
        readers = [c for c in calls if c["id"].endswith(read_stage)]
        matrix[arm] = {
            "encoder": "host copy" if arm == "full" else "gpt-6-luna/xhigh",
            "decoder": "gpt-6-luna/xhigh",
            "access": "referenced entries" if resolved else "supplied packet",
            "per_question": {q: dict(Counter(cell[q] for cell in cases.values())) for q in trial.FIELDS},
            "complete": sum(all(s == "pass" for s in cell.values()) for cell in cases.values()),
            "scheduled_histories": len(cases),
            "fetched_entries": sum(len(json.loads(c["messages"][1]["content"])) for c in readers) if resolved else 0,
            "receiver_input_text_tokens": sum(text_size(tokenizer, c) for c in readers),
            "total_input_text_tokens": sum(text_size(tokenizer, c) for c in calls),
            "sender_usage": usage([c for c in calls if c["id"].endswith("-send")]),
            "receiver_usage": usage(readers),
            "usage": usage(calls),
        }
    return {"physical": usage(all_calls), "matrix": matrix}


def plot(matrix, output):
    import matplotlib.pyplot as plt
    arms = ["full", "summary", "object", "relations", "anchors", "anchors+source", "thread", "hybrid"]
    values = [[matrix[a]["per_question"][q].get("pass", 0) for q in trial.FIELDS] for a in arms]
    fig, ax = plt.subplots(figsize=(7.8, 4.7), layout="constrained")
    ax.imshow(values, cmap="Blues", vmin=0, vmax=2, aspect="auto")
    for y, row in enumerate(values):
        for x, val in enumerate(row):
            counts = matrix[arms[y]]["per_question"][trial.FIELDS[x]]
            label = f"{val}/2" + (" · UNKNOWN" if counts.get("abstain") == 2 else "")
            ax.text(x, y, label, ha="center", va="center", color="white" if val == 2 else "#172F3A")
    ax.set_xticks(range(4), ["Current time", "Actor", "Source ID", "Event sequence"])
    ax.set_yticks(range(len(arms)), arms)
    ax.set_title("R1 · Correct first answers on two paired histories")
    fig.savefig(output, dpi=160)
    plt.close(fig)


if __name__ == "__main__":
    import tiktoken
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("archive", type=Path)
    cli.add_argument("--plot", type=Path)
    cli.add_argument("--output", type=Path, help="Write the JSON matrix to a file instead of stdout")
    args = cli.parse_args()
    result = report(handoff.read(args.archive), tiktoken.get_encoding("o200k_base"))
    if args.plot:
        plot(result["matrix"], args.plot)
    payload = json.dumps(result, indent=2, ensure_ascii=True)
    if args.output:
        args.output.write_text(payload + "\n", encoding="utf-8", newline="\n")
    else:
        print(payload)
