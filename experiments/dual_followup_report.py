"""Reproduce the two-read program and clause-permutation studies from public first attempts."""

import argparse
from collections import Counter, defaultdict
import json
from pathlib import Path

import dual_reads as run
import dual_report
import handoff
from handoff_cost import text_size, usage
import paired_read_programs as pair
import selector_clause_order as clauses


def paired_results(study, profile, base, caps, encoder):
    scored = pair.replay(study, profile, base, caps)
    cells = {
        (r["case"], r["layout_idx"], r["style"], r["package"]): (c, g, content)
        for r, c, g, content in scored
    }
    expected = defaultdict(set)
    keys = {}
    for r in base:
        key = (r["case"], r["layout_idx"], r["style"])
        expected[key].add(r["package"])
        keys[key] = r["pair"]
    groups = defaultdict(list)
    for key, packages in expected.items():
        variants = {"split": ("last", "qualified")}
        variants.update(
            {p: (p,) for p in packages if p in ("last_first", "qualified_first")}
        )
        split_pass = all(
            cells.get((*key, p), (None, "unsent", None))[1] == "correct"
            for p in variants["split"]
        )
        for variant, requests in variants.items():
            obs = [cells.get((*key, p)) for p in requests]
            grades = [x[1] if x else "unsent" for x in obs]
            groups[(key[2], variant)].append(
                (
                    grades,
                    [x[0] for x in obs if x],
                    all(x is not None and x[2] == "correct" for x in obs),
                    split_pass,
                    not pair.same(*keys[key]),
                )
            )
    summaries = {}
    for (style, variant), jobs in sorted(groups.items()):
        calls = [c for _, caps_for_job, _, _, _ in jobs for c in caps_for_job]
        strict = [all(g == "correct" for g in gs) for gs, _, _, _, _ in jobs]
        n = len(jobs)
        amount = sum(text_size(encoder, c) for c in calls)
        summaries[style + "/" + variant] = {
            "jobs": n,
            "correct_jobs": sum(strict),
            "final_content_correct_jobs": sum(x[2] for x in jobs),
            "call_grades": dict(Counter(g for x in jobs for g in x[0])),
            "divergent_correct": sum(ok and j[4] for ok, j in zip(strict, jobs)),
            "divergent_jobs": sum(j[4] for j in jobs),
            "correct_only_split": sum(not ok and j[3] for ok, j in zip(strict, jobs)),
            "correct_only_this": sum(ok and not j[3] for ok, j in zip(strict, jobs)),
            "l0": sum(len(encoder.encode(c["messages"][0]["content"])) for c in calls),
            "application_input": amount,
            "app_input_per_correct_job": amount / sum(strict) if any(strict) else None,
            "transport_usage": usage(calls),
        }
    return summaries


def report(encoder):
    selected_pair = pair.choose(encoder)
    selected_clause = clauses.choose(encoder)
    search = clauses.enumerate_costs(encoder)
    grids = {
        "s14": pair.screen(),
        "s15": pair.verification(selected_pair["style"], selected_pair["order"]),
        "s16": clauses.screen(search["selected_lex"]),
        "s17": clauses.reserved(selected_clause),
    }
    data = {
        "selected_pair": selected_pair,
        "selected_clauses": selected_clause,
        "token_search": search,
        "studies": {},
    }
    physical = []
    for study, base in grids.items():
        stats = {}
        for profile in run.PROFILES:
            caps = handoff.read(run.path(study, profile))
            physical.extend(caps)
            if study in ("s14", "s15"):
                matrix = paired_results(study, profile, base, caps, encoder)
            else:
                grid = run.profiled(study, profile, base)
                scored = run.replay(study, profile, base, caps)
                matrix = dual_report.table(grid, scored, ("split", "arm"), encoder)
            stats[profile] = {
                "matrix": matrix,
                "physical": usage(caps),
                "scheduled": len(base),
            }
        data["studies"][study] = stats
    data["physical"] = usage(physical)
    if len(physical) != len({c["id"] for c in physical}):
        raise ValueError("Repeated physical ID")
    style = selected_pair["style"]
    deployment = True
    concise = selected_clause["perfect_screen_both"]
    for p in run.PROFILES:
        m = data["studies"]["s15"][p]["matrix"]
        joint = m[style + "/" + selected_pair["order"]]
        deployment &= (
            joint["correct_jobs"] == 12
            and joint["application_input"] < m[style + "/split"]["application_input"]
        )
        final = data["studies"]["s17"][p]["matrix"]
        for split, n in (("historical", 16), ("fresh", 8)):
            concise &= final[split + "/selected"]["scores"].get("correct") == n
        concise &= final["historical/selected"]["application_input"] / 16 < 42.875
    data["paired_reserved_gate"] = deployment
    data["shorter_cross_profile_gate"] = concise
    return data


