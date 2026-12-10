"""S16/S17: search metaprompt clause order with a fixed, explicit two-column predicate."""

import argparse
from itertools import permutations, product
import json

import compact_confirmation as incumbent
import dual_reads as run
import handoff
from handoff_design import messages
from permutation_trial import compact

BASIS = ("Zero-based columns.", "0-based.")
FILTER = (
    "Last row where [{s}]={label} → [{d}].",
    "Last [{s}]={label} → [{d}].",
    "last([{s}]=={label})[{d}].",
)
OUTPUT = ("JSON scalar or null.", "JSON scalar/null.")
ORDERS = tuple(permutations(("basis", "filter", "output")))
# (case, status position, label, rows in canonical status/value order, key)
DEV = [
    ("embedded", 0, "OK", [("OK", "A2"), ("NOT_OK", "OK")], "A2"),
    ("swapped", 1, "OK", [("OK", "A2"), ("NOT_OK", "OK")], "A2"),
    ("no-label", 0, "SET", [("RESET", "SET"), ("PENDING", "SET")], None),
    ("typed", 1, "SET", [("SET", False), ("PENDING", 0)], False),
    ("clock", 0, "LOCKED", [("LOCKED", "19:55"), ("LOCKED", "04:20"), ("PENDING", "23:15")], "04:20"),
    ("id", 1, "OK", [("OK", "0010"), ("ok", "0011")], "0010"),
    ("zero", 0, "ACCEPTED", [("ACCEPTED", 0), ("OPEN", 42)], 0),
    ("empty", 1, "OK", [], None),
]
FRESH = [
    ("literal-quote", 1, 'A"B', [('A"B', "000"), ("WAIT", 'A"B')], "000"),
    ("unicode", 0, "GOTOWE", [("gotowe", "N"), ("GOTOWE", "żółty"), ("WAIT", "GOTOWE")], "żółty"),
    ("leading", 1, "DONE", [("NOT_DONE", "02"), ("DONE", "007"), ("UNDONE", "000")], "007"),
    ("equalish", 0, "YES", [("YES", True), ("NO", 1)], True),
    ("negative", 0, "PASS", [("PASS", -4), ("MAY_PASS", 0)], -4),
    ("two-accepted", 1, "BOOKED", [("BOOKED", "22:50"), ("BOOKED", "00:20"), ("UNBOOKED", "23:50")], "00:20"),
    ("only-no", 0, "OK", [("OKAY", 12), ("NO", "OK")], None),
    ("empty-again", 1, "YES", [], None),
]


def system(lex, order, status, label):
    a, b, c = lex
    clauses = {
        "basis": BASIS[a],
        "filter": FILTER[b].format(s=status, d=1 - status, label=json.dumps(label)),
        "output": OUTPUT[c],
    }
    return " ".join(clauses[name] for name in order)


def enumerate_costs(encoder):
    # All historical S4 inputs use the same label and status column; this is a text-only search.
    rows = []
    for lex in product(range(len(BASIS)), range(len(FILTER)), range(len(OUTPUT))):
        sizes = [len(encoder.encode(system(lex, order, 0, "CONFIRMED"))) for order in ORDERS]
        rows.append({"lex": lex, "order_tokens": sizes})
    best = min(rows, key=lambda r: (sum(r["order_tokens"]), max(r["order_tokens"]), r["lex"]))
    return {"renderings": len(rows) * len(ORDERS), "selected_lex": best["lex"], "vocabulary_costs": rows}


def fixture(study, case, status, label, canonical, key, arm, sys_text, split):
    expected = next((v for s, v in reversed(canonical) if s == label), None)
    if compact(expected) != compact(key):
        raise ValueError(f"{case}: inconsistent handwritten key")
    data = compact([[s, v] if status == 0 else [v, s] for s, v in canonical])
    return dict(
        id=f"{study}-{case}-{arm}",
        case=case,
        arm=arm,
        split=split,
        key=key,
        messages=messages(sys_text, data),
    )


def screen(lex):
    rows = []
    for name, status, label, pairs, key in DEV:
        rows.append(
            fixture(
                "s16",
                name,
                status,
                label,
                pairs,
                key,
                "incumbent",
                incumbent.prompt("notation", status, label),
                "dev",
            )
        )
        for i, order in enumerate(ORDERS):
            rows.append(
                fixture(
                    "s16", name, status, label, pairs, key, str(i), system(lex, order, status, label), "dev"
                )
            )
    return rows


def choose(encoder):
    lex = enumerate_costs(encoder)["selected_lex"]
    base = screen(lex)
    scores = {p: run.replay("s16", p, base, handoff.read(run.path("s16", p))) for p in run.PROFILES}
    rank = []
    for i, order in enumerate(ORDERS):
        rows = {p: [x for x in hits if x[0]["arm"] == str(i)] for p, hits in scores.items()}
        counts = [sum(x[2] == "correct" for x in hits) for hits in rows.values()]
        # Scheduled L0 size is independent of whether transport completed.
        l0 = sum(len(encoder.encode(r["messages"][0]["content"])) for r in base if r["arm"] == str(i))
        rank.append((-min(counts), -sum(counts), l0, i))
    best = min(rank)
    return {"lex": lex, "order": best[3], "perfect_screen_both": best[0] == -len(DEV)}


def reserved(candidate):
    lex, order = candidate["lex"], ORDERS[candidate["order"]]
    rows = []
    for r in incumbent.schedule():
        if (r["split"], r["arm"]) != ("historical", "notation"):
            continue
        sys_text = system(lex, order, 0, "CONFIRMED")
        rows.append(
            dict(
                id=f"s17-old-{r['case']}",
                case=r["case"],
                arm="selected",
                split="historical",
                key=r["key"],
                messages=messages(sys_text, r["messages"][1]["content"]),
            )
        )
    for name, status, label, pairs, key in FRESH:
        for arm, sys_text in (
            ("selected", system(lex, order, status, label)),
            ("incumbent", incumbent.prompt("notation", status, label)),
        ):
            rows.append(fixture("s17", name, status, label, pairs, key, arm, sys_text, "fresh"))
    return rows


if __name__ == "__main__":
    import tiktoken

    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("study", choices=("s16", "s17"))
    cli.add_argument("command", choices=("collect", "replay"))
    args = cli.parse_args()
    encoder = tiktoken.get_encoding("o200k_base")
    rows = (
        screen(enumerate_costs(encoder)["selected_lex"]) if args.study == "s16" else reserved(choose(encoder))
    )
    if args.command == "collect":
        run.collect(args.study, rows)
    else:
        from collections import Counter

        for p in run.PROFILES:
            print(
                p,
                Counter(
                    (r["arm"], r["split"], g)
                    for r, _, g in run.replay(args.study, p, rows, handoff.read(run.path(args.study, p)))
                ),
            )
