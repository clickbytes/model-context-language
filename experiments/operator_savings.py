"""Offline spelling × grouping × batch-size comparison with one used-only legend."""

import argparse
from collections import defaultdict
from dataclasses import dataclass
from importlib.metadata import version
import json
from pathlib import Path
import sys

from handoff_design import messages

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "vendor/prompt-syntax-operators"))
from prompt_operators import Annotation, parse_line  # noqa: E402


@dataclass(frozen=True)
class Rule:
    level: int
    named: str
    ascii: str
    english: str
    placeholder: str = ""

    def render(self, spelling, value):
        return getattr(self, spelling).format(v=value)

    def legend(self):
        return (
            self.render("named", self.placeholder)
            + " or "
            + self.render("ascii", self.placeholder)
            + ": "
            + self.render("english", self.placeholder)
        )


RULES = {
    "verify": Rule(
        1, "[verify]", "[?=]", "Give a supported, contradicted or unresolved verdict."
    ),
    "evidence": Rule(
        2, "[evidence 2: {v}]", "[^^({v})]", "Check claims against {v}.", "SOURCE"
    ),
    "brief": Rule(
        2,
        "[brief 2: {v} words]",
        "[..{v}]",
        "Keep decisive support within {v} words.",
        "N",
    ),
    "depth": Rule(2, "[depth 2]", "[???]", "Explain the mechanism."),
    "explore": Rule(
        2,
        "[explore 2: {v} options]",
        "[~~{v}]",
        "Compare {v} options. Flag any shortfall.",
        "N",
    ),
    "priority": Rule(
        2, "[priority 2]", "[!!]", "Give this directive high local priority."
    ),
}
VERIFY = (("verify", None),)
EVIDENCE = (("evidence", "Table A"),)
BRIEF = (("brief", 12),)
DEPTH = (("depth", None),)
EXPLORE = (("explore", 2),)
PRIORITY = (("priority", None),)

# Each pattern cycles in order within one job. Priority has peers in the mixed workload.
WORKLOADS = {
    "verify": (VERIFY,),
    "evidence": (EVIDENCE,),
    "brief": (BRIEF,),
    "depth": (DEPTH,),
    "explore": (EXPLORE,),
    "verify-evidence-brief": (VERIFY + EVIDENCE + BRIEF,),
    "mixed": (
        VERIFY + EVIDENCE + BRIEF,
        DEPTH,
        EXPLORE + PRIORITY,
        VERIFY + (("evidence", "Table B"), ("brief", 20)),
    ),
    # Distinct output slots alternate a source and grant 8..23 words.
    "individual-caps": tuple(
        VERIFY
        + (("evidence", "Table A" if i % 2 == 0 else "Table B"), ("brief", 8 + i))
        for i in range(16)
    ),
}
SPELLINGS = ("english", "named", "ascii")
LAYOUTS = ("per_case", "grouped")
SIZES = tuple(range(1, 17))
HEADER = "Return one result per case in input order."


def identifiers(n):
    return [f"C{i:02d}" for i in range(1, n + 1)]


def packet(n):
    ids = identifiers(n)
    lines = [
        "Each case claims all units passed. Available responses: release, retest.",
        "Columns: case, passed, failed.",
    ]
    for j, name in enumerate(("Table A", "Table B")):
        lines.append(name)
        for i, ident in enumerate(ids, 1):
            failed = (i + j) % 2
            lines.append(f"{ident},{8 + i - failed},{failed}")
    return "\n".join(lines)


def assignments(workload, n):
    if n not in SIZES:
        raise ValueError(f"batch size must be in {SIZES}")
    pattern = WORKLOADS[workload]
    return [
        (ident, pattern[i % len(pattern)]) for i, ident in enumerate(identifiers(n))
    ]


def prompt(workload, n, spelling, layout):
    items = assignments(workload, n)
    if spelling not in SPELLINGS or layout not in LAYOUTS:
        raise ValueError("unsupported spelling or layout")
    if layout == "grouped":
        groups = defaultdict(list)
        for ident, rules in items:
            groups[rules].append(ident)
        directives = [
            ("every case" if len(ids) == n else ", ".join(ids), rules)
            for rules, ids in groups.items()
        ]
    else:
        directives = items
    lines = [HEADER]
    for target, rules in directives:
        parts = [RULES[name].render(spelling, value) for name, value in rules]
        body = "Review " + target + "."
        line = body + " " + (" " if spelling == "english" else "").join(parts)
        if spelling != "english":
            expected = {Annotation(name, RULES[name].level, val) for name, val in rules}
            actual = parse_line(line)
            if actual.body != body or actual.annotations != expected:
                raise ValueError(f"Incorrect operator binding for {line}")
        lines.append(line)
    base = "\n".join(lines)
    families = {name for _, rules in items for name, _ in rules}
    legend = "\n".join(
        rule.legend() for name, rule in RULES.items() if name in families
    )
    system = base if spelling == "english" else base + "\n\n" + legend
    return messages(system, packet(n)), base


