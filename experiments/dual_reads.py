"""S8 first-answer replication and shared two-profile collection for the dual-read studies."""

from concurrent.futures import ThreadPoolExecutor
import argparse
import json
import random

import handoff
import permutation_trial as prior
import positional_transfer
import positional_trial as parent

PROFILES = {"luna6": "gpt-6-luna", "luna56": "gpt-5.6-luna"}


def path(study, profile):
    return handoff.ROOT / "results" / f"{study}-{profile}-first-attempts.jsonl"


def contract_grid():
    rows = []
    archive = handoff.read(handoff.ROOT / "results/s4-first-attempts.jsonl")
    for r, cap, _ in parent.replay(archive):
        if not r["arm"].startswith("projected_"):
            continue
        system, payload = [m["content"] for m in cap["messages"]]
        arms = (
            {"reference": system}
            if r["arm"] == "projected_english"
            else {"plain": system, "scalar": system.replace("as JSON.", "as a JSON scalar.")}
        )
        for arm, prompt in arms.items():
            repeats = 5 if (r["case"], r["field"]) == ("clock-base", "time") else 1
            for rep in range(repeats):
                rows.append(
                    dict(
                        id=f"s8-{r['case']}-{r['field']}-{arm}-{rep}",
                        arm=arm,
                        case=r["case"],
                        field=r["field"],
                        rep=rep,
                        key=r["key"],
                        messages=prior.messages(prompt, payload),
                    )
                )
    return rows


def profiled(study, profile, rows):
    items = [{**r, "id": f"{r['id']}-{profile}"} for r in rows]
    random.Random(f"{study}-{profile}-1967").shuffle(items)
    if len({r["id"] for r in items}) != len(items):
        raise ValueError("Duplicate first-attempt assignment")
    return items


def collect(study, rows):
    def run(profile):
        client = handoff.make_client if profile == "luna6" else positional_transfer.profile_client
        prior.collect(
            f"{study}-{profile}",
            path(study, profile),
            assignments=profiled(study, profile, rows),
            series=f"mcl-{study}",
            client_factory=client,
            workers=3,
        )

    with ThreadPoolExecutor(2) as pool:
        list(pool.map(run, PROFILES))


def replay(study, profile, rows, caps):
    assignments = {r["id"]: r for r in profiled(study, profile, rows)}
    seen = set()
    scored = []
    for c in caps:
        if c["id"] not in assignments or c["id"] in seen:
            raise ValueError(f"Unknown or duplicate assignment {c['id']}")
        seen.add(c["id"])
        r = assignments[c["id"]]
        handoff.verify_call(c, r["id"], r["messages"], model=PROFILES[profile])
        grade = prior.grade(c, r["key"])
        if grade == "wrong":
            value = json.loads(c["answer"])
            if isinstance(value, dict) and len(value) == 1:
                wrapped = next(iter(value.values()))
                if type(wrapped) is type(r["key"]) and wrapped == r["key"]:
                    grade = "wrapped"
        scored.append((r, c, grade))
    return scored


if __name__ == "__main__":
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("command", choices=["collect", "replay"])
    args = cli.parse_args()
    if args.command == "collect":
        collect("s8", contract_grid())
    else:
        from collections import Counter

        for profile in PROFILES:
            caps = handoff.read(path("s8", profile))
            print(profile, Counter((r["arm"], g) for r, _, g in replay("s8", profile, contract_grid(), caps)))
