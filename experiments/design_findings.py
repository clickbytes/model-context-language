"""Print design decisions from archived reports. --write also refreshes the README and figure."""

import argparse
from dataclasses import dataclass
import json
from pathlib import Path
import sys

ROOT = Path(__file__).resolve().parents[1]
PROFILES = ("luna6", "luna56")
BEGIN = "<!-- measured-design-findings -->"
END = "<!-- /measured-design-findings -->"


@dataclass(frozen=True)
class Arm:
    correct: int
    cases: int
    cost: float


def reports():
    return [
        json.loads((ROOT / "results" / name).read_bytes())
        for name in (
            "dual-read-followup.json",
            "s20-portfolio.json",
            "input-gates.json",
        )
    ]


def comparisons(reads, portfolios, gates):
    results = {"S15": [], "S20": []}
    for profile in PROFILES:
        matrix = reads["studies"]["s15"][profile]["matrix"]
        row = []
        for mode, calls in (("split", 2), ("qualified_first", 1)):
            c = matrix["instructions/" + mode]
            if (
                not c["jobs"]
                or c["jobs"] * calls != c["transport_usage"]["calls"]
                or c["transport_usage"]["missing_usage"]
            ):
                raise ValueError(f"Incomplete S15 evidence on {profile}")
            row.append(
                Arm(c["correct_jobs"], c["jobs"], c["application_input"] / c["jobs"])
            )
        results["S15"].append(row)
        row = []
        for mode in ("standard", "notation"):
            c = portfolios["profiles"][profile]["cells"]["portfolio"][mode]
            if (
                c["transport"]["calls"] != c["scheduled"]
                or c["transport"]["missing_usage"]
            ):
                raise ValueError(f"Incomplete S20 evidence on {profile}")
            row.append(
                Arm(
                    c["scores"].get("correct", 0),
                    c["scheduled"],
                    portfolios["application_tokens"]["portfolio"][mode]["mean_l0_l1"],
                )
            )
        results["S20"].append(row)
    return {**results, **gate_comparisons(gates)}


def gate_comparisons(gates):
    results = {"S27": [], "S28": []}
    for profile in PROFILES:
        row = []
        for mode in ("english", "compact"):
            c = gates["profiles"][profile]["s27"][mode]
            fresh = {r["case"]: r for r in c["cases"] if r["case"] != "diamond"}
            n = c["transfer"]["cases"]
            if (
                len(fresh) != n
                or not n
                or any(r["state"] in ("unsent", "transport") for r in fresh.values())
            ):
                raise ValueError(f"Incomplete S27 transfer evidence on {profile}")
            row.append(
                Arm(
                    sum(r["exact"] for r in fresh.values()),
                    n,
                    c["transfer"]["usage"]["task_input_tokens"] / n,
                )
            )
        results["S27"].append(row)
        row = []
        for mode in ("always", "changed"):
            c = gates["profiles"][profile]["s28"][mode]
            if not c["cases"] or any(r["state"] == "missing" for r in c["cases"]):
                raise ValueError(f"Incomplete S28 routing evidence on {profile}")
            row.append(Arm(c["exact"], len(c["cases"]), c["usage"]["calls"]))
        results["S28"].append(row)
    return results


def decision(pairs):
    if not pairs or any(a.cases != b.cases or a.cases <= 0 for a, b in pairs):
        raise ValueError("The arms must cover equally many cases on each profile")
    if all(b.correct >= a.correct and b.cost < a.cost for a, b in pairs):
        return "Carry the lower-cost variant forward for this task."
    if all(b.correct == a.correct and b.cost == a.cost for a, b in pairs):
        return "Both arms have the same measured accuracy and cost."
    if all(b.correct >= a.correct and b.cost <= a.cost for a, b in pairs):
        return "Carry the variant forward at equal or lower cost."
    if all(b.correct <= a.correct and b.cost >= a.cost for a, b in pairs):
        return "Keep the reference at equal or lower cost."
    if all(b.correct > a.correct and b.cost > a.cost for a, b in pairs):
        return "Test the quality gain against the extra input cost."
    if all(b.correct < a.correct for a, b in pairs):
        return "Keep the reference for this task and revise the variant."
    return "Keep both arms for another matched comparison."


