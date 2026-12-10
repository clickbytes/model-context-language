"""Replay S22–S28, audit optional local terminal events, and regenerate figure and JSON."""

import argparse
from collections import Counter
import json

import dual_reads
import gate_bound_review
import gate_chain as chain
from gate_invariants import enumerate_graphs
from gate_session import STAGES
import gate_transfer
import gate_tree as tree
import gate_trial as trial
import gate_updates as updates
import handoff
from handoff_cost import text_size, usage
import owner_choice
import recursive_gate as loop
from verify_dual_evidence import verify_raw


def exact(a, b):
    return json.dumps(a, sort_keys=True) == json.dumps(b, sort_keys=True)


def parse(cap):
    if not cap:
        return "unsent", None
    if cap["error"]:
        return "transport", None
    try:
        return "returned", trial.parse_reply(cap["answer"])
    except (TypeError, ValueError):
        return "malformed", None


def outcome(answer, key):
    if exact(answer, key):
        return "correct_ask" if key == trial.ASK else "correct_value"
    if exact(answer, trial.ASK):
        return "unnecessary_ask"
    if (
        type(answer) is dict
        and set(answer) == {"value"}
        and type(answer["value"]) is int
    ):
        return "unbound_value" if key == trial.ASK else "wrong_value"
    return "malformed"


def score(cap, key):
    state, answer = parse(cap)
    return outcome(answer, key) if state == "returned" else state


def cost(caps, encoder):
    result = usage(caps)
    result["task_input_tokens"] = sum(text_size(encoder, c) for c in caps)
    return result


def groups(jobs, caps, encoder):
    counts = dict(Counter(j["outcome"] for j in jobs))
    correct = sum(counts.get(k, 0) for k in ("correct_value", "correct_ask"))
    delivered = counts.get("correct_value", 0)
    used = cost(caps, encoder)
    return dict(
        cases=len(jobs),
        correct=correct,
        delivered_values=delivered,
        outcomes=counts,
        usage=used,
        task_tokens_per_correct=round(used["task_input_tokens"] / correct, 2)
        if correct
        else None,
        task_tokens_per_delivered_value=round(used["task_input_tokens"] / delivered, 2)
        if delivered
        else None,
        jobs=jobs,
    )


def s22(profile, encoder):
    rows = trial.grid()
    caps = chain.verified("s22", profile, rows)
    report = {}
    for arm in (*trial.EXTRA, "host"):
        jobs, calls = [], []
        for c in trial.CASES:
            cap = caps.get(f"s22-{c.name}-{arm}")
            key = (
                trial.ASK if c.expected_source is None else {"value": c.expected_value}
            )
            local = arm == "host" and trial.preflight(trial.envelope(c)) is None
            result = outcome(trial.ASK, key) if local else score(cap, key)
            jobs.append(dict(case=c.name, outcome=result, local=local))
            if cap:
                calls.append(cap)
        report[arm] = groups(jobs, calls, encoder)
    return report


def s23(profile, encoder):
    authors = chain.proposals(profile)
    reviews = chain.verified("s23-review", profile, chain.reviewers(profile))
    reads = chain.verified("s23-read", profile, chain.readers(profile))
    res = {}
    for mode in chain.MODES:
        caps, jobs = [], []
        for c, modes in chain.routes(profile):
            route, source = modes[mode]
            key = (
                trial.ASK if c.expected_source is None else {"value": c.expected_value}
            )
            calls = []
            if mode != "hand_fixture":
                calls.append(authors.get("s23-author-" + c.name))
            if mode == "review_every":
                calls.append(reviews.get("s23-review-" + c.name))
            if route != "ok":
                result = (
                    "invalid_proposal" if route == "invalid" else "unavailable_stage"
                )
            elif source is None:
                result = outcome(trial.ASK, key)
            else:
                cap = reads.get(f"s23-read-{source.lower()}-{c.name}")
                calls.append(cap)
                result = score(cap, key)
            present = [c for c in calls if c]
            caps.extend(present)
            jobs.append(
                dict(
                    case=c.name,
                    proposed_route=source,
                    stage=route,
                    outcome=result,
                    source_decision_correct=route == "ok"
                    and source == c.expected_source,
                    calls=[c["id"] for c in present],
                )
            )
        res[mode] = groups(jobs, caps, encoder)
        res[mode]["correct_source_decisions"] = sum(
            j["source_decision_correct"] for j in jobs
        )
    return res


