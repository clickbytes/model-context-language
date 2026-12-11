"""Reproduce the paired S46 rendering comparison from first attempts."""

import matplotlib.pyplot as plt
from matplotlib.ticker import MaxNLocator

from syntax_showcase import ARMS, ROOT, replay


def main():
    fig, axes = plt.subplots(2, 2, figsize=(10, 6), sharex=True)
    colors = ("#245c72", "#bc6346")
    for column, profile in enumerate(("qwen35", "gemma4")):
        for split, offset, color in zip(("development", "transfer"), (-0.18, 0.18), colors):
            cells = replay(profile, split, ROOT / "results" / f"s46-{split}-{profile}.jsonl")
            for row, metric in enumerate(("pairs", "tokens")):
                ax = axes[row, column]
                values = [cells[arm]["pairs"] if metric == "pairs"
                          else cells[arm]["input"] + cells[arm]["output"] for arm in ARMS]
                bars = ax.bar([i + offset for i in range(4)], values, width=0.34,
                              label=split.title(), color=color)
                ax.bar_label(bars, padding=2, fontsize=8)
                ax.spines[["top", "right"]].set_visible(False)
                ax.grid(axis="y", alpha=0.15)
                ax.set_axisbelow(True)
        axes[0, column].set_title("Qwen3.5-4B" if column == 0 else "Gemma-4-E2B")
        axes[0, column].set_ylim(0, 8)
        axes[0, column].yaxis.set_major_locator(MaxNLocator(integer=True))
        axes[1, column].set_ylim(0, 2350)
        axes[1, column].set_xticks(range(4), ["English", "Named", "ASCII", "Program"])
    axes[0, 0].set_ylabel("Exact pairs out of 8")
    axes[1, 0].set_ylabel("Input + output tokens / 16 calls")
    fig.legend(*axes[0, 0].get_legend_handles_labels(), loc="lower center", ncol=2, frameon=False)
    fig.tight_layout(rect=(0, 0.06, 1, 1))
    fig.savefig(ROOT / "docs/figures/syntax-showcase.png", dpi=160)
    plt.close(fig)


if __name__ == "__main__":
    main()
