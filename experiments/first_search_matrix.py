"""Replay a local first-search ablation and cost four equivalent final metaprompts."""

import argparse
from collections import defaultdict
import json
from pathlib import Path
import re

from handoff_design import messages


ROOT = Path(__file__).resolve().parents[1]
ARCHIVE = ROOT / "results/first-search-matrix.json"
SOURCES = ("Registry", "Bulletin")
CATALOG = [
    {"source": "Registry", "index_alias": "R6", "active": False},
    {"source": "Bulletin", "index_alias": "B4", "active": True},
    {"source": "Registry", "index_alias": "R7", "active": True},
    {"source": "Bulletin", "index_alias": "B3", "active": False},
]
# Catalog lookup is simulated only from the rows above. Gold document IDs never enter a query.
LOTS = (
    ("K17", "name_and_alias", (0, 2)),
    ("F62", "name_and_alias", (3, 0)),
    ("U24", "alias_only", (1, 0)),
    ("D83", "alias_only", (0, 4)),
)
ROUTES = (
    ("all", "none"),
    ("search", "generic"),
    ("search", "bound"),
    ("catalog_search", "generic"),
    ("catalog_search", "bound"),
)
FAMILIES = {
    "english": "english",
    "named": "english_operators",
    "ascii": "english_operators",
    "mcl": "mcl",
}
ALIAS_LEGEND = (
    "[verify] or [?=] gives a supported, contradicted or unresolved verdict. "
    "[evidence 2: SOURCE] or [^^(SOURCE)] checks the claim against SOURCE."
)
CLAIM = "All sampled units passed."


def compact(value):
    return json.dumps(value, separators=(",", ":"), ensure_ascii=True)


def documents(lot, index_style, failures):
    docs = []
    for i, (source, alias, failed) in enumerate(
        zip(SOURCES, ("R7", "B4"), failures), 1
    ):
        source_label = f"{source} {alias}" if index_style == "name_and_alias" else alias
        docs.append(
            dict(
                id=f"{lot}-{i}",
                title=f"{lot} signed inspection counts {source_label}",
                lot=lot,
                source=source,
                status="signed",
                passed=10 - failed,
                failed=failed,
            )
        )
    docs.extend(
        (
            dict(
                id=f"{lot}-3",
                title=f"{lot} provisional inspection schedule",
                lot=lot,
                source="Registry",
                status="draft",
                passed=7,
                failed=3,
            ),
            dict(
                id=f"{lot}-4",
                title=f"{lot} inspection plan",
                lot=lot,
                source="Bulletin",
                status="draft",
                passed=9,
                failed=1,
            ),
        )
    )
    return docs


def catalog_lookup(source):
    aliases = [
        r["index_alias"] for r in CATALOG if r["source"] == source and r["active"]
    ]
    if len(aliases) != 1:
        raise ValueError(f"Expected one active source alias for {source}")
    return aliases[0]


def fetch(docs, query, reverse_ties=False):
    """Top one by distinct lower-case query terms present in the title, then by ID."""
    terms = set(re.findall(r"[a-z0-9]+", query.lower()))
    scores = {
        d["id"]: len(terms.intersection(re.findall(r"[a-z0-9]+", d["title"].lower())))
        for d in docs
    }
    tied = sorted(k for k, v in scores.items() if v == max(scores.values()))
    selected = tied[-1 if reverse_ties else 0]
    return [next(d for d in docs if d["id"] == selected)], tied


def reader(lot, source, style, docs):
    rules = (
        f"Use signed counts for lot {lot}. With no signed record from the required source "
        "return unresolved. Return only supported, contradicted or unresolved."
    )
    if style == "english":
        l0 = f"Assess the claim using only {source}. " + rules
    elif style in ("named", "ascii"):
        operators = (
            f"[verify][evidence 2: {source}]"
            if style == "named"
            else f"[?=][^^({source})]"
        )
        l0 = f"Assess the claim. {operators}\n{ALIAS_LEGEND}\n{rules}"
    elif style == "mcl":
        l0 = (
            "FIND selects a signed record by lot and source, or NONE. RETURN emits only its word "
            "and stops. Evaluate in order.\n"
            f'r=FIND("{lot}","{source}")\n'
            "IF r==NONE RETURN unresolved\nIF r.failed>0 RETURN contradicted\nRETURN supported"
        )
    else:
        raise ValueError(style)
    return messages(l0, compact({"claim": CLAIM, "documents": docs}))


def route(lot, source, docs, acquisition, query_form):
    if (acquisition, query_form) not in ROUTES:
        raise ValueError(f"Invalid route: {acquisition}/{query_form}")
    preflight, alias, query, tied = [], None, "", []
    selected = docs
    if acquisition == "catalog_search":
        preflight = messages(
            f"Return the active index alias for the authorized source {source}.",
            compact(CATALOG),
        )
        alias = catalog_lookup(source)
    if query_form != "none":
        query = f"{lot} signed inspection counts"
        if query_form == "bound":
            query += " " + (alias or source)
        selected, tied = fetch(docs, query)
    return preflight, alias, query, selected, tied


def count(messages_, enc):
    return sum(len(enc.encode(m["content"])) for m in messages_)


