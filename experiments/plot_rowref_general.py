"""Reproduce S45 cross-domain results from first-attempt archives."""

import matplotlib.pyplot as plt

from rowref_general_trial import ROOT, replay


def main():
    arms = ("full", "id")
    colors = {"qwen35": "#216579", "gemma4": "#a05636"}
    fig, axes = plt.subplots(1, 2, figsize=(9.0, 3.4))
    for model, label, offset in (("qwen35", "Qwen3.5-4B", -0.18),
                                 ("gemma4", "Gemma-4-E2B", 0.18)):
        cells = replay(model, ROOT / "results" / f"s45-{model}.jsonl")["by_arm"]
        for ax, metric in zip(axes, ("exact", "tokens")):
            values = [cells[arm]["exact"] if metric == "exact"
                      else cells[arm]["input"] + cells[arm]["output"] for arm in arms]
            bars = ax.bar([i + offset for i in range(2)], values, width=0.34,
                          color=colors[model], label=label)
            ax.bar_label(bars, padding=2, fontsize=9, fmt="%d")
    axes[0].set_title("Correct answers out of 40")
    axes[0].set_ylim(0, 40)
    axes[1].set_title("Input + output tokens per 40 calls")
    axes[1].set_ylim(0, 14000)
    for ax in axes:
        ax.set_xticks(range(2), ["Full JSON", "Record ID"])
        ax.spines[["top", "right"]].set_visible(False)
        ax.grid(axis="y", alpha=0.16)
        ax.set_axisbelow(True)
    fig.legend(*axes[0].get_legend_handles_labels(), loc="lower center", ncol=2, frameon=False)
    fig.tight_layout(rect=(0, 0.12, 1, 1))
    fig.savefig(ROOT / "docs/figures/rowref-general.png", dpi=160)
    plt.close(fig)


if __name__ == "__main__":
    main()
