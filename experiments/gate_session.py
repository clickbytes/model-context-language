"""Collect follow-up stages in order for one profile after its S22 lane ends."""

import argparse

import dual_reads
import gate_bound_review
import gate_chain as chain
import gate_transfer
import gate_tree
import gate_updates
import handoff
import owner_choice
import recursive_gate as loop


STAGES = {
    "s23-author": lambda _: chain.authors(),
    "s23-review": chain.reviewers,
    "s23-read": chain.readers,
    "s24-r1": loop.first,
    "s24-r2": loop.second,
    "s25": gate_tree.grid,
    "s26": owner_choice.grid,
    "s27": gate_transfer.grid,
    "s28": gate_updates.grid,
    "s23-bound-review": gate_bound_review.grid,
}


def collect(profile, start):
    ordered = list(STAGES)
    for study in ordered[ordered.index(start) :]:
        builder = STAGES[study]
        rows = builder(profile)
        chain.collect_stage(study, builder, [profile])
        caps = chain.caps_by_id(study, profile)
        path = dual_reads.path(study, profile)
        limited = False
        for cap in caps.values():
            if cap["error"]:
                raw = handoff.ROOT / ".runs" / path.stem / (cap["id"] + ".json")
                body = raw.read_text(encoding="utf-8").lower() if raw.exists() else ""
                if any(marker in body for marker in ("usage limit", "quota exceeded")):
                    limited = True
        if len(caps) < len(rows) or limited:
            print(
                study, "collection stopped; end this profile's live session", flush=True
            )
            break


if __name__ == "__main__":
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("profile", choices=dual_reads.PROFILES)
    cli.add_argument("--start", choices=STAGES, default="s23-author")
    args = cli.parse_args()
    collect(args.profile, args.start)
