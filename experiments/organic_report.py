"""Rebuild the S30–S34 comparison and verify the live selection history offline."""

import argparse
from collections import Counter, defaultdict
from io import StringIO
import json
from pathlib import Path
from types import SimpleNamespace

from organic_live import FILES, REPLICATION_FILES
from organic_score import Replay, load, matrix, summarize
from organic_search import search
from organic_transfer import freeze
from relative_trial import (
    CASES as RELATIVE_CASES,
    INTERFACES,
    episode as relative_episode,
)
from typed_actions import CASES as TYPED_CASES, DIALECTS, episode as typed_episode
import terminal_trial
import thread_trial
import switch_transfer
import pointer_trial
import pointer_transfer
import anchor_trial


ROOT = Path(__file__).resolve().parents[1]


def lines(path):
    with path.open(encoding="utf-8") as file:
        return [json.loads(line) for line in file]


def replay_search(directory, profile):
    history = load(
        [directory / f"s30-{stage}-{profile}.jsonl" for stage in ("g1", "g2")]
    )
    extension = load([directory / f"s30-search-{profile}.jsonl"])
    indexed = {
        (r["candidate"], r["seed"], r["depth"], r["failed"]): r for r in extension
    }
    out, events = StringIO(), StringIO()

    def observed(actor, name, form, split, case):
        row = indexed[(name, *case)]
        if row["split"] != split or row["model"] != actor.meta:
            raise ValueError("Live allocation differs from archived selection")
        return row

    search(
        SimpleNamespace(meta=history[0]["model"]),
        history,
        6,
        out,
        events,
        sample=observed,
    )
    if [json.loads(s) for s in out.getvalue().splitlines()] != extension:
        raise ValueError("Adaptive sampling order differs")
    ledger = lines(directory / f"s30-{profile}.events")
    if [json.loads(s) for s in events.getvalue().splitlines()] != ledger:
        raise ValueError("Live selection decisions or rewards differ")
    return ledger


def address_rows(directory, study, profile):
    rows = lines(directory / f"{study}-{profile}.jsonl")
    seen = set()
    for row in rows:
        case = tuple(row[k] for k in ("seed", "depth", "failed", "source"))
        actor = Replay(row)
        if study == "s33":
            factors = row["dialect"], row["constrained"]
            if factors[0] not in DIALECTS or case not in TYPED_CASES:
                raise ValueError("Unexpected action-code treatment")
            reconstructed = typed_episode(actor, *factors, *case)
            if factors[1] and any(
                t["text"].strip() not in DIALECTS[factors[0]] for t in row["turns"]
            ):
                raise ValueError("Out-of-grammar output in constrained condition")
        else:
            prologue = bool(row["host_reads"]) if study == "s32" else None
            cue = row.get("cue")
            factors = (row["interface"], prologue, cue)
            interfaces = INTERFACES if study == "s31" else ("absolute", "source")
            if factors[0] not in interfaces or case not in RELATIVE_CASES:
                raise ValueError("Unexpected address treatment")
            reconstructed = relative_episode(
                actor, factors[0], *case, prologue=prologue, cue=cue
            )
        key = (*factors, *case)
        if key in seen or reconstructed != row or row["model"]["profile"] != profile:
            raise ValueError(f"{study} record failed replay")
        seen.add(key)
    if len(seen) != {"s31": 64, "s32": 128, "s33": 144}[study]:
        raise ValueError("Incomplete address experiment")
    return rows


