"""Reproduce the figures embedded in the research log, using archived evidence."""
import matplotlib.pyplot as plt
import tiktoken

import handoff
import handoff_projection
import metaprompt_short
import plot_handoffs
import representation_report

FIGURES = handoff.ROOT / "docs" / "figures"
INK, TEAL, GOLD = "#233e52", "#247769", "#ae6617"


def axes_style(ax, grid_axis):
    ax.set_axisbelow(True)
    ax.grid(axis=grid_axis, color="#e1e7e8")
    ax.spines[:].set_visible(False)
    ax.tick_params(length=0, pad=5)


def prompt_plot(encoder):
    rows = handoff.read(handoff.ROOT / "results/m1s-first-attempts.jsonl")
    scores = metaprompt_short.replay(rows)
    fig, ax = plt.subplots(figsize=(7.8, 2.9), layout="constrained")
    for i, arm in enumerate(("original", "terse", "compact")):
        length = len(encoder.encode(metaprompt_short.ARMS[arm]))
        scheduled = sum(row["arm"] == arm for row in rows)
        ax.barh(i, length, height=.54, color=TEAL if arm == "compact" else INK)
        ax.text(length + 1, i, f"{length} tokens · {len(scores[arm])}/{scheduled} correct", va="center")
    ax.set_yticks(range(3), ["Original English", "Terse English", "Compact"])
    ax.invert_yaxis()
    ax.set_xlim(0, 94)
    ax.set_xticks(range(0, 81, 20))
    ax.set_xlabel("Complete instruction tokens (o200k_base)")
    ax.set_title("M1s · Inventory instructions on eight paired cases", loc="left")
    axes_style(ax, "x")
    fig.savefig(FIGURES / "journal-m1s.png", dpi=160)
    plt.close(fig)


def projection_plot(encoder):
    data = handoff_projection.report(encoder)
    counts = sorted(data)
    fig, ax = plt.subplots(figsize=(7.8, 3.3), layout="constrained")
    for scope, label, color, marker in (("full", "Entire JSON batch", INK, "o"),
                                        ("selected", "Selected JSON row", GOLD, "s")):
        values = [data[n]["json"][scope] for n in counts]
        ax.plot(counts, values, label=label, color=color, marker=marker, linewidth=2)
        ax.annotate(f"{values[-1]:g}", (counts[-1], values[-1]), xytext=(6, 0),
                    textcoords="offset points", va="center", color=color)
    ax.set(xlim=(.7, 9.1), ylim=(0, 250), xticks=counts, xlabel="Records in the source batch",
           ylabel="Mean input tokens (L0 + L1)")
    ax.set_title("H9 · Context for one exact-ID read", loc="left")
    ax.legend(loc="upper left", frameon=False)
    axes_style(ax, "y")
    fig.savefig(FIGURES / "journal-h9.png", dpi=160)
    plt.close(fig)


if __name__ == "__main__":
    encoder = tiktoken.get_encoding("o200k_base")
    plot_handoffs.plot(FIGURES / "handoff-input.png")
    prompt_plot(encoder)
    projection_plot(encoder)
    rows = handoff.read(handoff.ROOT / "results/r1-first-attempts.jsonl")
    representation_report.plot(representation_report.report(rows, encoder)["matrix"], FIGURES / "r1-matrix.png")
