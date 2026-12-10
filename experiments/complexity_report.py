"""Reproduce the complexity comparisons and one-sentence English follow-up."""

import argparse
from collections import Counter
import json
from pathlib import Path

import complexity_ladder
import dual_reads
import handoff
from handoff_cost import text_size, usage
from paired_read_programs import same
import portfolio_trial
import offer_clarification


TWINS = (("three-answers", "rights-twin"), ("boundary-in", "boundary-out"))
SERIES = {
    "s19": (complexity_ladder, TWINS, "s19-complexity"),
    "s20": (portfolio_trial, (("cut-before", "cut-after"),), "s20-portfolio"),
    "s21": (offer_clarification, (), "s21-clarification"),
}


def grade(call, key):
    if call is None:
        return "unsent"
    if call["error"]:
        return "transport"
    try:
        answer = json.loads(call["answer"])
    except (TypeError, ValueError):
        return "malformed"
    return "correct" if same(answer, key) else "wrong"


def report(encoder, series="s19"):
    study, twins, _ = SERIES[series]
    base = study.schedule()
    result = {
        "series": series,
        "profiles": {},
        "application_tokens": {},
        "scheduled": len(base) * len(dual_reads.PROFILES),
    }
    for level in study.LEVELS:
        result["application_tokens"][level] = {}
        for style in study.STYLES:
            batch = [r for r in base if (r["level"], r["style"]) == (level, style)]
            result["application_tokens"][level][style] = {
                "l0": len(encoder.encode(study.prompt(style, level))),
                "mean_l0_l1": sum(text_size(encoder, r) for r in batch) / len(batch),
            }
    all_calls = []
    for profile, model in dual_reads.PROFILES.items():
        rows = dual_reads.profiled(series, profile, base)
        by_id = {r["id"]: r for r in rows}
        path = dual_reads.path(series, profile)
        calls = handoff.read(path) if path.exists() else []
        seen = {}
        for call in calls:
            ident = call["id"]
            if ident not in by_id or ident in seen:
                raise ValueError(f"Unknown or repeated capture: {ident}")
            handoff.verify_call(call, ident, by_id[ident]["messages"], model=model)
            seen[ident] = call
        all_calls.extend(calls)
        cells = {}
        for level in study.LEVELS:
            cells[level] = {}
            for style in study.STYLES:
                subset = sorted(
                    (r for r in rows if (r["level"], r["style"]) == (level, style)),
                    key=lambda r: r["case"],
                )
                grades = {r["case"]: grade(seen.get(r["id"]), r["key"]) for r in subset}
                observations = [seen[r["id"]] for r in subset if r["id"] in seen]
                counts = Counter(grades.values())
                spent = sum(text_size(encoder, c) for c in observations)
                cells[level][style] = {
                    "scheduled": len(subset),
                    "scores": dict(counts),
                    "by_case": grades,
                    "failures": [
                        {
                            "case": r["case"],
                            "expected": r["key"],
                            "answer": seen.get(r["id"], {}).get("answer"),
                        }
                        for r in subset
                        if grades[r["case"]] != "correct"
                    ],
                    "application_input_per_correct": spent / counts["correct"]
                    if counts["correct"]
                    else None,
                    "transport": usage(observations),
                    "both_twins_correct": {
                        f"{a}/{b}": grades[a] == grades[b] == "correct"
                        for a, b in twins
                    },
                }
            standard = cells[level]["standard"]["by_case"]
            for cell in cells[level].values():
                grades = cell["by_case"]
                usable = [c for c in standard if standard[c] not in ("unsent", "transport")
                          and grades[c] not in ("unsent", "transport")]
                cell["matched_client_valid"] = {
                    "pairs": len(usable),
                    "standard_correct": sum(standard[c] == "correct" for c in usable),
                    "this_arm_correct": sum(grades[c] == "correct" for c in usable),
                }
                cell["only_standard_correct"] = [
                    c
                    for c in standard
                    if standard[c] == "correct" and grades[c] != "correct"
                ]
                cell["only_this_arm_correct"] = [
                    c
                    for c in standard
                    if standard[c] != "correct" and grades[c] == "correct"
                ]
        result["profiles"][profile] = {
            "model": model,
            "effort": "xhigh",
            "cells": cells,
            "usage": usage(calls),
        }
    result["physical"] = usage(all_calls)
    if len(all_calls) != len({c["id"] for c in all_calls}):
        raise ValueError("Repeated physical identifier")
    result["notation_gate"] = {}
    for level in study.LEVELS:
        comparisons = [p["cells"][level] for p in result["profiles"].values()]
        complete = all(
            cell["transport"]["calls"] == cell["scheduled"]
            for comp in comparisons
            for cell in comp.values()
        )
        accuracy = all(
            comp["notation"]["scores"].get("correct", 0)
            >= comp["standard"]["scores"].get("correct", 0)
            for comp in comparisons
        )
        sizes = result["application_tokens"][level]
        result["notation_gate"][level] = (
            complete
            and accuracy
            and sizes["notation"]["mean_l0_l1"] < sizes["standard"]["mean_l0_l1"]
        )
    if series == "s21":
        transfer = [p["cells"]["transfer"] for p in result["profiles"].values()]
        result["clarification_transfer_gate"] = all(
            all(
                cell["transport"]["calls"] == cell["scheduled"]
                for cell in comp.values()
            )
            and comp["explicit"]["scores"].get("correct", 0)
            > comp["standard"]["scores"].get("correct", 0)
            for comp in transfer
        )
    return result


