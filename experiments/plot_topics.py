"""Rebuild the S42 reader comparison from the first attempts."""

import matplotlib.pyplot as plt
from matplotlib.ticker import MultipleLocator

from topic_reader import ROOT, replay


def main():
    fig, axes = plt.subplots(1, 2, figsize=(9.0, 3.9), sharey=True)
    colors = ("#16546a", "#b74723")
    for ax, profile, name in zip(axes, ("qwen35", "gemma4"), ("Qwen3.5-4B", "Gemma-4-E2B-it")):
        cells = replay(profile, ROOT / "results" / f"s42-{profile}.jsonl")
        for offset, arm, color, label in zip(
            (-0.18, 0.18), ("ids", "key"), colors, ("Event IDs", "Topic key")
        ):
            cell = cells[arm]
            counts = [len(cell["known"]), len(cell["new"]), cell["pairs"]]
            bars = ax.bar([i + offset for i in range(3)], counts, width=0.33, color=color, label=label)
            ax.bar_label(bars, padding=3, fontsize=11)
        ax.set_title(name)
        ax.set_xticks(range(3), ["Known", "New", "Both"])
        ax.set_ylim(0, 9.2)
        ax.yaxis.set_major_locator(MultipleLocator(2))
        ax.spines[["top", "right"]].set_visible(False)
        ax.grid(axis="y", alpha=0.17)
        ax.set_axisbelow(True)
    axes[0].set_ylabel("Correct families (out of 8)")
    fig.suptitle("Can the model use a correct topic map?", fontsize=16, y=0.98)
    fig.legend(*axes[0].get_legend_handles_labels(), loc="lower center", ncol=2, frameon=False)
    fig.tight_layout(rect=(0, 0.08, 1, 0.94))
    fig.savefig(ROOT / "docs/figures/topic-reader.png", dpi=160)
    plt.close(fig)


if __name__ == "__main__":
    main()