STUDIES = {
    "S15": (
        "Two reads of one history",
        "Separate → bundled `LAST` queries",
        "tokens/job",
        "dual-read-continuation.pl.md",
    ),
    "S20": (
        "Choose a portfolio",
        "English → `SUBSETS / BEST`",
        "tokens/job",
        "complexity-series.pl.md",
    ),
    "S27": (
        "Traverse a graph",
        "English → compact `[gate tree]`",
        "tokens/job",
        "input-gates.pl.md",
    ),
    "S28": (
        "Review an owner revision",
        "Every revision → new owner note",
        "calls/set",
        "input-gates.pl.md",
    ),
}


def findings(data):
    lines = [
        "| Task and comparison | Exact jobs, reference → variant | Cost, reference → variant | Design decision |",
        "|---|---|---|---|",
    ]
    for study, pairs in data.items():
        task, modes, unit, source = STUDIES[study]
        scores = [f"{a.correct}/{a.cases} → {b.correct}/{b.cases}" for a, b in pairs]
        costs = [
            f"{a.cost:g} → {b.cost:g}"
            if unit == "calls/set"
            else f"{a.cost:.2f} → {b.cost:.2f}"
            for a, b in pairs
        ]
        score_text = (
            scores[0] + " on both"
            if scores[0] == scores[1]
            else "<br>".join(
                f"{profile}: {score}"
                for profile, score in zip(("GPT-6", "GPT-5.6"), scores)
            )
        )
        cost_text = " / ".join(dict.fromkeys(costs))
        lines.append(
            f"| **{task}** · {modes} | {score_text} | {cost_text} {unit} | "
            f"{decision(pairs)} [{study}](results/{source}) |"
        )
    return "\n".join(lines)


def transfer_components(gates):
    patches, stops = [], []
    for profile in PROFILES:
        rows = [
            r
            for r in gates["profiles"][profile]["s27"]["compact"]["cases"]
            if r["case"] != "diamond"
        ]
        patches.append(f"{sum(r['patches'] for r in rows)}/{len(rows)}")
        stops.append(f"{sum(r['stop'] for r in rows)}/{len(rows)}")
    return (
        f"On the S27 transfer graphs, compact `[gate tree]` produced the exact patch list on "
        f"{patches[0]} (GPT-6 Luna) and {patches[1]} (GPT-5.6 Luna). The exact stop code scored "
        f"{stops[0]} and {stops[1]}, respectively."
    )


def readme_text(text, block):
    if text.count(BEGIN) != 1 or text.count(END) != 1:
        raise ValueError("Expected one generated findings section in README.md")
    before, _, rest = text.partition(BEGIN)
    _, marker, after = rest.partition(END)
    if not marker:
        raise ValueError("Findings markers are out of order")
    return before + BEGIN + "\n\n" + block + "\n\n" + END + after


if __name__ == "__main__":
    cli = argparse.ArgumentParser(description=__doc__)
    mode = cli.add_mutually_exclusive_group()
    mode.add_argument("--write", action="store_true")
    mode.add_argument("--check", action="store_true")
    args = cli.parse_args()
    reads, portfolios, gates = reports()
    data = comparisons(reads, portfolios, gates)
    block = findings(data) + "\n\n" + transfer_components(gates)
    if args.write or args.check:
        path = ROOT / "README.md"
        previous = path.read_text(encoding="utf-8")
        updated = readme_text(previous, block)
        if args.check and previous != updated:
            sys.exit("Stale findings in README.md")
        if args.write:
            from design_figure import render

            render(data["S27"], ROOT / "docs/figures/operator-design.png")
            if previous != updated:
                path.write_text(updated, encoding="utf-8")
    else:
        sys.stdout.buffer.write((block + "\n").encode("utf-8"))