def plot(data, output):
    import matplotlib.pyplot as plt

    study, _, _ = SERIES[data["series"]]
    fig, axes = plt.subplots(1, 3, figsize=(11.5, 3.2), layout="constrained")
    styles = {
        "standard": "English paragraph",
        "steps": "English steps",
        "notation": "Pipeline + legend",
        "explicit": "English + one sentence",
    }
    labels = [styles[s] for s in study.STYLES]
    for ax, (profile, stats) in zip(axes[:2], data["profiles"].items(), strict=True):
        scores = [
            [
                stats["cells"][level][style]["scores"].get("correct", 0)
                for level in study.LEVELS
            ]
            for style in study.STYLES
        ]
        n_by_level = [
            stats["cells"][level]["standard"]["scheduled"] for level in study.LEVELS
        ]
        fractions = [
            [value / n for value, n in zip(row, n_by_level, strict=True)]
            for row in scores
        ]
        ax.imshow(fractions, cmap="Blues", vmin=0, vmax=1, aspect="auto")
        for y, row in enumerate(scores):
            for x, val in enumerate(row):
                ax.text(
                    x,
                    y,
                    f"{val}/{n_by_level[x]}",
                    ha="center",
                    va="center",
                    color="white" if fractions[y][x] > 0.6 else "black",
                )
        ax.set_title(
            ("GPT-6 Luna" if profile == "luna6" else "GPT-5.6 Luna") + " · correct"
        )
    tokens = [
        [
            data["application_tokens"][level][style]["mean_l0_l1"]
            for level in study.LEVELS
        ]
        for style in study.STYLES
    ]
    heatmap = axes[2].imshow(
        tokens,
        cmap="YlGn",
        vmin=min(map(min, tokens)) - 10,
        vmax=max(map(max, tokens)) + 10,
        aspect="auto",
    )
    for y, row in enumerate(tokens):
        for x, val in enumerate(row):
            red, green, blue, _ = heatmap.cmap(heatmap.norm(val))
            luminance = 0.2126 * red + 0.7152 * green + 0.0722 * blue
            axes[2].text(
                x,
                y,
                f"{val:.1f}",
                ha="center",
                va="center",
                color="white" if luminance < 0.5 else "black",
            )
    axes[2].set_title("Mean input tokens · L0 + L1")
    for i, ax in enumerate(axes):
        ax.set_yticks(range(len(labels)), labels if i == 0 else [""] * len(labels))
        ax.set_xticks(
            range(len(study.LEVELS)), [level.title() for level in study.LEVELS]
        )
        ax.tick_params(length=0)
        ax.spines[:].set_visible(False)
    fig.savefig(output, dpi=160)
    plt.close(fig)


if __name__ == "__main__":
    import tiktoken

    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("series", choices=SERIES)
    parser.add_argument("--output", type=Path)
    parser.add_argument("--figure", type=Path)
    args = parser.parse_args()
    _, _, stem = SERIES[args.series]
    output = args.output or handoff.ROOT / "results" / (stem + ".json")
    figure = args.figure or handoff.ROOT / "docs/figures" / (stem + ".png")
    data = report(tiktoken.get_encoding("o200k_base"), args.series)
    output.write_text(json.dumps(data, indent=2) + "\n", encoding="utf-8", newline="\n")
    plot(data, figure)
    print(
        json.dumps(
            {
                "scheduled": data["scheduled"],
                "observed": data["physical"],
                "notation_gate": data["notation_gate"],
            }
        )
    )
