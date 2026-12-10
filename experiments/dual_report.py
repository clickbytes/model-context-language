"""Reproduce the two-mode studies, their cost accounting and their figures offline."""

import argparse
from collections import Counter, defaultdict
import json
from pathlib import Path

import dual_reads as run
import dual_permutations as dual
import guarded_last
import handoff
from handoff_cost import text_size, usage
import note_permutations
import permutation_trial as prior
import compact_confirmation


def typed_equal(a, b):
    return type(a) is type(b) and a == b


def table(rows, scored, dimensions, encoder):
    expected = defaultdict(list)
    observed = {r["id"]: (c, g) for r, c, g in scored}
    for r in rows:
        expected["/".join(r[k] for k in dimensions)].append(r)
    out = {}
    for group, members in expected.items():
        counts = Counter()
        calls = []
        content_correct = business_correct = business_content = 0
        for r in members:
            if r["id"] not in observed:
                counts["unsent"] += 1
                continue
            c, grade = observed[r["id"]]
            counts[grade] += 1
            calls.append(c)
            if c["answer"] is not None and c["exit_code"] == 0 and c["usage"]:
                content_correct += prior.grade({**c, "error": None}, r["key"]) == "correct"
                business_content += (
                    prior.grade({**c, "error": None}, r.get("semantic_key", r["key"])) == "correct"
                )
            business_correct += prior.grade(c, r.get("semantic_key", r["key"])) == "correct"
        out[group] = {
            "scheduled": len(members),
            "scores": dict(counts),
            "business_correct": business_correct,
            "business_content_including_client_exclusions": business_content,
            "final_content_correct_including_client_exclusions": content_correct,
            "l0": sum(len(encoder.encode(c["messages"][0]["content"])) for c in calls),
            "application_input": sum(text_size(encoder, c) for c in calls),
            "transport_usage": usage(calls),
        }
    return dict(sorted(out.items()))


def mode_pairs(rows, scored):
    grades = {r["id"]: g for r, _, g in scored}
    pairs = defaultdict(dict)
    for r in rows:
        pairs[(r["arm"], r["case"])][r["mode"]] = r
    counts = defaultdict(Counter)
    for (arm, _), modes in pairs.items():
        if set(modes) != set(dual.MODES):
            continue
        pos, sem = (modes[k] for k in dual.MODES)
        if pos["messages"][1] != sem["messages"][1]:
            raise ValueError("L1 differs between read modes")
        kind = "different" if not typed_equal(pos["key"], sem["key"]) else "same"
        counts[arm][kind + "_pairs"] += 1
        if grades.get(pos["id"]) == grades.get(sem["id"]) == "correct":
            counts[arm][kind + "_both_correct"] += 1
    return {k: dict(v) for k, v in sorted(counts.items())}


def reports(encoder):
    chosen = dual.selection(encoder)
    studies = {
        "s8": (run.contract_grid(), ("arm",)),
        "s9": (dual.screen(), ("mode", "arm")),
        "s10": (dual.validation(chosen), ("mode", "arm")),
        "s11": (note_permutations.schedule(), ("arm",)),
        "s12": (guarded_last.schedule(), ("visibility", "mode", "arm")),
        "s13": (compact_confirmation.schedule(), ("split", "arm")),
    }
    out = {"selected_from_s9": chosen, "offline_guard": guarded_last.theorem(), "studies": {}}
    all_caps = []
    all_scheduled = 0
    for study, (base, dimensions) in studies.items():
        profiles = {}
        for profile in run.PROFILES:
            grid = run.profiled(study, profile, base)
            caps = handoff.read(run.path(study, profile))
            scored = run.replay(study, profile, base, caps)
            stats = {
                "matrix": table(grid, scored, dimensions, encoder),
                "total": usage(caps),
                "scheduled": len(grid),
            }
            if study == "s8":
                stats["distinct_first"] = table(
                    [r for r in grid if not r["rep"]], scored, dimensions, encoder
                )
                stats["focal_five"] = table(
                    [r for r in grid if r["case"] == "clock-base" and r["field"] == "time"],
                    scored,
                    dimensions,
                    encoder,
                )
            if study in ("s9", "s10"):
                stats["pairs"] = mode_pairs(grid, scored)
                if study == "s10":
                    logical = [r for r in grid if r["arm"] == chosen[r["mode"]]["arm"]]
                    stats["selected_policy"] = table(logical, scored, ("mode",), encoder)
            if study == "s11":
                stats["families"] = table(grid, scored, ("family", "arm"), encoder)
            profiles[profile] = stats
            all_caps.extend(caps)
            all_scheduled += len(grid)
        out["studies"][study] = profiles
    if len(all_caps) != len({c["id"] for c in all_caps}):
        raise ValueError("Duplicate physical capture in session")
    out["total"] = usage(all_caps)
    out["scheduled"] = all_scheduled
    out["decisions"] = decide(out["studies"], chosen)
    return out


