"""Rebuild S8–S17 keys from delivered L1 and independently audit each physical attempt."""

import argparse
from collections import Counter
import json

import compact_confirmation
import dual_permutations
import dual_reads
import guarded_last
import handoff
import note_permutations
import paired_read_programs
import selector_clause_order
import witness_transfer


def json_equal(a, b):
    return json.dumps(a, sort_keys=True) == json.dumps(b, sort_keys=True)


def read(rows, dest, mask=None):
    selected = None
    for row in rows:
        if mask is None or row[mask[0]] == mask[1]:
            selected = row[dest]
    return selected


def key(study, assignment, payload):
    r = assignment
    if study == 8:
        return read(payload, 1, (0, "CONFIRMED"))
    if study in (9, 10):
        layout = r["layout"]
        rule = (
            (layout.index("status"), r["label"]) if r["mode"] == "qualified" else None
        )
        return read(payload, layout.index(r["field"]), rule)
    if study == 11:
        texts = {
            "I confirm this slot. It is final.",
            "This slot is booked. Use it for the run.",
            "Approved for production. Use the quantity on this row.",
        }
        col = r["layout"].index("note")
        candidates = payload
        if r["arm"] == "literal":
            candidates = [row for row in payload if "confirm" in row[col].casefold()]
        elif r["arm"] != "last":
            candidates = [row for row in payload if row[col] in texts]
        return read(candidates, r["layout"].index("value"))
    if study == 12:
        _, layout_id, field, _, _ = next(
            x for x in guarded_last.CASES if x[0] == r["case"]
        )
        layout = dual_permutations.LAYOUTS[layout_id]
        mask = (layout.index("status"), "OK") if r["mode"] == "qualified" else None
        return read(payload, layout.index(field), mask)
    if study in (14, 15):
        design = (
            paired_read_programs.DEVELOPMENT
            if study == 14
            else paired_read_programs.RESERVED
        )
        _, label, _, fields, _ = next(x for x in design if x[0] == r["case"])
        layout = paired_read_programs.LAYOUTS[r["layout_idx"]]
        single = read(payload, layout.index(fields[0]))
        qualified = read(
            payload, layout.index(fields[1]), (layout.index("status"), label)
        )
        return {
            "last": single,
            "qualified": qualified,
            "last_first": [single, qualified],
            "qualified_first": [qualified, single],
        }[r["package"]]
    if study == 18:
        index, fixture = next((i, c) for i, c in enumerate(witness_transfer.CASES) if c[0] == r["case"])
        _, label, _, fields, _ = fixture
        layout = paired_read_programs.LAYOUTS[index % 6]
        return [read(payload, layout.index(fields[0])),
                read(payload, layout.index(fields[1]), (layout.index("status"), label))]
    if r["split"] == "historical":
        return read(payload, 1, (0, "CONFIRMED"))
    bank = {
        13: compact_confirmation.FRESH,
        16: selector_clause_order.DEV,
        17: selector_clause_order.FRESH,
    }
    _, pos, label, _, _ = next(x for x in bank[study] if x[0] == r["case"])
    return read(payload, 1 - pos, (pos, label))


def assignments(study, encoder):
    if study == 8:
        return dual_reads.contract_grid()
    if study == 9:
        return dual_permutations.screen()
    if study == 10:
        return dual_permutations.validation(dual_permutations.selection(encoder))
    if study == 11:
        return note_permutations.schedule()
    if study == 12:
        return guarded_last.schedule()
    if study == 13:
        return compact_confirmation.schedule()
    if study == 14:
        return paired_read_programs.screen()
    if study == 15:
        candidate = paired_read_programs.choose(encoder)
        return paired_read_programs.verification(candidate["style"], candidate["order"])
    if study == 16:
        return selector_clause_order.screen(
            selector_clause_order.enumerate_costs(encoder)["selected_lex"]
        )
    if study == 17:
        return selector_clause_order.reserved(selector_clause_order.choose(encoder))
    return witness_transfer.schedule()


def verify_raw(capture, path, threads):
    raw = json.loads(path.read_bytes())
    for name in (
        "id",
        "client",
        "model",
        "effort",
        "messages",
        "answer",
        "usage",
        "item_types",
        "exit_code",
    ):
        if capture[name] != raw[name]:
            raise ValueError(f"{path.stem}: source mismatch on {name}")
    for name, alt in (
        ("wrapper", "instruction_file_text"),
        ("seconds", "elapsed_seconds"),
    ):
        if capture[name] != raw.get(name, raw.get(alt)):
            raise ValueError(f"{path.stem}: source mismatch on {name}")
    thread_ids = [
        e["thread_id"] for e in raw["events"] if e["type"] == "thread.started"
    ]
    if len(thread_ids) != 1 or thread_ids[0] in threads:
        raise ValueError(f"{path.stem}: missing or repeated thread")
    threads.add(thread_ids[0])


def audit(through, with_raw, encoder):
    all_ids = set()
    threads = set()
    totals = {}
    for study in range(8, through + 1):
        label = f"s{study}"
        base = assignments(study, encoder)
        counter = Counter()
        for profile in dual_reads.PROFILES:
            path = dual_reads.path(label, profile)
            grid = {r["id"]: r for r in dual_reads.profiled(label, profile, base)}
            caps = handoff.read(path)
            if len(caps) != len(grid) or {c["id"] for c in caps} != set(grid):
                raise ValueError(
                    f"{label}/{profile}: incomplete or repeated assignments"
                )
            for c in caps:
                ident = c["id"]
                if ident in all_ids:
                    raise ValueError(f"Duplicated physical ID {ident}")
                all_ids.add(ident)
                r = grid[ident]
                handoff.verify_call(
                    c, ident, r["messages"], model=dual_reads.PROFILES[profile]
                )
                expected = key(study, r, json.loads(c["messages"][1]["content"]))
                if not json_equal(expected, r["key"]):
                    raise ValueError(f"{ident}: independently extracted key differs")
                try:
                    correct = json_equal(json.loads(c["answer"]), expected)
                except (TypeError, ValueError):
                    correct = False
                counter["physical"] += 1
                counter["client_exclusions"] += bool(c["error"])
                counter["terminal_correct"] += correct
                counter["strict_correct"] += bool(correct and not c["error"])
                if with_raw:
                    verify_raw(
                        c,
                        handoff.ROOT / ".runs" / path.stem / (ident + ".json"),
                        threads,
                    )
        totals[label] = dict(counter)
    return {
        "studies": totals,
        "distinct_physical_ids": len(all_ids),
        "distinct_raw_threads": len(threads) if with_raw else None,
    }


if __name__ == "__main__":
    import tiktoken

    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("--through", type=int, choices=range(8, 19), default=18)
    cli.add_argument(
        "--raw",
        action="store_true",
        help="Also match the original private client records.",
    )
    args = cli.parse_args()
    print(
        json.dumps(
            audit(args.through, args.raw, tiktoken.get_encoding("o200k_base")), indent=2
        )
    )
