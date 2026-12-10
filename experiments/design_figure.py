"""Render the README's worked S27 comparison from the same data as its findings table."""

import matplotlib.pyplot as plt
from matplotlib.patches import Circle, Rectangle

import gate_transfer


def render(pairs, path):
    navy, ink, muted = "#123744", "#162f39", "#47616a"
    teal, rust, paper, line = "#13736d", "#a24829", "#fcfbf7", "#c5d3d0"
    fig = plt.figure(figsize=(11, 6.7), facecolor=paper)
    ax = fig.add_axes((0, 0, 1, 1), xlim=(0, 1100), ylim=(0, 670), aspect="equal")
    ax.axis("off")

    def label(x, y, text, size, color=ink, bold=False, mono=False, **kw):
        ax.text(
            x,
            y,
            text,
            color=color,
            fontsize=size,
            weight="bold" if bold else "regular",
            family="DejaVu Sans Mono" if mono else "DejaVu Sans",
            va="center",
            **kw,
        )

    ax.add_patch(Rectangle((0, 548), 1100, 122, color=navy))
    label(38, 638, "MODEL CONTEXT LANGUAGE   /   OPERATOR DESIGN", 11, "#a9dbd5", True)
    label(36, 590, "Should we keep the shorter [gate tree]?", 27, "white", True)

    label(38, 508, "L1   /   One test graph", 16, teal, True)
    label(38, 474, "L0 allows three visits.", 14)
    case = next(c for c in gate_transfer.CASES if c["name"] == "dag-three-visits")
    positions = {"x": (188, 425), "a": (95, 335), "b": (281, 335), "c": (188, 245)}
    for src, (_, _, children) in case["nodes"].items():
        for dst in children:
            active = (src, dst) in (("x", "a"), ("a", "c"))
            ax.annotate(
                "",
                xy=positions[dst],
                xytext=positions[src],
                arrowprops=dict(
                    arrowstyle="-|>",
                    mutation_scale=16,
                    color=teal if active else "#80938f",
                    lw=2,
                    linestyle="-" if active else "--",
                    shrinkA=14,
                    shrinkB=16,
                ),
            )
    for name, pos in positions.items():
        active = name != "b"
        ax.add_patch(
            Circle(
                pos,
                21,
                facecolor=teal if active else paper,
                edgecolor=teal if active else "#80938f",
                lw=1.6,
            )
        )
        label(
            *pos, name, 15, "white" if active else muted, True, mono=True, ha="center"
        )
    label(38, 190, "x → a → c uses all three visits.", 12, ink)
    label(38, 164, "Entering b must return “limit”.", 12, ink)

    ax.plot([378, 378], [159, 521], color=line, lw=1.3)
    label(410, 508, "L0   /   Compare two instructions", 16, teal, True)
    label(410, 472, "Score both the ordered edits and the stop code in L2.", 12, muted)
    label(410, 421, "Instruction", 11, muted, True)
    label(660, 421, "Exact jobs¹", 11, muted, True)
    label(905, 421, "Tokens / job²", 11, muted, True)
    ax.plot([410, 1060], [400, 400], color=line)
    for idx, (name, y) in enumerate((("Full English", 365), ("[gate tree]", 304))):
        arms = [p[idx] for p in pairs]
        score = "  ·  ".join(f"{a.correct}/{a.cases}" for a in arms)
        costs = [f"{a.cost:.1f}" for a in arms]
        cost = costs[0] if costs[0] == costs[1] else " / ".join(costs)
        label(410, y, name, 15, ink, True, mono=bool(idx))
        label(660, y, score, 16, rust if idx else teal, True)
        label(905, y, cost, 16, ink, True)
        ax.plot([410, 1060], [y - 30, y - 30], color=line)
    label(
        410,
        228,
        "¹ Six new graphs per profile. GPT-6 Luna first, GPT-5.6 Luna second.",
        10,
        muted,
    )
    label(
        410, 195, "² Mean L0 + L1 input, including the operator definition.", 10, muted
    )

    ax.add_patch(Rectangle((0, 0), 1100, 118, color="#e1eeea"))
    label(38, 84, "NEXT EXPERIMENT", 11, teal, True)
    label(
        38,
        46,
        "Hold the traversal fixed. Change only how the stop codes are written.",
        16,
        ink,
        True,
    )
    fig.savefig(path, dpi=150, facecolor=paper)
    plt.close(fig)