def s24(profile, encoder):
    first = chain.verified("s24-r1", profile, loop.first(profile))
    second = chain.verified("s24-r2", profile, loop.second(profile))
    results = {}
    for mode, budget in (
        ("forward", 0),
        ("always_one", 1),
        ("conditional_one", 1),
        ("conditional_two", 2),
        ("local_projection", 0),
    ):
        caps, jobs = [], []
        for name, draft in loop.CASES.items():
            path = []
            if mode == "forward":
                end = "pass" if draft == loop.OWNER else "incorrect_release"
            elif mode == "local_projection":
                bound = {k: loop.OWNER[k] for k in loop.FIELDS}
                end = "pass" if bound == loop.OWNER else "incorrect_release"
            else:
                state = loop.start(draft, budget, force=mode == "always_one")
                for depth, source in enumerate((first, second), 1):
                    if state.outcome != "revise":
                        break
                    cap = source.get(f"s24-r{depth}-{name}")
                    if cap:
                        caps.append(cap)
                    if not cap:
                        state = None
                        break
                    state = loop.step(state, cap)
                    path.append(
                        dict(
                            outcome=state.outcome, mismatches=loop.distance(state.draft)
                        )
                    )
                end = state.outcome if state else "unsent"
            jobs.append(
                dict(
                    case=name,
                    initial_mismatches=loop.distance(draft),
                    outcome=end,
                    steps=path,
                )
            )
        results[mode] = dict(
            outcomes=dict(Counter(j["outcome"] for j in jobs)),
            jobs=jobs,
            usage=cost(caps, encoder),
        )
    return results


def graphs(study, design, profile, encoder):
    rows = design.grid(profile)
    caps = chain.verified(study, profile, rows)
    report = {}
    for arm in design.ARMS:
        calls, fresh_calls, cases = [], [], []
        for r in rows:
            if r["arm"] != arm:
                continue
            cap = caps.get(r["id"])
            if cap:
                calls.append(cap)
                if study == "s27" and r["case"] != "diamond":
                    fresh_calls.append(cap)
            state, a = parse(cap)
            d = a if type(a) is dict else {}
            cases.append(
                dict(
                    case=r["case"],
                    state=state,
                    exact=exact(a, r["key"]),
                    patches=exact(d.get("patches"), r["key"]["patches"]),
                    stop=exact(d.get("stop"), r["key"]["stop"]),
                )
            )
        report[arm] = dict(
            cases=cases,
            exact=sum(c["exact"] for c in cases),
            patches=sum(c["patches"] for c in cases),
            stop=sum(c["stop"] for c in cases),
            usage=cost(calls, encoder),
        )
        if study == "s27":
            fresh = [c for c in cases if c["case"] != "diamond"]
            report[arm]["transfer"] = dict(
                exact=sum(c["exact"] for c in fresh),
                cases=len(fresh),
                usage=cost(fresh_calls, encoder),
            )
    return report


def s26(profile, encoder):
    rows = owner_choice.grid(profile)
    caps = chain.verified("s26", profile, rows)
    cases = {}
    for r in rows:
        cap = caps.get(r["id"])
        state, answer = parse(cap)
        name, arm = r["case"], r["arm"]
        row = cases.setdefault(name, {})
        if arm == "guess":
            row["matched_hidden_worlds"] = sum(exact(answer, k) for k in r["hidden"])
        else:
            row[arm] = state == "returned" and exact(answer, r["key"])
        row[arm + "_state"] = state
    arms = {
        arm: cost(
            [caps[r["id"]] for r in rows if r["arm"] == arm and r["id"] in caps],
            encoder,
        )
        for arm in ("guess", "ask", "left", "right")
    }
    return dict(
        cases=cases,
        usage=arms,
        matched_guesses=sum(r["matched_hidden_worlds"] for r in cases.values()),
        asked=sum(r["ask"] for r in cases.values()),
        bound_values=sum(r["left"] + r["right"] for r in cases.values()),
        end_to_end=sum(r["left"] + r["right"] for r in cases.values() if r["ask"]),
    )


