"""S34. Repeat the frozen S30 transfer treatments on two larger local checkpoints."""

import argparse
import json
from pathlib import Path
import random
import re

from organic_live import Actor, REPLICATION_FILES, collect, digest
from organic_search import append
from organic_trial import Form, cases, decode, system_text


class PublicActor(Actor):
    def public_action(self, answer):
        # Only protocol actions are archived. Free-form or auxiliary channels never enter the record.
        text = self.llm.detokenize(answer, special=True).decode(
            "utf-8", errors="replace"
        )
        if any(s in text for s in ("<think", "</think", "<|channel", "<channel|>")):
            return "[non-action channel omitted]"
        action, value = decode(self.form, text)
        if action in ("read", "finish"):
            key = value if action == "read" else value[0]
            if re.fullmatch(r"[A-Za-z0-9_.-]{1,24}", key):
                return text
        return "[unparsed output omitted]"


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--model", required=True, type=Path)
    parser.add_argument("--profile", required=True, choices=REPLICATION_FILES)
    parser.add_argument(
        "--manifest", type=Path, default=Path("results/s30-finalists.json")
    )
    parser.add_argument("--output", required=True, type=Path)
    args = parser.parse_args()
    if args.model.name != REPLICATION_FILES[args.profile] or args.output.exists():
        parser.error("Provide the specified checkpoint and a fresh output")
    manifest = json.loads(args.manifest.read_text(encoding="utf-8"))
    if [tuple(c) for c in manifest["cases"]] != cases("transfer"):
        parser.error("Transfer cases differ from the frozen design")
    actor = PublicActor(args.profile, args.model, 4, gpu_layers=-1)
    work = [(name, case) for name in manifest["roster"] for case in manifest["cases"]]
    random.Random(30).shuffle(work)
    with args.output.open("x", encoding="utf-8", newline="\n") as out:
        for name, case in work:
            item = manifest["roster"][name]
            actor.form = Form(**item["form"])
            if digest(system_text(actor.form)) != item["system_sha256"]:
                raise ValueError("Frozen instruction has changed")
            append(out, collect(actor, name, actor.form, "transfer", case))
    print(f"{len(work)} completed replication episodes")