def build(enc):
    cases, observations = [], []
    for lot, index_style, failed_counts in LOTS:
        docs = documents(lot, index_style, failed_counts)
        for i, source in enumerate(SOURCES):
            case = f"{lot}-{source}"
            required = f"{lot}-{i + 1}"
            case_data = dict(
                id=case,
                lot=lot,
                source=source,
                index_style=index_style,
                documents=docs,
                required_document=required,
                gold_verdict="contradicted" if failed_counts[i] else "supported",
                routes=[],
            )
            cases.append(case_data)
            for acquisition, form in ROUTES:
                preflight, alias, query, selected, tied = route(
                    lot, source, docs, acquisition, form
                )
                selected_ids = [d["id"] for d in selected]
                alternate = fetch(docs, query, reverse_ties=True)[0] if query else docs
                case_data["routes"].append(
                    dict(
                        acquisition=acquisition,
                        query_form=form,
                        preflight_messages=preflight,
                        simulated_alias=alias,
                        search_string=query or None,
                        top_score_ties=tied,
                        delivered_document_ids=selected_ids,
                    )
                )
                for style, family in FAMILIES.items():
                    delivery = reader(lot, source, style, selected)
                    plan_input = count(preflight, enc)
                    final_input = count(delivery, enc)
                    query_tokens = len(enc.encode(query))
                    observations.append(
                        dict(
                            case=case,
                            acquisition=acquisition,
                            query_form=form,
                            reader_family=family,
                            reader_style=style,
                            evidence_present=required in selected_ids,
                            evidence_with_reversed_tie_order=any(
                                d["id"] == required for d in alternate
                            ),
                            estimated_preflight_input=plan_input,
                            estimated_preflight_output=len(enc.encode(alias or "")),
                            tool_query_tokens=query_tokens,
                            estimated_reader_l0=len(enc.encode(delivery[0]["content"])),
                            estimated_reader_l1=len(enc.encode(delivery[1]["content"])),
                            estimated_model_input=plan_input + final_input,
                        )
                    )
    grouped = defaultdict(list)
    for r in observations:
        grouped[r["acquisition"], r["query_form"], r["reader_style"]].append(r)
    summary = []
    for (acquisition, form, style), rows in grouped.items():
        hits = sum(r["evidence_present"] for r in rows)
        total = sum(r["estimated_model_input"] for r in rows)
        summary.append(
            dict(
                acquisition=acquisition,
                query_form=form,
                reader_style=style,
                jobs=len(rows),
                evidence_jobs=hits,
                reversed_tie_evidence_jobs=sum(
                    r["evidence_with_reversed_tie_order"] for r in rows
                ),
                estimated_model_input=total,
                signed_evidence_input_per_covered_job=round(total / hits, 2)
                if hits
                else None,
                estimated_preflight_input=sum(
                    r["estimated_preflight_input"] for r in rows
                ),
                estimated_preflight_output=sum(
                    r["estimated_preflight_output"] for r in rows
                ),
                tool_query_tokens=sum(r["tool_query_tokens"] for r in rows),
            )
        )
    templates = {
        style: reader("{LOT}", "{SOURCE}", style, [])[0]["content"]
        for style in FAMILIES
    }
    return dict(
        schema_version=1,
        mode="offline; zero model calls and zero network requests",
        corpus="Each job searches its four-document lot workspace. Only titles are indexed. "
        "Matched owner twins select different primary records with opposite verdicts. "
        "Two workspaces show source names and aliases; two index signed records under aliases alone.",
        retrieval="Top 1 by distinct query terms matched in the title, ID ascending. "
        "Reverse-ID tie sensitivity is reported. The full route supplies all four documents.",
        cost="o200k_base, sum of application message content tokens, one independent job per row. "
        "Estimated model input = optional simulated catalog-planner L0+L1 + final reader L0+L1. "
        "The modeled catalog output and the search-tool query string are separate units. "
        "Reader output, billing, cache, elapsed time and verdict accuracy are unmeasured.",
        interpretation="Evidence availability requires the gold signed document in the delivered packet. "
        "No reader generated a verdict. The trusted catalog and term matcher are deterministic. "
        "Using a local catalog API would avoid the modeled preflight LLM input. "
        "The alias lookup can be reused in deployment; the panel charges it anew per job.",
        catalog=CATALOG,
        claim=CLAIM,
        reader_templates=templates,
        cases=cases,
        observations=observations,
        summary=summary,
    )


if __name__ == "__main__":
    import tiktoken

    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument(
        "--write", action="store_true", help="Regenerate the public JSON report."
    )
    args = cli.parse_args()
    report = build(tiktoken.get_encoding("o200k_base"))
    if args.write:
        with ARCHIVE.open("w", encoding="utf-8", newline="\n") as out:
            json.dump(report, out, ensure_ascii=True, indent=2)
            out.write("\n")
    for c in report["summary"]:
        print(
            f"{c['acquisition']}/{c['query_form']} {c['reader_style']}: "
            f"{c['evidence_jobs']}/{c['jobs']} evidence packets; "
            f"{c['estimated_model_input']} estimated model input tokens; "
            f"{c['tool_query_tokens']} tool query tokens"
        )
