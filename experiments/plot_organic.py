"""Reproduce the organic-search figures from the audited aggregate."""

import json
from pathlib import Path

import matplotlib.pyplot as plt
from matplotlib.colors import LinearSegmentedColormap
import numpy as np


ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "docs" / "figures"
PROFILES = {
    "qwen": "Qwen2.5 0.5B",
    "gemma": "Gemma 3 1B",
    "qwen35": "Qwen3.5 4B",
    "gemma4": "Gemma 4 E2B",
}
FORMS = ("base", "steps", "mix-44974ac40619", "mix-aa62a589ecbe")
INK, TEAL, ORANGE = "#163943", "#10786f", "#a74022"
MAP = LinearSegmentedColormap.from_list("evidence", ["#f3f5ef", "#9ed1c0", "#086960"])


def heat(ax, grid, columns, rows, maximum):
    a = np.array(grid, dtype=float)
    colors = MAP.copy()
    colors.set_bad("#e6e5e0")
    ax.imshow(a, cmap=colors, vmin=0, vmax=maximum, aspect="auto")
    ax.set_xticks(range(len(columns)), columns, fontsize=9)
    ax.set_yticks(range(len(rows)), rows, fontsize=9)
    ax.tick_params(length=0, pad=6)
    ax.spines[:].set_visible(False)
    for (i, j), value in np.ndenumerate(a):
        ax.text(
            j,
            i,
            "—" if np.isnan(value) else str(int(value)),
            ha="center",
            va="center",
            weight="bold",
            color="white" if value > maximum * 0.68 else INK,
            fontsize=12,
        )


def output(fig, filename):
    fig.savefig(
        OUT / filename,
        dpi=155,
        facecolor="#ffffff",
        metadata={"Software": "matplotlib 3.10.8"},
    )
    plt.close(fig)


def transfer(s):
    cells = {
        (r["profile"], r["candidate"]): r["exact"]
        for r in s["s30_s34"]
        if r["split"] == "transfer"
    }
    fig, (left, right) = plt.subplots(
        1, 2, figsize=(11.1, 4.25), width_ratios=[1.55, 1], layout="constrained"
    )
    fig.suptitle(
        "How far does a selected instruction travel?",
        weight="bold",
        fontsize=17,
        color=INK,
    )
    heat(
        left,
        [[cells[p, f] for f in FORMS] for p in PROFILES],
        [
            "Full\nEnglish",
            "Numbered\nsteps",
            "Steps + text\nopening",
            "Flat JSON\n+ lines",
        ],
        list(PROFILES.values()),
        32,
    )
    left.set_title(
        "Exact episodes across four frozen designs\n32 fresh cases per cell",
        loc="left",
        fontsize=11,
        pad=10,
    )
    for name, label, color, marker in (
        ("base", "Full English", ORANGE, "s"),
        ("steps", "Numbered steps", TEAL, "o"),
    ):
        rows = sorted(
            (
                r
                for r in s["transfer_by_depth"]
                if r["profile"] == "qwen35" and r["candidate"] == name
            ),
            key=lambda x: x["depth"],
        )
        right.plot(
            range(4),
            [r["exact"] for r in rows],
            marker=marker,
            markersize=7,
            lw=2.3,
            label=label,
            color=color,
            clip_on=False,
        )
    right.set_title(
        "Qwen3.5 4B across read depths\n8 fresh cases per point",
        loc="left",
        fontsize=11,
        pad=10,
    )
    right.set_xticks(range(4), [1, 2, 4, 8])
    right.set_xlabel("Dependent reads required")
    right.set_ylabel("Exact episodes")
    right.set_ylim(-0.3, 8.5)
    right.set_yticks((0, 2, 4, 6, 8))
    right.grid(axis="y", alpha=0.2)
    right.spines[["top", "right"]].set_visible(False)
    right.legend(loc="upper left", frameon=False, fontsize=9)
    output(fig, "organic-transfer.png")


def threads(s):
    cells = {
        (r["profile"], r["traversal"], r["ending"], r["memory"]): r
        for r in s["threads_terminal"]
        if r["study"] == "s35"
    }
    choices = (
        ("prose", "prose"),
        ("loop", "prose"),
        ("prose", "formula"),
        ("loop", "formula"),
    )
    fig, axes = plt.subplots(1, 2, figsize=(10.7, 4.1), layout="constrained")
    fig.suptitle(
        "What survives when two evidence threads have to meet?",
        weight="bold",
        fontsize=16,
        color=INK,
    )
    for ax, memory in zip(axes, (False, True)):
        heat(
            ax,
            [[cells[(p, a, b, memory)]["exact"] for a, b in choices] for p in PROFILES],
            ["Both\nprose", "Loop +\nprose", "Prose +\nformula", "Loop +\nformula"],
            list(PROFILES.values()),
            16,
        )
        ax.set_title(
            ("Current record" if not memory else "Current record + public ledger")
            + "\nExact joint answers out of 16 per cell",
            loc="left",
            fontsize=11,
            pad=10,
        )
    output(fig, "organic-threads.png")


