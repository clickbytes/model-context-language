"""Reproduce the evidence-coverage grid and the measured operator reuse curves."""

import json
from pathlib import Path

import matplotlib.pyplot as plt
from matplotlib.colors import LinearSegmentedColormap
from matplotlib.ticker import PercentFormatter
import numpy as np

ROOT = Path(__file__).resolve().parents[1]


def cheapest_layout(layouts, style):
    return np.min([row["full_input_tokens"][style] for row in layouts.values()], axis=0)


def render_savings(economics):
    sizes = economics["sizes"]
    fig, axes = plt.subplots(1, 2, figsize=(10, 4), sharey=True, layout="constrained")
    for ax, (workload, title) in zip(
        axes,
        (
            ("individual-caps", "Each case has its own word limit"),
            ("verify-evidence-brief", "All cases share a source and limit"),
        ),
    ):
        layouts = economics["workloads"][workload]["layouts"]
        english = cheapest_layout(layouts, "english")
        ax.axhline(0, color="#51646b", lw=1.1, label="English baseline")
        for style, label, color, line, marker in (
            ("ascii", "ASCII", "#087970", "-", "o"),
            ("named", "Named", "#97451f", "--", "s"),
        ):
            gain = 100 * (english - cheapest_layout(layouts, style)) / english
            ax.plot(
                sizes, gain, line, lw=2, marker=marker, ms=3, color=color, label=label
            )
            # The two shared-rule endpoints are close. Keep their labels on opposite sides.
            shift = (
                (5 if style == "ascii" else -6)
                if workload == "verify-evidence-brief"
                else 0
            )
            ax.annotate(
                f"{gain[-1]:+.1f}%",
                (sizes[-1], gain[-1]),
                xytext=(4, shift),
                textcoords="offset points",
                va="center",
                fontsize=9,
                weight="bold",
                color=color,
            )
        ax.set_title(title, fontsize=12, weight="bold", loc="left")
        ax.set(xlim=(0.7, 19.7), ylim=(-72, 32), xlabel="Cases in one request")
        ax.set_xticks([1, 5, 8, 12, 16])
        ax.set_yticks([-60, -40, -20, 0, 20])
        ax.yaxis.set_major_formatter(PercentFormatter(100, decimals=0))
        ax.grid(axis="y", alpha=0.16)
        ax.spines[["top", "right"]].set_visible(False)
    axes[0].set_ylabel("Input tokens saved vs. English")
    axes[0].legend(loc="lower right", frameon=False, fontsize=9)
    fig.savefig(ROOT / "docs/figures/syntax-savings.png", dpi=160)
    plt.close(fig)


def render():
    matrix = json.loads((ROOT / "results/master-matrix.json").read_bytes())
    economics = json.loads((ROOT / "results/operator-savings.json").read_bytes())
    cells = [r for r in matrix["cells"] if r["style"] == "english"]
    routes = list(dict.fromkeys(r["route"] for r in cells))
    cols = list(dict.fromkeys((r["view"], r["task"]) for r in cells))
    scores = {(r["route"], r["view"], r["task"]): r["recoverable"] for r in cells}
    screen = set(map(tuple, matrix["screen_backgrounds"]))
    data = np.array(
        [[scores[route, view, task] for view, task in cols] for route in routes]
    )
    fig, (top, bottom) = plt.subplots(
        2,
        1,
        figsize=(10, 8.3),
        layout="constrained",
        gridspec_kw={"height_ratios": [1.12, 1]},
    )
    ink, teal, amber = "#183947", "#087b75", "#ab5929"
    cmap = LinearSegmentedColormap.from_list(
        "coverage", ["#ecf0ec", "#b3d8cd", "#145955"]
    )
    top.imshow(data, cmap=cmap, vmin=0, vmax=8, aspect="auto")
    for i, route in enumerate(routes):
        for j, (view, task) in enumerate(cols):
            c = "white" if data[i, j] >= 6 else ink
            top.text(
                j, i, str(data[i, j]), ha="center", va="center", color=c, weight="bold"
            )
            if (route, view, task) in screen:
                top.plot(j + 0.32, i - 0.28, "o", markersize=3, color=c)
    top.set_xticks(range(len(cols)), [task.title() for _, task in cols], fontsize=9)
    for x, name in ((1, "Full records"), (4, "IDs + facts"), (7, "IDs alone")):
        top.text(x, -0.75, name, ha="center", va="bottom", weight="bold", color=ink)
    for j in (2.5, 5.5):
        top.axvline(j, color="white", lw=3)
    pretty = {
        "all/none": "All four documents",
        "search/generic": "Generic query",
        "search/bound": "Source-bound query",
        "catalog_search/generic": "Catalog + generic",
        "catalog_search/bound": "Catalog + bound",
    }
    top.set_yticks(range(len(routes)), [pretty[k] for k in routes])
    top.set_title(
        "Can the delivered packet answer the task?",
        loc="left",
        pad=36,
        color=ink,
        weight="bold",
    )
    top.set_xlabel(
        "Answerable jobs out of 8. Each marked cell enters screening with all four renderings."
    )
    top.tick_params(length=0)

    sizes = economics["sizes"]
    for workload, typ, title in (
        ("individual-caps", "-", "Individual caps"),
        ("verify-evidence-brief", "--", "Shared rules"),
    ):
        layouts = economics["workloads"][workload]["layouts"]

        control = cheapest_layout(layouts, "english")
        for style, color in (("ascii", teal), ("named", amber)):
            bottom.plot(
                sizes,
                cheapest_layout(layouts, style) - control,
                typ,
                lw=2.2,
                color=color,
                label=f"{title} · {style.upper() if style == 'ascii' else style}",
            )
    bottom.axhline(0, color=ink, lw=1)
    bottom.set_title(
        "When do operators use fewer input tokens?",
        loc="left",
        color=ink,
        weight="bold",
    )
    bottom.set_ylabel("Tokens above best English layout")
    bottom.set_xlabel("Cases per batch (legend counted once)")
    bottom.set_xticks([1, 3, 5, 8, 12, 16])
    bottom.legend(frameon=False, ncol=2, fontsize=9)
    bottom.grid(axis="y", alpha=0.16)
    for ax in (top, bottom):
        ax.spines[["top", "right", "left", "bottom"]].set_visible(False)
    fig.savefig(ROOT / "docs/figures/master-matrix.png", dpi=150)
    plt.close(fig)
    render_savings(economics)


if __name__ == "__main__":
    render()
