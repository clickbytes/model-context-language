"""Prepare offline comparison grids. Only the messages field is model-facing."""

import argparse
from collections import defaultdict
from itertools import permutations
import json
from pathlib import Path
import sys

import gate_transfer
from handoff_design import messages

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "vendor/prompt-syntax-operators"))
from prompt_operators import Annotation, parse_line  # noqa: E402


ENUM = '"stop":"pass|ask|budget|cycle|limit"'
FREE = '"stop":"reason"'
PACKET = "Claim: all samples passed. Table A: 9 passed, 1 failed. Table B: 10 passed, 0 failed."
LEGEND = (
    "[verify] or [?=] gives a supported, contradicted or unresolved verdict. "
    "[evidence 2: SOURCE] or [^^(SOURCE)] checks the claim against SOURCE. "
    "[brief 2: N words] or [..N] keeps the decisive support within N words."
)


def stop_codes():
    rows = []
    for r in gate_transfer.grid(None):
        if r["case"] == "diamond" or r["arm"] == "clarified":
            continue
        meta, packet = (m["content"] for m in r["messages"])
        original = ENUM if r["arm"] == "english" else FREE
        if meta.count(original) != 1:
            raise ValueError(f"{r['id']}: cannot isolate the output example")
        for label, code in (("enum", ENUM), ("free", FREE)):
            rows.append(
                dict(
                    id=f"{r['case']}-{r['arm']}-{label}",
                    case=r["case"],
                    wording=r["arm"],
                    contract=label,
                    archived_s27_arm=r["arm"] if code == original else None,
                    messages=messages(meta.replace(original, code), packet),
                    key=r["key"],
                )
            )
    return rows


def clusters():
    rows = []
    for source, verdict, support in (
        ("Table A", "contradicted", "one failure"),
        ("Table B", "supported", "all ten passed"),
    ):
        key = dict(source=source, verdict=verdict, decisive_fact=support, max_words=12)
        english = (
            f"Assess whether the claim is supported, contradicted or unresolved using {source}. "
            "Name the source and give the decisive fact in at most 12 words."
        )
        rows.append(
            dict(
                id=f"{source[-1]}-english",
                style="english",
                messages=messages(english, PACKET),
                key=key,
            )
        )
        spells = {
            "named": ("[verify]", f"[evidence 2: {source}]", "[brief 2: 12 words]"),
            "ascii": ("[?=]", f"[^^({source})]", "[..12]"),
        }
        expected = {
            Annotation("verify"),
            Annotation("evidence", 2, source),
            Annotation("brief", 2, 12),
        }
        for style, ops in spells.items():
            for order in permutations(range(3)):
                suffix = "".join(ops[i] for i in order)
                directive = (
                    "Assess the claim. Name the source and give the decisive fact. "
                    + suffix
                )
                if parse_line(directive).annotations != expected:
                    raise ValueError(f"Different operator meaning for {suffix}")
                rows.append(
                    dict(
                        id=f"{source[-1]}-{style}-" + "".join(map(str, order)),
                        style=style,
                        order=order,
                        messages=messages(directive + "\n\n" + LEGEND, PACKET),
                        key=key,
                    )
                )
    return rows


if __name__ == "__main__":
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("grid", choices=("stop-codes", "clusters"))
    cli.add_argument(
        "--summary",
        action="store_true",
        help="Count complete L0 + L1 tokens with o200k_base.",
    )
    args = cli.parse_args()
    rows = stop_codes() if args.grid == "stop-codes" else clusters()
    if args.summary:
        import tiktoken

        enc = tiktoken.get_encoding("o200k_base")
        sizes = defaultdict(list)
        for r in rows:
            arm = (
                r["style"]
                if args.grid == "clusters"
                else f"{r['wording']}/{r['contract']}"
            )
            sizes[arm].append(sum(len(enc.encode(m["content"])) for m in r["messages"]))
        for arm, tokens in sizes.items():
            print(
                f"{arm}: {len(tokens)} assignments, {min(tokens)}..{max(tokens)} task tokens, "
                f"mean {sum(tokens) / len(tokens):.2f}"
            )
    else:
        for row in rows:
            print(json.dumps(row, ensure_ascii=True))