def plot(data, dest):
    import matplotlib.pyplot as plt

    fig, axes = plt.subplots(1, 2, figsize=(11, 4.0), layout="constrained")
    panel = data["studies"]["s14"]
    keys = [
        s + "/" + mode
        for s in pair.STYLES
        for mode in ("split", "last_first", "qualified_first")
    ]
    cells = [[panel[p]["matrix"][k] for p in run.PROFILES] for k in keys]
    frac = [[x["correct_jobs"] / x["jobs"] for x in row] for row in cells]
    axes[0].imshow(frac, cmap="Blues", vmin=0, vmax=1, aspect="auto")
    for y, row in enumerate(cells):
        for x, c in enumerate(row):
            axes[0].text(
                x,
                y,
                f"{c['correct_jobs']}/{c['jobs']}",
                ha="center",
                va="center",
                color="white" if frac[y][x] > 0.6 else "black",
            )
    labels = [
        k.replace("/", " · ")
        .replace("_", " ")
        .replace("instructions", "LAST/WHERE")
        .replace("words", "English")
        .replace("split", "two calls")
        for k in keys
    ]
    axes[0].set_yticks(range(len(keys)), labels)
    axes[0].set_xticks([0, 1], ["GPT-6 Luna", "GPT-5.6 Luna"])
    axes[0].set_title("S14 · Both typed answers correct")
    panel = data["studies"]["s15"]
    style = data["selected_pair"]["style"]
    keys = [style + "/split", style + "/" + data["selected_pair"]["order"]]
    sizes = []
    for i, k in enumerate(keys):
        groups = [panel[p]["matrix"][k] for p in run.PROFILES]
        n = groups[0]["jobs"]
        width = groups[0]["application_input"] / n
        sizes.append(width)
        axes[1].barh(i, width, color="#2a716c", height=0.45)
        axes[1].text(
            width + 2,
            i,
            f"{width:.1f} · {groups[0]['correct_jobs']}/{n}, {groups[1]['correct_jobs']}/{n}",
            va="center",
        )
    axes[1].set_yticks([0, 1], ["Two calls", "One call"])
    axes[1].set_xlabel("Mean application input per two-answer job")
    axes[1].set_xlim(0, max(sizes) * 1.6)
    axes[1].invert_yaxis()
    axes[1].set_title("S15 · Twelve reserved jobs")
    for ax in axes:
        ax.spines[:].set_visible(False)
    fig.savefig(dest, dpi=160)
    plt.close(fig)


def plot_clause_and_packet_trials(data, witness, dest):
    import matplotlib.pyplot as plt

    fig, (left, right) = plt.subplots(1, 2, figsize=(11, 4.3), layout="constrained")
    orders = [" · ".join(order) for order in clauses.ORDERS] + ["S13 reference"]
    keys = [f"dev/{i}" for i in range(len(clauses.ORDERS))] + ["dev/incumbent"]
    mat = data["studies"]["s16"]
    cells = [
        [mat[p]["matrix"][k]["scores"].get("correct", 0) for p in run.PROFILES]
        for k in keys
    ]
    left.imshow(cells, cmap="Blues", vmin=0, vmax=8, aspect="auto")
    for i, row in enumerate(cells):
        for j, score in enumerate(row):
            left.text(
                j,
                i,
                f"{score}/8",
                ha="center",
                va="center",
                color="white" if score > 4 else "black",
            )
    left.set_xticks(range(2), ["GPT-6 Luna", "GPT-5.6 Luna"])
    left.set_yticks(range(len(orders)), orders)
    left.set_title("S16 · Order of the same three clauses")
    labels = []
    sizes = []
    for i, style in enumerate(pair.STYLES):
        for j, rep in enumerate(("full", "witness")):
            row = [
                witness["profiles"][p]["matrix"][f"{style}/{rep}"] for p in run.PROFILES
            ]
            avg = row[0]["application_input"] / row[0]["scheduled"]
            sizes.append(avg)
            index = 2 * i + j
            labels.append(
                ("English" if style == "words" else "LAST/WHERE")
                + (" · full" if j == 0 else " · selected")
            )
            right.barh(index, avg, color=("#27596b", "#267a65")[j], height=0.56)
            right.text(
                avg + 1.5,
                index,
                f"{avg:.1f} · "
                + ", ".join(f"{r['scores'].get('correct', 0)}/8" for r in row),
                va="center",
                fontsize=9,
            )
    right.set_yticks(range(4), labels)
    right.invert_yaxis()
    right.set(
        xlim=(0, max(sizes) * 1.65), xlabel="Mean L0 + L1 tokens per two-answer job"
    )
    right.set_title("S18 · Full and selected source rows")
    for ax in (left, right):
        ax.spines[:].set_visible(False)
        ax.tick_params(length=0)
    fig.savefig(dest, dpi=160)
    plt.close(fig)


if __name__ == "__main__":
    import tiktoken

    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument(
        "--output", type=Path, default=handoff.ROOT / "results/dual-read-followup.json"
    )
    cli.add_argument(
        "--figure",
        type=Path,
        default=handoff.ROOT / "docs/figures/dual-read-programs.png",
    )
    args = cli.parse_args()
    data = report(tiktoken.get_encoding("o200k_base"))
    args.output.parent.mkdir(exist_ok=True, parents=True)
    args.figure.parent.mkdir(exist_ok=True, parents=True)
    args.output.write_text(
        json.dumps(data, indent=2) + "\n", encoding="utf-8", newline="\n"
    )
    plot(data, args.figure)
    print(
        json.dumps(
            {
                k: data[k]
                for k in (
                    "physical",
                    "paired_reserved_gate",
                    "shorter_cross_profile_gate",
                )
            }
        )
    )
