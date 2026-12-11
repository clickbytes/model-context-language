"""Reproduce the S44 cost and accuracy comparison from all archived calls."""

import matplotlib.pyplot as plt

from rowref_trial import ROOT, replay


def main():
    fig, (quality, cost) = plt.subplots(1, 2, figsize=(9.0, 3.3))
    for model, label, delta, color in (("qwen35", "Qwen3.5-4B", -0.18, "#216579"),
                                       ("gemma4", "Gemma-4-E2B", 0.18, "#a05636")):
        cells = replay(model, ROOT / "results" / f"s44-{model}.jsonl")
        cells.update(replay(model, ROOT / "results" / f"s44-id-{model}.jsonl", True))
        ordered = [cells[name] for name in ("full", "index", "id")]
        positions = [i + delta for i in range(3)]
        for ax, values in ((quality, [c["exact"] for c in ordered]),
                           (cost, [c["input"] + c["output"] for c in ordered])):
            bars = ax.bar(positions, values, width=0.34, color=color, label=label)
            ax.bar_label(bars, padding=2, fontsize=9)
    quality.set_title("Correct selections out of 10")
    quality.set_ylim(0, 10)
    cost.set_title("Input + output tokens per 10 calls")
    cost.set_ylim(0, 2350)
    for ax in (quality, cost):
        ax.set_xticks(range(3), ["Full JSON", "Row index", "Train ID"])
        ax.spines[["top", "right"]].set_visible(False)
        ax.grid(axis="y", alpha=0.16)
        ax.set_axisbelow(True)
    fig.legend(*quality.get_legend_handles_labels(), loc="lower center", ncol=2, frameon=False)
    fig.tight_layout(rect=(0, 0.11, 1, 1))
    fig.savefig(ROOT / "docs/figures/rowref.png", dpi=160)
    plt.close(fig)


if __name__ == "__main__":
    main()
