"""Reproduce the session's matrices and figures from independent first-attempt archives."""

import argparse
import json
from pathlib import Path

import deferred_permutations as deferred
import deferred_report
import handoff
from handoff_cost import usage
import index_permutations
import permutation_report
import positional_report
import positional_transfer
import projection_permutations

ROOT = handoff.ROOT
RESULTS = ROOT / "results"


def all_reports(encoder):
    s3 = permutation_report.report(encoder)
    s4 = positional_report.report(handoff.read(RESULTS / "s4-first-attempts.jsonl"), encoder)
    senders, readers = handoff.read(deferred.SENDERS), handoff.read(deferred.READERS)
    s5 = deferred_report.report(senders, readers, encoder)
    s6 = positional_report.report(
        handoff.read(positional_transfer.ARCHIVE),
        encoder,
        assignments=positional_transfer.grid,
        replay=positional_transfer.replay,
    )
    s7 = index_permutations.report(handoff.read(index_permutations.ARCHIVE), encoder)
    files = [
        *(RESULTS / f"s3-{p}-first-attempts.jsonl" for p in "abc"),
        RESULTS / "s4-first-attempts.jsonl",
        deferred.SENDERS,
        deferred.READERS,
        positional_transfer.ARCHIVE,
        index_permutations.ARCHIVE,
    ]
    caps = [cap for file in files for cap in handoff.read(file)]
    if len(caps) != len({c["id"] for c in caps}):
        raise ValueError("Duplicate physical capture in session")
    parents = {
        (r["case"], r["query"], r["layout"], r["mode"]): (c, s)
        for r, c, s in deferred.replay(senders, readers)
    }
    same = discordant = 0
    for (case, query, layout, mode), (cap, score) in parents.items():
        if mode == "model":
            other, other_score = parents[(case, query, layout, "host")]
            if cap["messages"] == other["messages"]:
                same += 1
                discordant += score != other_score
    session = {
        "physical": usage(caps),
        "scheduled": 530,
        "s5_identical_message_pairs": same,
        "s5_discordant_identical_message_pairs": discordant,
        "profile_scores": {
            arm: {
                model: r["matrix"][arm]["scores"]
                for model, r in (("gpt-6-luna/xhigh", s4), ("gpt-5.6-luna/xhigh", s6))
            }
            for arm in s4["matrix"]
        },
    }
    return {
        "s3-permutations": s3,
        "s4-field-search": projection_permutations.report(encoder),
        "s4-positional": s4,
        "s5-deferred": s5,
        "s6-transfer": s6,
        "s7-index": s7,
        "permutation-session": session,
    }


def plot_final(s4, s6, s7, file):
    import matplotlib.pyplot as plt

    fig, axes = plt.subplots(1, 2, figsize=(11, 3.8), layout="constrained")
    arms = list(s4["matrix"])
    vals = [[d["matrix"][a]["scores"].get("correct", 0) for d in (s4, s6)] for a in arms]
    axes[0].imshow(vals, cmap="Blues", vmin=0, vmax=16, aspect="auto")
    for y, row in enumerate(vals):
        for x, v in enumerate(row):
            axes[0].text(x, y, f"{v}/16", va="center", ha="center", color="white" if v > 9 else "black")
    axes[0].set_xticks([0, 1], ["GPT-6 Luna", "GPT-5.6 Luna"])
    axes[0].set_yticks(range(4), [a.replace("_", " ") for a in arms])
    axes[0].set_title("S4 / S6 · Same inputs, strict scores")
    labels = list(s7["matrix"])
    lengths = []
    for i, arm in enumerate(labels):
        v = s7["matrix"][arm]
        avg = v["l0"] / v["usage"]["calls"] if v["usage"]["calls"] else 0
        lengths.append(avg)
        axes[1].barh(i, avg, height=0.55, color="#286c73")
        axes[1].text(avg + 0.6, i, f"{avg:.1f} · {v['scores'].get('correct', 0)}/30", va="center")
    axes[1].set_yticks(range(len(labels)), labels)
    axes[1].invert_yaxis()
    axes[1].set_xlim(0, max(lengths) * 1.44)
    axes[1].set_title("S7 · Last-row ID in six layouts")
    axes[1].set_xlabel("Mean complete instruction tokens (o200k_base)")
    for ax in axes:
        ax.spines[:].set_visible(False)
    fig.savefig(file, dpi=160)
    plt.close(fig)


def all_plots(reports, folder):
    permutation_report.plot(reports["s3-permutations"], folder / "s3-permutations.png")
    positional_report.plot(reports["s4-positional"], folder / "s4-positional.png")
    deferred_report.plot(reports["s5-deferred"], folder / "s5-deferred.png")
    plot_final(reports["s4-positional"], reports["s6-transfer"], reports["s7-index"], folder / "s6-s7.png")


if __name__ == "__main__":
    import tiktoken

    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("--results", type=Path, default=RESULTS, help="Directory for regenerated JSON evidence")
    cli.add_argument(
        "--figures", type=Path, default=ROOT / "docs/figures", help="Directory for regenerated PNGs"
    )
    args = cli.parse_args()
    reports = all_reports(tiktoken.get_encoding("o200k_base"))
    args.results.mkdir(parents=True, exist_ok=True)
    args.figures.mkdir(parents=True, exist_ok=True)
    for name, obj in reports.items():
        (args.results / (name + ".json")).write_text(
            json.dumps(obj, indent=2) + "\n", encoding="utf-8", newline="\n"
        )
    all_plots(reports, args.figures)
    print(json.dumps(reports["permutation-session"], indent=2))