def strict_crossing(control, candidate):
    wins = [b < a for a, b in zip(control, candidate, strict=True)]
    return {
        "first": next(
            (n for n, wins_here in zip(SIZES, wins, strict=True) if wins_here), None
        ),
        "sustained_through_16_from": next(
            (n for i, n in enumerate(SIZES) if all(wins[i:])), None
        ),
    }


def report(encoder):
    def size(text):
        return len(encoder.encode(text))

    result = {
        "measurement": "Application input tokens summed over complete L0 and L1 messages.",
        "encoding": "o200k_base",
        "tiktoken_version": version("tiktoken"),
        "sizes": list(SIZES),
        "key": "Each vector follows sizes. A crossing requires strictly fewer total tokens; null means none observed.",
        "scope": "Synthetic inspection cases. Each table row has a distinct case ID. "
        "Used-family bilingual legend included once per operator L0. "
        "Grouped English and grouped operator renderings factor identical obligations. "
        "Best English means the cheaper of these two specified text layouts. "
        "Separate parameter-table encodings could change this comparison. "
        "Total input measures a single request; answer correctness, output, caching, "
        "client framing, retries and multi-call research costs are unmeasured.",
        "payload_tokens": [size(packet(n)) for n in SIZES],
        "workloads": {},
    }
    for workload, pattern in WORKLOADS.items():
        layouts = {}
        for layout in LAYOUTS:
            totals = {}
            marginals = {}
            for spelling in SPELLINGS:
                counts, legend = [], []
                for n in SIZES:
                    msgs, base = prompt(workload, n, spelling, layout)
                    system_tokens = size(msgs[0]["content"])
                    counts.append(system_tokens + result["payload_tokens"][n - 1])
                    legend.append(system_tokens - size(base))
                totals[spelling] = counts
                marginals[spelling] = legend
            layouts[layout] = {
                "full_input_tokens": totals,
                "incremental_legend_tokens": marginals,
                "versus_matched_english": {
                    s: strict_crossing(totals["english"], totals[s])
                    for s in ("named", "ascii")
                },
            }
        best = {
            s: list(
                map(
                    min,
                    zip(
                        *(layouts[layout]["full_input_tokens"][s] for layout in LAYOUTS)
                    ),
                )
            )
            for s in SPELLINGS
        }
        result["workloads"][workload] = {
            "repeating_pattern": pattern,
            "layouts": layouts,
            "best_layout_versus_best_english": {
                s: strict_crossing(best["english"], best[s]) for s in ("named", "ascii")
            },
        }
    return result


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    group = parser.add_mutually_exclusive_group()
    group.add_argument(
        "--write", action="store_true", help="Refresh results/operator-savings.json."
    )
    group.add_argument(
        "--preview",
        choices=WORKLOADS,
        help="Print all six message variants for one workload.",
    )
    parser.add_argument(
        "--n", type=int, choices=SIZES, default=4, help="Number of cases for --preview."
    )
    args = parser.parse_args()
    if args.preview:
        for layout in LAYOUTS:
            for spelling in SPELLINGS:
                msgs, _ = prompt(args.preview, args.n, spelling, layout)
                print(json.dumps(dict(layout=layout, spelling=spelling, messages=msgs)))
        return
    import tiktoken

    result = report(tiktoken.get_encoding("o200k_base"))
    if args.write:
        path = ROOT / "results/operator-savings.json"
        path.write_text(
            json.dumps(result, indent=2) + "\n", encoding="utf-8", newline="\n"
        )
    print(
        "Workload | per-case first cheaper (named / ASCII) | best layout vs best English (named / ASCII)"
    )
    for label, workload in result["workloads"].items():
        direct = workload["layouts"]["per_case"]["versus_matched_english"]
        best = workload["best_layout_versus_best_english"]
        print(
            f"{label} | {direct['named']['first']} / {direct['ascii']['first']} | "
            f"{best['named']['first']} / {best['ascii']['first']}"
        )


if __name__ == "__main__":
    main()
