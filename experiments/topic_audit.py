"""Re-tokenize S41 and diagnose invalid JSON by matching the original output digest."""

import argparse
import gc
from hashlib import sha256
import json
from pathlib import Path
import re

from organic_live import Actor, REPLICATION_FILES, digest, fragment
from topic_trial import ARMS, JOBS, PROFILES, ROOT, SYSTEM, archive, partition, prompt, world


def unframe(text):
    match = re.fullmatch(r"\s*```(?:json)?[ \t]*\r?\n(.*?)\r?\n```\s*", text, re.S | re.I)
    if match is None:
        return "other", None
    try:
        return "fence", json.loads(match[1])
    except ValueError:
        return "fence", None


def audit(profile, models):
    model, = models.rglob(REPLICATION_FILES[profile])
    actor = Actor(profile, model, 4, gpu_layers=-1)
    source = archive(profile)
    captures = {}
    diagnostics = []
    for (idx, ver, arm), line in zip(JOBS, source.read_text("utf-8").splitlines(), strict=True):
        row = json.loads(line)
        data, _ = prompt(idx, ver, arm, captures)
        rendered = fragment(profile, SYSTEM[arm], data)
        if digest(rendered) != row["delta_sha256"] or len(actor.tokens(rendered)) != row["in_tokens"]:
            raise ValueError("Archived input disagrees with native tokenizer")
        if arm in ARMS[:2] and row["answer"] is None:
            actor.reset()
            trace = actor.reply(SYSTEM[arm], data, max_output=192)
            identical = digest(trace["text"]) == row["output_sha256"]
            wrapper, value = unframe(trace["text"]) if identical else ("unverified", None)
            records, groups, _ = world(idx, ver)
            pred = partition(value, records)
            diagnostics.append({
                "case": row["case"], "version": ver, "arm": arm, "identical": identical,
                "wrapper": wrapper, "valid_after_unwrap": pred is not None,
                "exact_after_unwrap": pred == set(map(frozenset, groups)),
                "answer_after_unwrap": value if pred is not None else None,
            })
        captures[idx, ver, arm] = row
    actor.llm.close()
    return {
        "source_sha256": sha256(source.read_bytes()).hexdigest(),
        "retokenized": len(captures), "diagnostics": diagnostics,
    }


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--models", required=True, type=Path)
    parser.add_argument("--output", type=Path, default=ROOT / "results/s41-audit.json")
    args = parser.parse_args()
    result = {}
    for profile in PROFILES:
        result[profile] = audit(profile, args.models)
        gc.collect()
    with args.output.open("x", encoding="utf-8", newline="\n") as out:
        out.write(json.dumps(result, indent=2, ensure_ascii=False) + "\n")


if __name__ == "__main__":
    main()
