"""Explore the design catalog, emit matched evidence jobs, or size a constrained screen."""

import argparse
from collections import Counter
from itertools import combinations, product
import json
from pathlib import Path
import sys

import first_search_matrix as search
from handoff_design import messages

ROOT = Path(__file__).resolve().parents[1]
SPEC = json.loads((ROOT / "experiments/matrix-catalog.json").read_bytes())
DIMS = ("route", "view", "task")
PILOT_HISTORIES = ("K17", "U24")
sys.path.insert(0, str(ROOT / "vendor/prompt-syntax-operators"))
from prompt_operators import CONTROLS, TASKS  # noqa: E402


def catalog():
    expanded = json.loads((ROOT / "experiments/expanded-matrices.json").read_bytes())
    levels = dict(
        s2_renderers=list(expanded["s2"]["programs"]),
        s2_operations=list(expanded["s2"]["l1_pairs"]),
        r2_representations=list(expanded["r2"]["determined_worlds"]),
        r2_questions=expanded["r2"]["questions"],
        pinned_registry=[*CONTROLS, *TASKS],
    )
    axes = {
        k: {**v, "levels": levels[v["levels_from"]]} if "levels_from" in v else v
        for k, v in SPEC["axes"].items()
    }
    return {**SPEC, "axes": axes}


def backgrounds():
    bridge = SPEC["bridge"]
    routes = [
        f"{a}/{q}" for a, forms in bridge["acquisition_paths"].items() for q in forms
    ]
    return list(
        product(
            routes,
            SPEC["axes"]["packet_view"]["levels"],
            SPEC["axes"]["task_complexity"]["levels"],
        )
    )


def pairs(row):
    return set(combinations(zip(DIMS, row), 2))


def screen(full):
    # Keep a complete search-vs-research comparison at one fixed view and task.
    chosen = pilot(full)
    for triple in SPEC["bridge"]["priority_triples"]:
        r = tuple(triple)
        if r not in full:
            raise ValueError(f"Unknown priority cell {r}")
        if r not in chosen:
            chosen.append(r)
    remaining = set().union(*(pairs(r) for r in full)) - set().union(
        *(pairs(r) for r in chosen)
    )
    while remaining:
        r = max(full, key=lambda row: len(pairs(row) & remaining))
        chosen.append(r)
        remaining -= pairs(r)
    return chosen


def project(docs, view):
    if view == "records":
        return docs
    fields = (
        ("id", "lot", "source", "status", "failed")
        if view == "anchored_facts"
        else ("id",)
    )
    if view not in ("anchored_facts", "ids_only"):
        raise ValueError(view)
    return [{k: d[k] for k in fields} for d in docs]


def observed_answer(docs, lot, source, task):
    # A missing field is unknown. A numeric zero is observed evidence.
    counts = {
        d["status"]: d["failed"]
        for d in docs
        if d.get("lot") == lot and d.get("source") == source and "failed" in d
    }
    if "signed" not in counts:
        return "unresolved" if task == "verify" else None
    if task == "read":
        return counts["signed"]
    if task == "verify":
        return "contradicted" if counts["signed"] else "supported"
    if task != "reconcile":
        raise ValueError(task)
    return counts["signed"] - counts["draft"] if "draft" in counts else None


def render(lot, source, task, style, docs):
    if task == "verify":
        return search.reader(lot, source, style, docs)
    arithmetic = task == "reconcile"
    action = (
        "Subtract the draft failure count from the signed failure count."
        if arithmetic
        else "Read the signed failure count."
    )
    body = f"{action} Use lot {lot}."
    contract = "Return only a JSON integer, or null if a required count is missing."
    if style == "english":
        instruction = f"{body} Use only {source}. {contract}"
    elif style in ("named", "ascii"):
        op = f"[evidence 2: {source}]" if style == "named" else f"[^^({source})]"
        instruction = (
            f"{body} {op}\n[evidence 2: SOURCE] or [^^(SOURCE)] means use only "
            f"the indicated source. {contract}"
        )
    else:
        if style != "mcl":
            raise ValueError(style)
        definition = "FAIL(lot,source,status) reads the matching failed count. A missing count returns null."
        expr = f'FAIL("{lot}","{source}","signed")'
        if arithmetic:
            definition += " SUB(a,b) subtracts b from a and propagates null."
            expr = f'SUB({expr},FAIL("{lot}","{source}","draft"))'
        instruction = f"{definition} {contract}\n{expr}"
    return messages(
        instruction, search.compact({"claim": search.CLAIM, "documents": docs})
    )


def pilot(full):
    return [r for r in full if r[1:] == ("records", "verify")]