def address_stats(rows):
    switches, quartets = defaultdict(list), defaultdict(list)
    stops = Counter()
    inputs = outputs = turns = format_turns = host_reads = 0
    for r in rows:
        ok = r["status"] == "exact"
        switches[(r["seed"], r["depth"], r["failed"])].append(ok)
        quartets[(r["seed"], r["depth"])].append(ok)
        stops[r["status"]] += 1
        host_reads += r.get("host_reads", 0)
        inputs += sum(t["in_tokens"] for t in r["turns"])
        outputs += sum(t["out_tokens"] for t in r["turns"])
        turns += len(r["turns"])
        format_turns += len(r["turns"]) - int(r["status"] in ("format", "token_budget"))
    exact = stops["exact"]
    return {
        "episodes": len(rows),
        "exact": exact,
        "switches": sum(len(a) == 2 and all(a) for a in switches.values()),
        "switch_pairs": len(switches),
        "quartets": sum(len(a) == 4 and all(a) for a in quartets.values()),
        "quartet_cases": len(quartets),
        "first_read": sum(bool(r["reads"]) for r in rows),
        "host_read_count": host_reads,
        "model_reads": sum(len(r["reads"]) for r in rows) - host_reads,
        "turns": turns,
        "well_formed_turns": format_turns,
        "input": inputs,
        "output": outputs,
        "tokens_per_exact": round((inputs + outputs) / exact, 2) if exact else None,
        "stops": dict(sorted(stops.items())),
    }


def address_matrix(study, rows, factors):
    grouped = defaultdict(list)
    for r in rows:
        values = tuple(r[k] for k in factors)
        grouped[values].append(r)
    return [
        {"study": study, **dict(zip(factors, values)), **address_stats(group)}
        for values, group in sorted(grouped.items())
    ]


def additional_studies(directory):
    matrices, depth_matrices, population = [], [], []
    roster = json.loads((directory / "s39-finalists.json").read_text(encoding="utf-8"))
    if json.loads(json.dumps(pointer_transfer.freeze(directory))) != roster:
        raise ValueError("S39 shortlist differs from S38 evidence")
    for study, profiles, module, treatments, factors, case_fields in (
        (
            "s35",
            (*FILES, *REPLICATION_FILES),
            thread_trial,
            thread_trial.TREATMENTS,
            ("traversal", "ending", "memory"),
            ("seed", "depth", "swap", "source"),
        ),
        (
            "s36",
            REPLICATION_FILES,
            terminal_trial,
            terminal_trial.TREATMENTS,
            ("bound", "stop_first", "foil"),
            ("seed", "depth", "failed"),
        ),
        (
            "s38",
            REPLICATION_FILES,
            pointer_trial,
            pointer_trial.TREATMENTS,
            ("view", "join"),
            ("seed", "depth", "swap", "source"),
        ),
        (
            "s39",
            (*FILES, *REPLICATION_FILES),
            pointer_transfer,
            roster["treatments"],
            ("view", "join"),
            ("seed", "depth", "swap", "source"),
        ),
        (
            "s40",
            REPLICATION_FILES,
            anchor_trial,
            anchor_trial.TREATMENTS,
            ("named_ends", "sentence"),
            ("seed", "depth", "swap", "source"),
        ),
    ):
        for profile in profiles:
            rows = lines(directory / f"{study}-{profile}.jsonl")
            assigned = {(*form, *case) for form in treatments for case in module.CASES}
            actual = set()
            for row in rows:
                keys = tuple(row[k] for k in (*factors, *case_fields))
                if (
                    keys in actual
                    or row["model"]["profile"] != profile
                    or module.episode(Replay(row), *keys) != row
                ):
                    raise ValueError(f"{study} row failed replay")
                actual.add(keys)
            if actual != assigned:
                raise ValueError(f"Incomplete or unexpected {study} assignments")
            population.extend(rows)
            for group_keys, output in (
                (factors, matrices),
                ((*factors, "depth"), depth_matrices),
            ):
                groups = defaultdict(list)
                for r in rows:
                    groups[tuple(r[k] for k in group_keys)].append(r)
                for values, subset in sorted(groups.items()):
                    entry = dict(
                        study=study, profile=profile, **dict(zip(group_keys, values))
                    )
                    if study == "s36":
                        entry.update(
                            summarize(subset),
                            overreads=sum(r["overread"] for r in subset),
                        )
                    else:
                        switches = defaultdict(list)
                        for r in subset:
                            switches[(r["seed"], r["depth"], r["swap"])].append(
                                r["status"] == "exact"
                            )
                        exact = sum(r["status"] == "exact" for r in subset)
                        inp = sum(t["in_tokens"] for r in subset for t in r["turns"])
                        out = sum(t["out_tokens"] for r in subset for t in r["turns"])
                        entry.update(
                            episodes=len(subset),
                            exact=exact,
                            input=inp,
                            output=out,
                            tokens_per_exact=round((inp + out) / exact, 2)
                            if exact
                            else None,
                            switches=sum(
                                len(a) == 2 and all(a) for a in switches.values()
                            ),
                            switch_pairs=len(switches),
                            both_terminals=sum(r["both_terminals"] for r in subset),
                            answer_exact=sum(r["answer_exact"] for r in subset),
                            stops=dict(
                                sorted(Counter(r["status"] for r in subset).items())
                            ),
                        )
                        if study in ("s38", "s39", "s40"):
                            entry["host_joins"] = sum(r["host_joins"] for r in subset)
                        if study == "s40":
                            entry["cited_both_starts"] = sum(
                                r["cited_both_starts"] for r in subset
                            )
                        if study == "s39":
                            entry.update(pointer_diagnosis(subset))
                    output.append(entry)
    return matrices, depth_matrices, population


