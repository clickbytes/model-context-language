"""Reproduce the evidence-coverage grid and the measured operator reuse curves."""

import json
from pathlib import Path

import matplotlib.pyplot as plt
from matplotlib.colors import LinearSegmentedColormap
import numpy as np

ROOT = Path(__file__).resolve().parents[1]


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

        def cheapest(style):
            return np.min(
                [v["full_input_tokens"][style] for v in layouts.values()], axis=0
            )

        control = cheapest("english")
        for style, color in (("ascii", teal), ("named", amber)):
            bottom.plot(
                sizes,
                cheapest(style) - control,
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


if __name__ == "__main__":
    render()