def jobs(rows, histories=None):
    for path, view, task in rows:
        acquisition, query_form = path.split("/")
        for lot, index_style, failures in search.LOTS:
            if histories is not None and lot not in histories:
                continue
            corpus = search.documents(lot, index_style, failures)
            for idx, source in enumerate(search.SOURCES):
                plan, alias, query, selected, _ = search.route(
                    lot, source, corpus, acquisition, query_form
                )
                packet = project(selected, view)
                visible = observed_answer(packet, lot, source, task)
                # The full-corpus key is built from fixture values, outside retrieval and projection.
                target = {
                    "read": failures[idx],
                    "verify": "contradicted" if failures[idx] else "supported",
                    "reconcile": failures[idx] - (3, 1)[idx],
                }[task]
                if observed_answer(corpus, lot, source, task) != target:
                    raise ValueError(
                        f"Independent case key mismatch for {lot}/{source}/{task}"
                    )
                for style, family in SPEC["bridge"]["renderers"].items():
                    yield dict(
                        id="/".join(("v1", path, view, task, style, lot, source)),
                        matched_block="/".join((path, view, task, lot, source)),
                        acquisition=acquisition,
                        query_form=query_form,
                        packet_view=view,
                        task=task,
                        reader_family=family,
                        reader_style=style,
                        history=lot,
                        owner_source=source,
                        preflight_messages=plan,
                        simulated_alias=alias,
                        tool_query=query or None,
                        reader_messages=render(lot, source, task, style, packet),
                        scoring=dict(
                            full_corpus_key=target,
                            packet_key=visible,
                            answer_recoverable=visible == target,
                        ),
                    )


def report(encoder):
    full = backgrounds()
    chosen = screen(full)
    nstyles = len(SPEC["bridge"]["renderers"])
    cases = len(search.LOTS) * len(search.SOURCES)
    eligible = Counter()
    totals = Counter()
    cells = {}
    for r in jobs(full):
        k = (r["packet_view"], r["task"])
        if (
            r["reader_style"] == "english"
        ):  # Same evidence for all four reader renderings.
            eligible[k] += int(r["scoring"]["answer_recoverable"])
            totals[k] += 1
        route = f"{r['acquisition']}/{r['query_form']}"
        key = (route, *k, r["reader_style"])
        cell = cells.setdefault(
            key,
            dict(
                route=route,
                view=k[0],
                task=k[1],
                style=r["reader_style"],
                jobs=0,
                recoverable=0,
                reader_input=0,
                preflight_input=0,
                simulated_preflight_output=0,
                tool_query_tokens=0,
            ),
        )
        cell["jobs"] += 1
        cell["recoverable"] += int(r["scoring"]["answer_recoverable"])
        cell["reader_input"] += search.count(r["reader_messages"], encoder)
        cell["preflight_input"] += search.count(r["preflight_messages"], encoder)
        cell["simulated_preflight_output"] += len(
            encoder.encode(r["simulated_alias"] or "")
        )
        cell["tool_query_tokens"] += len(encoder.encode(r["tool_query"] or ""))
    for (route, view, task, _), cell in cells.items():
        value = cell["reader_input"] + cell["preflight_input"]
        ref = cells[route, view, task, "english"]
        cell["estimated_model_input"] = value
        cell["extra_input_over_english"] = value - (
            ref["reader_input"] + ref["preflight_input"]
        )
        cell["estimated_input_per_recoverable_job"] = (
            round(value / cell["recoverable"], 2) if cell["recoverable"] else None
        )

    def size(rows, fixture_count=cases):
        return dict(
            backgrounds=len(rows),
            treatment_cells=len(rows) * nstyles,
            fixture_jobs=len(rows) * nstyles * fixture_count,
            final_reader_calls_two_profiles_one_repeat=len(rows)
            * nstyles
            * fixture_count
            * 2,
        )

    return dict(
        version=SPEC["version"],
        catalog_axes=len(catalog()["axes"]),
        histories=len(search.LOTS),
        owner_choices_per_history=len(search.SOURCES),
        reader_families=len(set(search.FAMILIES.values())),
        renderings=nstyles,
        full=size(full),
        screen=size(chosen),
        pilot=size(pilot(full), len(PILOT_HISTORIES) * len(search.SOURCES)),
        pair_levels=len(set().union(*(pairs(r) for r in full))),
        covered_pair_levels=len(set().union(*(pairs(r) for r in chosen))),
        screen_backgrounds=chosen,
        oracle_by_view_task=[
            dict(view=v, task=t, recoverable=eligible[v, t], jobs=n)
            for (v, t), n in totals.items()
        ],
        token_unit="o200k_base application content, one independent job. Optional catalog inputs are modeled. Tool queries and simulated catalog output are separate. No final reader output or billed usage.",
        cells=list(cells.values()),
        live_calls=0,
    )


if __name__ == "__main__":
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("command", choices=("catalog", "summary", "emit"))
    cli.add_argument(
        "--stage",
        choices=("pilot", "screen", "full"),
        default="screen",
        help="Set of planned assignments to emit.",
    )
    cli.add_argument(
        "--write", action="store_true", help="Save the offline summary under results."
    )
    args = cli.parse_args()
    if args.write and args.command != "summary":
        cli.error("--write requires summary")
    if args.command == "emit":
        all_rows = backgrounds()
        rows = {"full": all_rows, "screen": screen(all_rows), "pilot": pilot(all_rows)}[
            args.stage
        ]
        for job in jobs(rows, PILOT_HISTORIES if args.stage == "pilot" else None):
            print(json.dumps(job, ensure_ascii=True))
    else:
        if args.command == "catalog":
            value = catalog()
        else:
            import tiktoken

            value = report(tiktoken.get_encoding("o200k_base"))
        content = json.dumps(value, ensure_ascii=True, indent=2) + "\n"
        if args.write:
            (ROOT / "results/master-matrix.json").write_text(
                content, encoding="utf-8", newline="\n"
            )
        if args.command == "summary":
            print(
                json.dumps(
                    {
                        k: v
                        for k, v in value.items()
                        if k not in ("cells", "screen_backgrounds")
                    },
                    ensure_ascii=True,
                    indent=2,
                )
            )
        else:
            print(content, end="")