def decide(studies, chosen):
    def passed(cell):
        return cell["scores"].get("correct", 0) == cell["scheduled"]

    def mean(cell):
        return cell["application_input"] / cell["transport_usage"]["calls"]

    eligible = []
    for arm in ("words", "notation"):
        if all(
            passed(studies["s13"][p]["matrix"][split + "/" + arm])
            for p in run.PROFILES
            for split in ("historical", "fresh")
        ):
            cost = mean(studies["s13"]["luna6"]["matrix"]["historical/" + arm])
            if cost < 59.875:
                eligible.append((cost, arm))
    notes = []
    for arm in ("short", "defined"):
        if all(passed(studies["s11"][p]["matrix"][arm]) for p in run.PROFILES):
            notes.append((studies["s11"]["luna6"]["matrix"][arm]["l0"], arm))
    return {
        "s10_validated": {
            m: chosen[m]["passed_screen"]
            and all(passed(studies["s10"][p]["selected_policy"][m]) for p in run.PROFILES)
            for m in dual.MODES
        },
        "s11_shortest_eligible": min(notes)[1] if notes else None,
        "s12_prefiltered_last_eligible": {
            arm: all(
                studies["s12"][p]["matrix"]["prefiltered/last/" + arm]["business_correct"] == 6
                for p in run.PROFILES
            )
            for arm in ("english", "dsl")
        },
        "s13_shortest_eligible": [arm for cost,arm in eligible if cost==min(eligible)[0]],
    }


def plot_short(data, dest):
    import matplotlib.pyplot as plt

    fig, ax = plt.subplots(figsize=(8, 3.8), layout="constrained")
    rows = [
        ("S4 English, repeated in S8", "s8", "reference"),
        ("S4 short, repeated in S8", "s8", "plain"),
        ("Scalar edit", "s8", "scalar"),
        ("Column words", "s13", "historical/words"),
        ("Indexed notation", "s13", "historical/notation"),
    ]
    for i, (name, study, arm) in enumerate(rows):
        sub = "distinct_first" if study == "s8" else "matrix"
        groups = [data["studies"][study][p][sub][arm] for p in run.PROFILES]
        n = groups[0]["scheduled"]
        width = groups[0]["application_input"] / n
        ax.barh(i, width, color="#27596b" if study == "s8" else "#267a65", height=0.62)
        a, b = [g["scores"].get("correct", 0) for g in groups]
        ax.text(width + 1, i, f"{width:.1f} · {a}/{n}, {b}/{n}", va="center")
    ax.set_yticks(range(len(rows)), [row[0] for row in rows])
    ax.invert_yaxis()
    ax.set(
        xlabel="Mean complete input tokens (o200k_base)",
        title="Same 16 packets · strict GPT-6 / GPT-5.6 Luna scores",
    )
    ax.set_xlim(0, 125)
    ax.spines[:].set_visible(False)
    fig.savefig(dest, dpi=160)
    plt.close(fig)