def s28(profile, encoder):
    caps = chain.verified("s28", profile, updates.grid(profile))
    result = {}
    for mode in ("retain", "always", "changed"):
        calls, cases = [], []
        for c in updates.CASES:
            use_model = mode == "always" or (mode == "changed" and bool(c.amendment))
            state, source = "ok", updates.unchanged(c)
            if use_model:
                cap = caps.get("s28-" + c.name)
                state, source = chain.decode(cap)
                if cap:
                    calls.append(cap)
                if state == "ok" and source not in c.available:
                    source = None
            cases.append(
                dict(
                    case=c.name,
                    model=use_model,
                    state=state,
                    source=source,
                    exact=state == "ok" and source == c.expected,
                    unbound=state == "ok" and source is not None and c.expected is None,
                )
            )
        result[mode] = dict(
            exact=sum(c["exact"] for c in cases),
            unbound=sum(c["unbound"] for c in cases),
            cases=cases,
            usage=cost(calls, encoder),
        )
    return result


SCHEDULES = {"s22": lambda _: trial.grid(), **STAGES}


def s23_bound(profile, encoder):
    original = chain.verified("s23-review", profile, chain.reviewers(profile))
    revised = chain.verified(
        "s23-bound-review", profile, gate_bound_review.grid(profile)
    )
    cases = []
    for name, c in chain.CASES.items():
        old, old_source = chain.decode(original.get("s23-review-" + name))
        new, new_source = chain.decode(revised.get("s23-bound-review-" + name))
        cases.append(
            dict(
                case=name,
                old_state=old,
                new_state=new,
                old_source=old_source,
                new_source=new_source,
                old_exact=old == "ok" and old_source == c.expected_source,
                new_exact=new == "ok" and new_source == c.expected_source,
                unbound=new == "ok"
                and new_source is not None
                and c.expected_source is None,
            )
        )
    return dict(
        cases=cases,
        original=sum(c["old_exact"] for c in cases),
        revised=sum(c["new_exact"] for c in cases),
        usage=cost(list(revised.values()), encoder),
    )


def make(encoder, raw=False):
    archive = {}
    threads = set()
    physical = []
    profiles = {}
    for profile in dual_reads.PROFILES:
        profiles[profile] = {
            name: fn(profile, encoder)
            for name, fn in (
                ("s22", s22),
                ("s23", s23),
                ("s24", s24),
                ("s26", s26),
                ("s28", s28),
            )
        }
        for series, design in (("s25", tree), ("s27", gate_transfer)):
            profiles[profile][series] = graphs(series, design, profile, encoder)
        profiles[profile]["s23_bound"] = s23_bound(profile, encoder)
        for series, build in SCHEDULES.items():
            caps = list(chain.caps_by_id(series, profile).values())
            physical.extend(caps)
            filepath = dual_reads.path(series, profile)
            archive[filepath.name] = dict(
                **cost(caps, encoder),
                scheduled=len(build(profile)),
                errors={c["id"]: c["error"] for c in caps if c["error"]},
            )
            if raw:
                for c in caps:
                    if not c["error"]:
                        verify_raw(
                            c,
                            handoff.ROOT
                            / ".runs"
                            / filepath.stem
                            / (c["id"] + ".json"),
                            threads,
                        )
    if len({c["id"] for c in physical}) != len(physical):
        raise ValueError("Duplicate physical attempt")
    return dict(
        profiles=profiles,
        physical=cost(physical, encoder),
        archives=archive,
        offline_graphs=enumerate_graphs(),
    )