def pointer_diagnosis(rows):
    correct_traces = issued_citations = cited_starts = starts_after_correct_path = 0
    for r in rows:
        stage = pointer_transfer.Production(r["seed"], r["depth"], r["swap"])
        paths, _ = stage.expected(r["source"])
        actual = {t: [k for k in r["reads"] if stage.location[k][0] == t] for t in "AB"}
        correct = actual == paths
        correct_traces += correct
        interface = pointer_trial.Interface(r["view"], r["join"])
        op, value = interface.decode(r["turns"][-1]["text"])
        if op == "cite":
            issued_citations += 1
            at_starts = value[1:] == [paths[t][0] for t in "AB"]
            cited_starts += at_starts
            starts_after_correct_path += at_starts and correct
    return {
        "exact_read_traces": correct_traces,
        "issued_citations": issued_citations,
        "cited_both_starts": cited_starts,
        "both_starts_after_exact_trace": starts_after_correct_path,
    }


def switch_results(directory):
    frozen = json.loads((directory / "s37-finalists.json").read_text(encoding="utf-8"))
    if json.loads(json.dumps(switch_transfer.freeze(directory))) != frozen:
        raise ValueError("S37 shortlist differs from S36 evidence")
    population, cells = [], []
    for profile in REPLICATION_FILES:
        groups = defaultdict(list)
        rows = lines(directory / f"s37-{profile}.jsonl")
        for r in rows:
            form = r["bound"], r["stop_first"]
            case = r["seed"], r["length"], r["polarity"], r["source"]
            if (
                switch_transfer.episode(Replay(r), *form, *case) != r
                or r["model"]["profile"] != profile
            ):
                raise ValueError("S37 trace differs")
            groups[form].append(r)
        if set(groups) != {tuple(f) for f in frozen["treatments"]}:
            raise ValueError("S37 roster differs")
        for (bound, stop_first), subset in sorted(groups.items()):
            if len(subset) != len(switch_transfer.CASES) or {
                (r["seed"], r["length"], r["polarity"], r["source"]) for r in subset
            } != set(switch_transfer.CASES):
                raise ValueError("Incomplete switch comparisons")
            paired = defaultdict(list)
            for r in subset:
                paired[(r["seed"], r["length"], r["polarity"])].append(r)
            exact = sum(r["status"] == "exact" for r in subset)
            inp = sum(t["in_tokens"] for r in subset for t in r["turns"])
            out = sum(t["out_tokens"] for r in subset for t in r["turns"])
            cells.append(
                {
                    "profile": profile,
                    "bound": bound,
                    "stop_first": stop_first,
                    "episodes": len(subset),
                    "exact": exact,
                    "switch_pairs": len(paired),
                    "switches": sum(
                        all(r["status"] == "exact" for r in p) for p in paired.values()
                    ),
                    "fork_both_correct": sum(
                        all(r["fork_correct"] for r in p) for p in paired.values()
                    ),
                    "input": inp,
                    "output": out,
                    "tokens_per_exact": round((inp + out) / exact, 2)
                    if exact
                    else None,
                }
            )
        population.extend(rows)
    return cells, population