def stopping(s):
    variants = [(False, False), (True, False), (False, True), (True, True)]
    labels = [
        "Numbered\nsteps",
        "Bind fields\nto source",
        "Stop clause\nfirst",
        "Both\nchanges",
    ]
    profiles = ("qwen35", "gemma4")
    training = {
        (r["profile"], r["bound"], r["stop_first"]): r["both"]
        for r in s["threads_terminal"]
        if r["study"] == "s36" and r["foil"] == "next"
    }
    transfer = {
        (r["profile"], r["bound"], r["stop_first"]): r["switches"]
        for r in s["switch_transfer"]
    }
    fig, axes = plt.subplots(2, 1, figsize=(8.25, 5.25), layout="constrained")
    fig.suptitle(
        "Can the source decide when the reader stops?",
        weight="bold",
        fontsize=16,
        color=INK,
    )
    for ax, counts, maximum, title in (
        (
            axes[0],
            training,
            8,
            "S36  ·  Both failure counts correct with a distracting next link  /  8 pairs",
        ),
        (
            axes[1],
            transfer,
            16,
            "S37  ·  Both source-specific paths correct on fresh worlds  /  16 pairs",
        ),
    ):
        heat(
            ax,
            [[counts.get((p, a, b), np.nan) for a, b in variants] for p in profiles],
            labels,
            [PROFILES[p] for p in profiles],
            maximum,
        )
        ax.set_title(title, fontsize=10.4, loc="left", pad=6)
    axes[1].set_xlabel(
        "A dash marks a design outside the frozen transfer roster.", fontsize=9
    )
    output(fig, "organic-stopping.png")


def pointers(s):
    fig = plt.figure(figsize=(10.2, 6.7), layout="constrained")
    grid = fig.add_gridspec(2, 2, height_ratios=(1.65, 1))
    axes = [fig.add_subplot(grid[0, col]) for col in (0, 1)]
    fig.suptitle(
        "How should the agent return two pieces of evidence?",
        weight="bold",
        fontsize=16,
        color=INK,
    )
    for ax, study, profiles, joins, title in (
        (
            axes[0],
            "s38",
            ("qwen35", "gemma4"),
            ("literal", "object", "tuple"),
            "Development · 1 or 3 reads per thread",
        ),
        (
            axes[1],
            "s39",
            tuple(PROFILES),
            ("literal", "object"),
            "Transfer · 2 or 4 reads per thread",
        ),
    ):
        cells = {
            (r["profile"], r["join"]): r
            for r in s["threads_terminal"]
            if r["study"] == study and r["view"] == "rows"
        }
        labels = {
            "literal": "IDs, counts\nand sum",
            "object": "Named\nreferences",
            "tuple": "Three-slot\narray",
        }
        heat(
            ax,
            [[cells[p, j]["exact"] for j in joins] for p in profiles],
            [labels[j] for j in joins],
            [PROFILES[p] for p in profiles],
            32,
        )
        ax.set_title(
            title + "\nExact episodes out of 32 per cell",
            loc="left",
            fontsize=10.4,
            pad=9,
        )
    detail = fig.add_subplot(grid[1, :])
    strata = (("s38", 1), ("s38", 3), ("s39", 2), ("s39", 4))
    depth_cells = {
        (r["join"], r["study"], r["depth"]): r["exact"]
        for r in s["threads_terminal_by_depth"]
        if r["study"] in ("s38", "s39")
        and r["profile"] == "qwen35"
        and r["view"] == "rows"
    }
    heat(
        detail,
        [
            [depth_cells[j, study, depth] for study, depth in strata]
            for j in ("literal", "object")
        ],
        [
            "Development · 1 read\nStart is the terminal",
            "Development · 3 reads",
            "Transfer · 2 reads",
            "Transfer · 4 reads",
        ],
        ["Full answer", "Named references"],
        16,
    )
    detail.set_title(
        "Qwen3.5 4B by reads per thread  ·  Exact episodes out of 16 per cell",
        loc="left",
        fontsize=10.4,
        pad=7,
    )
    output(fig, "organic-pointers.png")


if __name__ == "__main__":
    plt.rcParams.update(
        {
            "font.family": "DejaVu Sans",
            "text.color": INK,
            "axes.labelcolor": INK,
            "xtick.color": INK,
            "ytick.color": INK,
        }
    )
    summary = json.loads(
        (ROOT / "results" / "organic-series.json").read_text(encoding="utf-8")
    )
    transfer(summary)
    threads(summary)
    stopping(summary)
    pointers(summary)