def plot(report, path):
    import matplotlib.pyplot as plt
    import numpy as np

    fig, axes = plt.subplots(1, 3, figsize=(12, 4.5), layout="constrained")
    specs = [
        (
            "s22",
            ["direct", "english", "operator", "host"],
            ["Direct", "English check", "[gate source]", "Host"],
            "Source decisions",
            12,
        ),
        (
            "s23",
            list(chain.MODES),
            ["Author only", "Always review", "Host", "Hand fixture"],
            "Authored handoffs",
            8,
        ),
        (
            "s24",
            [
                "forward",
                "always_one",
                "conditional_one",
                "conditional_two",
                "local_projection",
            ],
            [
                "Forward",
                "Always ×1",
                "Conditional ×1",
                "Conditional ×2",
                "Local binding",
            ],
            "Exact briefs released",
            5,
        ),
    ]
    for ax, (study, modes, labels, title, total) in zip(axes, specs):
        for i, (profile, model) in enumerate(dual_reads.PROFILES.items()):
            cell = report["profiles"][profile][study]
            values = [
                cell[m]["outcomes"].get("pass", 0)
                if study == "s24"
                else cell[m]["correct"]
                for m in modes
            ]
            y = np.arange(len(labels)) + 0.32 * (i - 0.5)
            bars = ax.barh(
                y, values, height=0.30, color=("#20667c", "#b56329")[i], label=model
            )
            ax.bar_label(bars, padding=2, fontsize=8)
        ax.set(
            yticks=range(len(labels)),
            yticklabels=labels,
            xlim=(0, total + 1.5),
            xlabel=f"Correct / {total} cases",
            xticks=range(0, total + 1, max(1, total // 4)),
            title=title,
        )
        ax.invert_yaxis()
        ax.spines[["top", "right", "left"]].set_visible(False)
    handles, labels = axes[0].get_legend_handles_labels()
    axes[0].set_xlabel(
        "Correct / 12 scheduled cases\nGPT-6 English check had one timeout"
    )
    fig.legend(handles, labels, loc="outside lower center", ncols=2, frameon=False)
    fig.suptitle("Input gates on matched, read-only tasks", fontsize=15)
    fig.savefig(path, dpi=160)
    plt.close(fig)


def plot_transfer(report, path, encoder):
    import matplotlib.pyplot as plt
    import numpy as np

    fig, (left, right) = plt.subplots(1, 2, figsize=(9.4, 3.9), layout="constrained")
    labels = ["English", "Clarified English", "Compact gate"]
    modes = ("english", "clarified", "compact")
    y = np.arange(len(modes))
    for i, (profile, model) in enumerate(dual_reads.PROFILES.items()):
        cells = report["profiles"][profile]["s27"]
        values = [cells[m]["transfer"]["exact"] for m in modes]
        bars = left.barh(
            y + (i - 0.5) * 0.30,
            values,
            height=0.28,
            color=("#20667c", "#b56329")[i],
            label=model,
        )
        left.bar_label(bars, padding=3)
    planned = gate_transfer.grid(None)
    sizes = [
        sum(
            text_size(encoder, r)
            for r in planned
            if r["arm"] == m and r["case"] != "diamond"
        )
        / 6
        for m in modes
    ]
    bars = right.barh(y, sizes, height=0.55, color="#526675")
    right.bar_label(bars, fmt="%.1f", padding=3)
    for ax in (left, right):
        ax.set_yticks(y, labels)
        ax.invert_yaxis()
        ax.spines[["top", "right", "left"]].set_visible(False)
    left.set(xlabel="Exact result / 6 new graphs", xticks=range(7), xlim=(0, 7))
    right.set(xlabel="Mean task input tokens per graph", xlim=(0, max(sizes) * 1.17))
    handles, names = left.get_legend_handles_labels()
    fig.legend(handles, names, loc="outside lower center", ncols=2, frameon=False)
    fig.suptitle("Can the shorter recursive gate transfer?", fontsize=15)
    fig.savefig(path, dpi=160)
    plt.close(fig)


if __name__ == "__main__":
    import tiktoken

    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("--verify-raw", action="store_true")
    args = cli.parse_args()
    encoder = tiktoken.get_encoding("o200k_base")
    result = make(encoder, args.verify_raw)
    path = handoff.ROOT / "results/input-gates.json"
    with path.open("w", encoding="utf-8", newline="\n") as f:
        json.dump(result, f, ensure_ascii=False, indent=2)
        f.write("\n")
    plot(result, handoff.ROOT / "docs/figures/input-gates.png")
    plot_transfer(result, handoff.ROOT / "docs/figures/gate-transfer.png", encoder)
    print(result["physical"])
    from design_findings import findings, gate_comparisons, transfer_components

    try:
        summary = (
            findings(gate_comparisons(result)) + "\n\n" + transfer_components(result)
        )
    except ValueError as exc:
        print(f"Design comparison deferred. {exc}")
    else:
        import sys

        sys.stdout.flush()
        sys.stdout.buffer.write((summary + "\n").encode("utf-8"))
