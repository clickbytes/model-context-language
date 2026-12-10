"""Exhaustive R3 retention matrix for the two reads on short ordered event histories."""

import argparse
from collections import defaultdict
from itertools import product
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
EVENTS = tuple(product(("OK", "WAIT"), ("A", "B")))
READS = ("last", "qualified", "both")


def packets(rows):
    eligible = [i for i, row in enumerate(rows) if row[0] == "OK"]
    latest = len(rows) - 1 if rows else None
    confirmed = eligible[-1] if eligible else None
    positions = sorted({i for i in (latest, confirmed) if i is not None})
    last_value = rows[latest][1] if latest is not None else None
    confirmed_value = rows[confirmed][1] if confirmed is not None else None
    return {
        "last_value": last_value,
        "suffix_1": rows[-1:],
        "suffix_2": rows[-2:],
        "suffix_3": rows[-3:],
        "full": rows,
        "qualified_only": [rows[i] for i in eligible],
        "last_qualified_row": rows[confirmed : confirmed + 1]
        if confirmed is not None
        else [],
        "witness_positions_only": positions,
        "witness_values_only": [rows[i][1] for i in positions],
        "witness_rows": [rows[i] for i in positions],
        "materialized_answers": [last_value, confirmed_value],
    }


def encode(value):
    return json.dumps(value, separators=(",", ":"), ensure_ascii=False)


def report(encoder):
    groups = defaultdict(lambda: defaultdict(list))
    deferred = defaultdict(lambda: defaultdict(list))
    deferred_reads = ("last", "last_OK", "last_WAIT", "all_three")
    for length in range(5):
        for rows in product(EVENTS, repeat=length):
            last = rows[-1][1] if rows else None
            qualified = next(
                (v for status, v in reversed(rows) if status == "OK"), None
            )
            saved = packets(rows)
            for name, packet in saved.items():
                groups[name][encode(packet)].append(
                    (rows, (last, qualified, (last, qualified)))
                )
            latest_per_status = {status: i for i, (status, _) in enumerate(rows)}
            waiting = next(
                (v for status, v in reversed(rows) if status == "WAIT"), None
            )
            keys = (last, qualified, waiting)
            variants = {
                name: saved[name] for name in ("suffix_2", "witness_rows", "full")
            }
            variants["last_per_status"] = [
                rows[i] for i in sorted(latest_per_status.values())
            ]
            for name, packet in variants.items():
                deferred[name][encode(packet)].append((rows, (*keys, keys)))
    return {
        "max_length": 4,
        "events": EVENTS,
        "reads": READS,
        "matrix": summarize(groups, READS, encoder),
        "deferred_reads": deferred_reads,
        "deferred_matrix": summarize(deferred, deferred_reads, encoder),
    }


def summarize(groups, reads, encoder):
    matrix = {}
    for name, classes in groups.items():
        counts = dict.fromkeys(reads, 0)
        examples = {}
        tokens = worlds = 0
        for wire, members in classes.items():
            worlds += len(members)
            tokens += len(members) * len(encoder.encode(wire))
            for j, read in enumerate(reads):
                first_rows, first_keys = members[0]
                mismatch = next(
                    (
                        (rows, keys[j])
                        for rows, keys in members
                        if keys[j] != first_keys[j]
                    ),
                    None,
                )
                if mismatch is None:
                    counts[read] += len(members)
                elif read not in examples:
                    examples[read] = {
                        "same_packet": json.loads(wire),
                        "histories": [first_rows, mismatch[0]],
                        "different_keys": [first_keys[j], mismatch[1]],
                    }
        matrix[name] = {
            "worlds": worlds,
            "distinct_packets": len(classes),
            "unambiguous": counts,
            "mean_payload_tokens": tokens / worlds,
            "counterexamples": examples,
        }
    return matrix


def plot(data, dest):
    import matplotlib.pyplot as plt

    labels = {
        "last_value": "Last value",
        "suffix_1": "Last row",
        "suffix_2": "Last two rows",
        "suffix_3": "Last three rows",
        "full": "Full history",
        "qualified_only": "All qualifying rows",
        "last_qualified_row": "Last qualifying row",
        "witness_positions_only": "Positions of witness rows",
        "witness_values_only": "Values of witness rows",
        "witness_rows": "Complete witness rows",
        "materialized_answers": "Host-computed pair",
    }
    cells = [data["matrix"][name] for name in labels]
    fig, (left, right) = plt.subplots(
        1,
        2,
        figsize=(9.5, 5.2),
        layout="constrained",
        gridspec_kw={"width_ratios": [1.4, 1]},
    )
    fractions = [[c["unambiguous"][q] / c["worlds"] for q in READS] for c in cells]
    left.imshow(fractions, vmin=0, vmax=1, cmap="Blues", aspect="auto")
    for y, row in enumerate(cells):
        for x, q in enumerate(READS):
            left.text(
                x,
                y,
                str(row["unambiguous"][q]),
                va="center",
                ha="center",
                color="white" if fractions[y][x] > 0.6 else "black",
            )
    left.set_xticks(range(3), ["Last", "Qualified", "Both"])
    left.set_yticks(range(len(labels)), labels.values())
    left.set_title("Unambiguous histories out of 341")
    right.barh(
        range(len(cells)),
        [r["mean_payload_tokens"] for r in cells],
        height=0.55,
        color="#286c73",
    )
    right.set(
        ylim=(len(cells) - 0.5, -0.5),
        yticks=[],
        xlim=(0, 23),
        xlabel="Mean L1 tokens (o200k_base)",
    )
    for i, row in enumerate(cells):
        val = row["mean_payload_tokens"]
        right.text(val + 0.25, i, f"{val:.1f}", va="center")
    right.set_title("Transmitted payload")
    for ax in (left, right):
        ax.spines[:].set_visible(False)
        ax.tick_params(length=0)
    fig.savefig(dest, dpi=160)
    plt.close(fig)


if __name__ == "__main__":
    import tiktoken

    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument(
        "--output", type=Path, default=ROOT / "results/dual-read-retention.json"
    )
    cli.add_argument("--figure", type=Path)
    args = cli.parse_args()
    data = report(tiktoken.get_encoding("o200k_base"))
    args.output.write_text(
        json.dumps(data, indent=2) + "\n", encoding="utf-8", newline="\n"
    )
    if args.figure:
        plot(data, args.figure)
    for name, cell in data["matrix"].items():
        print(
            name, *cell["unambiguous"].values(), round(cell["mean_payload_tokens"], 3)
        )
