"""Audit all S3 design permutations and score the original participant captures."""
import argparse
from collections import Counter, defaultdict
from itertools import permutations
import json
from pathlib import Path
from statistics import median

import expanded_matrices as design
import handoff
from handoff_cost import text_size, usage
import permutation_trial as trial


def oracle(task, rows):
    eligible = [r for r in rows if r["entity"] == "AX"]
    if task == "entity_field":
        return eligible[0]["time"] if eligible else None
    confirmed = [r for r in eligible if r["action"] == "CONFIRMED"]
    if task == "exception_scope":
        confirmed = [r for r in confirmed if not r["withdrawn"]]
    return confirmed[-1]["id" if task == "source_binding" else "time"] if confirmed else None


def offline(encoder):
    total = 0
    report = {}
    for task, (order, field, terms) in design.TASKS.items():
        counts = defaultdict(list)
        early_selection_errors = 0
        different = 0
        pairs = trial.MATERIAL["l1_pairs"][task]
        for perm in trial.ROW_ORDERS:
            keys = []
            for variant in ("base", "twin"):
                packet = [pairs[variant][idx] for idx in perm]
                expected = oracle(task, packet)
                keys.append(expected)
                at = 0 if order == "first" else -1
                early = packet[at]
                answer = early[field] if all(early[k] == v for k, v in terms) else None
                early_selection_errors += answer != expected
                for predicates in permutations(terms):
                    rows = packet
                    for k, value in predicates:
                        rows = [r for r in rows if r[k] == value]
                    actual = rows[at][field] if rows else None
                    if actual != expected:
                        raise ValueError(f"{task}: changed meaning under conjunction permutation")
                    for arm, body in design.programs(order, field, predicates).items():
                        counts[arm].append(len(encoder.encode(trial.l0(arm, body))))
                        total += 1
            different += keys[0] != keys[1]
        report[task] = {
            "per_arm_cells": len(counts["english"]), "changed_pairs_of_six": different,
            "select_before_filter_wrong_of_twelve": early_selection_errors,
            "l0_range": {arm: [min(values), max(values)] for arm, values in counts.items()},
        }
    return {"factorial_cells": total, "by_task": report}


def panel_report(panel, caps, encoder):
    scored = trial.replay(panel, caps)
    by_id = {r["id"]: score for r, _, score in scored}
    result = {}
    for arm in sorted({r["arm"] for r in trial.schedule(panel)}):
        rows = [r for r in trial.schedule(panel) if r["arm"] == arm]
        used = [(r, c, s) for r, c, s in scored if r["arm"] == arm]
        calls = [c for _, c, _ in used]
        counts = Counter(by_id.get(r["id"], "unsent") for r in rows)
        app = sum(text_size(encoder, c) for c in calls)
        outcome = {"scheduled": len(rows), "scores": dict(counts), "usage": usage(calls),
                   "l0": sum(len(encoder.encode(c["messages"][0]["content"])) for c in calls),
                   "app_input": app, "app_input_per_correct": app/counts["correct"] if counts["correct"] else None,
                   "median_call_seconds": median(c["seconds"] for c in calls) if calls else None}
        groups = defaultdict(list)
        if panel == "a":
            for r in rows:
                groups[(r["task"], r["order"])].append(r)
            for changed in (True, False):
                subset = [g for g in groups.values() if (g[0]["key"] != g[1]["key"]) == changed]
                passed = sum(all(by_id.get(r["id"]) == "correct" for r in g) for g in subset)
                outcome["changed_pairs" if changed else "invariant_pairs"] = [passed, len(subset)]
        if panel in ("b", "c"):
            factor = "variant" if panel == "b" else "mode"
            for r in rows:
                groups[r[factor]].append(r)
            outcome["breakdown"] = {}
            for group, members in groups.items():
                cc = [c for r, c, _ in used if r[factor] == group]
                outcome["breakdown"][group] = {
                    "correct": sum(by_id.get(r["id"]) == "correct" for r in members),
                    "scheduled": len(members), "attempted": len(cc),
                    "app_input": sum(text_size(encoder, c) for c in cc)}
        result[arm] = outcome
    return result


def report(encoder):
    result = {"offline": offline(encoder), "panels": {}}
    all_calls = []
    for panel in "abc":
        path = handoff.ROOT / f"results/s3-{panel}-first-attempts.jsonl"
        caps = handoff.read(path) if path.exists() else []
        result["panels"][panel] = panel_report(panel, caps, encoder)
        all_calls.extend(caps)
    result["physical"] = usage(all_calls)
    return result


def plot(data, output):
    import matplotlib.pyplot as plt
    fig, axs = plt.subplots(1, 2, figsize=(10, 3.4), layout="constrained")
    for ax, panel, title in zip(axs, ("a", "c"), ("A · All six source orders", "C · Intermediate packets")):
        if panel == "a":
            rows = [(arm, v["app_input"]/v["usage"]["calls"], v["scores"].get("correct", 0), v["scheduled"])
                    for arm, v in data["panels"][panel].items() if v["usage"]["calls"]]
        else:
            by_mode = defaultdict(list)
            for v in data["panels"][panel].values():
                for mode, cell in v["breakdown"].items():
                    by_mode[mode].append(cell)
            rows = [(mode, sum(c["app_input"] for c in cells)/sum(c["attempted"] for c in cells),
                     sum(c["correct"] for c in cells), sum(c["scheduled"] for c in cells))
                    for mode, cells in sorted(by_mode.items()) if sum(c["attempted"] for c in cells)]
        for i, (name, mean, correct, total) in enumerate(rows):
            ax.barh(i, mean, height=.54, color="#286c73")
            ax.text(mean + 1, i, f"{mean:.1f} · {correct}/{total}", va="center", fontsize=9)
        ax.set_yticks(range(len(rows)), [r[0].replace("_", " ") for r in rows])
        ax.invert_yaxis()
        ax.set_xlim(0, max([r[1] for r in rows] or [1])*1.6)
        ax.set_title(title, loc="left")
        ax.set_xlabel("Mean application input tokens per call")
        ax.spines[:].set_visible(False)
    fig.savefig(output, dpi=160)
    plt.close(fig)


if __name__ == "__main__":
    import tiktoken
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("--output", type=Path)
    cli.add_argument("--plot", type=Path)
    args = cli.parse_args()
    result = report(tiktoken.get_encoding("o200k_base"))
    if args.plot:
        plot(result, args.plot)
    if args.output:
        args.output.write_text(json.dumps(result, indent=2) + "\n", encoding="utf-8", newline="\n")
    else:
        print(json.dumps(result, indent=2))