def build(directory):
    manifest = json.loads(
        (directory / "s30-finalists.json").read_text(encoding="utf-8")
    )
    if json.loads(json.dumps(freeze(directory))) != manifest:
        raise ValueError("Held-out roster no longer matches the original freeze")
    generation = {profile: replay_search(directory, profile) for profile in FILES}
    s30 = load(sorted(directory.glob("s30-*.jsonl")))
    s34 = load([directory / f"s34-{profile}.jsonl" for profile in REPLICATION_FILES])
    transfer = [r for r in s30 if r["split"] == "transfer"] + s34
    expected = {
        (name, *case) for name in manifest["roster"] for case in manifest["cases"]
    }
    for profile in (*FILES, *REPLICATION_FILES):
        observed = {
            (r["candidate"], r["seed"], r["depth"], r["failed"])
            for r in transfer
            if r["model"]["profile"] == profile
        }
        if observed != expected:
            raise ValueError(f"Transfer roster is incomplete on {profile}")
    by_depth = []
    for cell in matrix(transfer):
        for depth in (1, 2, 4, 8):
            local = [
                r
                for r in transfer
                if r["model"]["profile"] == cell["profile"]
                and r["candidate"] == cell["candidate"]
                and r["depth"] == depth
            ]
            by_depth.append(
                {
                    "profile": cell["profile"],
                    "candidate": cell["candidate"],
                    "depth": depth,
                    **summarize(local),
                }
            )
    address, address_depth = [], []
    all_rows = s30 + s34
    for study, factors in (
        ("s31", ("interface",)),
        ("s32", ("interface", "host_reads", "cue")),
        ("s33", ("dialect", "constrained")),
    ):
        for profile in FILES:
            rows = address_rows(directory, study, profile)
            all_rows.extend(rows)
            for container, keys in (
                (address, factors),
                (address_depth, (*factors, "depth")),
            ):
                container.extend(
                    dict(profile=profile, **g)
                    for g in address_matrix(study, rows, keys)
                )
    additional, additional_depth, new_rows = additional_studies(directory)
    all_rows.extend(new_rows)
    switch_cells, switch_rows = switch_results(directory)
    all_rows.extend(switch_rows)
    return {
        "episodes": len(all_rows),
        "turns": sum(len(r["turns"]) for r in all_rows),
        "input": sum(t["in_tokens"] for r in all_rows for t in r["turns"]),
        "output": sum(t["out_tokens"] for r in all_rows for t in r["turns"]),
        "one_opening_per_episode": all(
            sum(t["opening"] for t in r["turns"]) == 1 for r in all_rows
        ),
        "s30_s34": matrix(s30 + s34),
        "transfer_by_depth": by_depth,
        "address": address,
        "address_by_depth": address_depth,
        "threads_terminal": additional,
        "threads_terminal_by_depth": additional_depth,
        "switch_transfer": switch_cells,
        "adaptive_rewards": {
            p: dict(Counter(e["reward"] for e in ledger if e["event"] == "update"))
            for p, ledger in generation.items()
        },
    }


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--directory", type=Path, default=ROOT / "results")
    parser.add_argument("--write", type=Path)
    args = parser.parse_args()
    report = build(args.directory)
    text = json.dumps(report, indent=2) + "\n"
    if args.write:
        args.write.write_text(text, encoding="utf-8", newline="\n")
    else:
        print(text, end="")
