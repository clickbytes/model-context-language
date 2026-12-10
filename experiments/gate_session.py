"""Collect S23 and S24 in stage order for one profile after its S22 lane ends."""

import argparse

import dual_reads
import gate_chain as chain
import recursive_gate as loop


def collect(profile):
    stages = [
        ("s23-author", lambda _: chain.authors()),
        ("s23-review", chain.reviewers),
        ("s23-read", chain.readers),
        ("s24-r1", loop.first),
        ("s24-r2", loop.second),
    ]
    for study, builder in stages:
        rows = builder(profile)
        chain.collect_stage(study, builder, [profile])
        caps = chain.caps_by_id(study, profile)
        if len(caps) < len(rows) or any(c["error"] for c in caps.values()):
            print(study, "incomplete or client error; end this profile's live session", flush=True)
            break


if __name__ == "__main__":
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("profile", choices=dual_reads.PROFILES)
    collect(cli.parse_args().profile)
