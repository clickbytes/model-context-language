"""Render the published application-input figure from the portable archives."""
from pathlib import Path

import matplotlib.pyplot as plt
from matplotlib.patches import Patch
import tiktoken

import handoff
from replay_handoffs import report


def plot(destination):
    data = report(handoff.ROOT / "results", tiktoken.get_encoding("o200k_base"))
    fig, axes = plt.subplots(1, 2, figsize=(11.8, 4.2), layout="constrained")
    colors = ("#285668", "#E0AA53", "#8BC1AD")
    for ax, section, label, rows in (
        (axes[0], "H3_accounting", "H3 · Four jobs, eight reads",
         [("history", "History"), ("summary", "Summary"), ("json", "JSON"), ("mcl", "Positional MCL")]),
        (axes[1], "H4_accounting", "H4 · Three jobs, six reads",
         [("json", "JSON"), ("english", "Labeled English"), ("dialect", "Learned labels")]),
    ):
        for index, (arm, name) in enumerate(rows):
            val = data[section][arm]
            size = 0
            pieces = (val["sender_L0_L1"], val["receiver_L0_L1"] - val["receiver_L1"], val["receiver_L1"])
            for width, color in zip(pieces, colors):
                ax.barh(index, width, left=size, color=color, height=.56)
                size += width
            ax.annotate(f"{size:,}", (size, index), xytext=(4, 0), textcoords="offset points", va="center")
        ax.set_yticks(range(len(rows)), [r[1] for r in rows])
        ax.invert_yaxis()
        ax.set_xlim(0, 1640)
        ax.set_xticks([0, 500, 1000, 1500])
        ax.set_axisbelow(True)
        ax.grid(axis="x", color="#dce4e4", linewidth=.7)
        ax.spines[:].set_visible(False)
        ax.tick_params(length=0)
        ax.set_title(label, loc="left", fontsize=13, fontweight="bold", pad=10)
        ax.set_xlabel("Application input tokens (o200k_base)")
    fig.suptitle("The encoder and the decoder count toward the handoff", fontsize=16, fontweight="bold")
    fig.legend([Patch(color=c) for c in colors], ["Encoder input", "Receiver instructions", "Receiver data"],
               loc="outside lower center", ncols=3, frameon=False)
    fig.savefig(destination, dpi=160, facecolor="white")
    plt.close(fig)


if __name__ == "__main__":
    plot(Path(__file__).resolve().parents[1] / "docs" / "figures" / "handoff-input.png")
