"""Reproduce the S43 per-problem prompt counts from the two model archives."""

import matplotlib.pyplot as plt
from matplotlib.colors import ListedColormap, BoundaryNorm

from known_answer import CASES, ORDERS, ROOT, replay


def main():
    cases = [(c["family"], s) for c in CASES for s in (0, 1)]
    colors = ListedColormap(["#e0efe7", "#a4c4d2", "#7796b5", "#f0d7ce"])
    norm = BoundaryNorm([0.5, 1.5, 2.5, 3.5, 4.5], colors.N)
    fig, axes = plt.subplots(1, 2, figsize=(9.4, 4.8), sharey=True)
    for ax, profile, name in zip(axes, ("qwen35", "gemma4"), ("Qwen3.5-4B", "Gemma-4-E2B-it")):
        rows = replay(profile, ROOT / "results" / f"s43-{profile}.jsonl")["episodes"]
        counts = {(r["order"], r["family"], r["side"]): r["first_exact"] for r in rows}
        matrix = [[counts[order, family, side] or 4 for family, side in cases] for order in ORDERS]
        ax.imshow(matrix, cmap=colors, norm=norm, aspect="auto")
        ax.set_title(name)
        ax.set_xticks(range(len(cases)), [f"{family}\n{'B' if side else 'A'}" for family, side in cases])
        ax.set_yticks(range(len(ORDERS)), ["English", *ORDERS[1:]])
        for i, line in enumerate(matrix):
            for j, value in enumerate(line):
                ax.text(j, i, str(value) if value <= 3 else "×", ha="center", va="center")
        ax.tick_params(length=0)
        ax.spines[:].set_visible(False)
    fig.suptitle("Prompts to the first exact answer", fontsize=16)
    fig.text(0.5, 0.02, "1–3 = first exact submission    × = unsolved after 3 prompts"
             "    A/B = one changed input fact", ha="center")
    fig.tight_layout(rect=(0, 0.065, 1, 0.95))
    fig.savefig(ROOT / "docs/figures/known-answer-prompts.png", dpi=160)
    plt.close(fig)


if __name__ == "__main__":
    main()