def plot_readers(data, dest):
    import matplotlib.pyplot as plt

    fig, axes = plt.subplots(1, 2, figsize=(10.5, 4.0), layout="constrained")
    for ax, study, names, title in (
        (axes[0], "s9", [mode + "/" + arm for mode in dual.MODES for arm in dual.ARMS], "Typed rows · S9"),
        (axes[1], "s11", list(note_permutations.ARMS), "Prose notes · S11"),
    ):
        mats = data["studies"][study]
        cells = [[mats[p]["matrix"][name] for p in run.PROFILES] for name in names]
        fractions = [[c["business_correct"] / c["scheduled"] for c in row] for row in cells]
        ax.imshow(fractions, cmap="Blues", vmin=0, vmax=1, aspect="auto")
        for y, row in enumerate(cells):
            for x, c in enumerate(row):
                ax.text(
                    x,
                    y,
                    f"{c['business_correct']}/{c['scheduled']}",
                    ha="center",
                    va="center",
                    color="white" if fractions[y][x] > 0.6 else "#223444",
                )
        ax.set_yticks(range(len(names)), [n.replace("/", " · ") for n in names])
        ax.set_xticks(range(2), ["GPT-6 Luna", "GPT-5.6 Luna"])
        ax.set_title(title)
        ax.spines[:].set_visible(False)
    fig.savefig(dest, dpi=160)
    plt.close(fig)


def plot_guard(data, dest):
    import matplotlib.pyplot as plt

    fig, axes = plt.subplots(1, 2, figsize=(10.5, 3.8), layout="constrained")
    keys = [f"{v}/{m}" for v in ("raw", "prefiltered") for m in dual.MODES]
    for ax, profile in zip(axes, run.PROFILES, strict=True):
        matrix = data["studies"]["s12"][profile]["matrix"]
        for dy, arm, color in ((-0.17, "english", "#286c73"), (0.17, "dsl", "#466492")):
            for i, key in enumerate(keys):
                s = matrix[key + "/" + arm]
                ax.barh(i + dy, s["business_correct"], height=0.3, color=color, label=arm if i == 0 else None)
                ax.text(
                    s["business_correct"] + 0.06,
                    i + dy,
                    f"{s['business_correct']}/{s['scheduled']}",
                    va="center",
                    fontsize=9,
                )
        ax.set_yticks(range(4), [k.replace("/", " · ") for k in keys])
        ax.set(
            xlim=(0, 7.5),
            xticks=[0, 2, 4, 6],
            title=run.PROFILES[profile],
            xlabel="Correct last-qualifying answers",
        )
        ax.invert_yaxis()
        ax.spines[:].set_visible(False)
    handles, labels = axes[0].get_legend_handles_labels()
    fig.legend(handles, labels, loc="outside lower center", ncol=2, frameon=False)
    fig.savefig(dest, dpi=160)
    plt.close(fig)


if __name__ == "__main__":
    import tiktoken

    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("--output", type=Path, default=handoff.ROOT / "results/dual-read-matrix.json")
    cli.add_argument("--figures", type=Path, default=handoff.ROOT / "docs/figures")
    args = cli.parse_args()
    result = reports(tiktoken.get_encoding("o200k_base"))
    args.output.parent.mkdir(exist_ok=True, parents=True)
    args.figures.mkdir(exist_ok=True, parents=True)
    args.output.write_text(json.dumps(result, indent=2) + "\n", encoding="utf-8", newline="\n")
    plot_readers(result, args.figures / "dual-reads.png")
    plot_guard(result, args.figures / "dual-read-guard.png")
    plot_short(result, args.figures / "dual-read-cost.png")
    print(
        json.dumps(
            {
                "scheduled": result["scheduled"],
                "usage": result["total"],
                "selected": result["selected_from_s9"],
            }
        )
    )
