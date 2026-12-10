"""Re-tokenize every live input delta with its checkpoint and check session resets."""

import argparse
from hashlib import sha256
import json
from pathlib import Path

from organic_live import Actor, FILES, REPLICATION_FILES, digest, fragment
from organic_score import Replay
from organic_trial import CANDIDATES, Form, World, perform
import pointer_trial
import pointer_transfer
import anchor_trial
import relative_trial
import switch_transfer
import terminal_trial
import thread_trial
import typed_actions


class TokenReplay(Replay):
    def __init__(self, row, engine):
        super().__init__(row)
        self.engine = engine

    def reply(self, system, data):
        turn = super().reply(system, data)
        delta = fragment(self.meta["profile"], system, data)
        if len(self.engine.tokens(delta)) != turn["in_tokens"]:
            raise ValueError("Archived input usage disagrees with the native tokenizer")
        return turn


def replay(row, study, actor):
    def args(*keys):
        return [row[k] for k in keys]

    if study in ("s30", "s34"):
        form = (
            Form(**row["form"]) if "form" in row else CANDIDATES[row["candidate"]].form
        )
        perform(actor, form, World.create(*args("seed", "depth", "failed")))
    elif study in ("s31", "s32"):
        relative_trial.episode(
            actor,
            *args("interface", "seed", "depth", "failed", "source"),
            prologue=bool(row["host_reads"]) if study == "s32" else None,
            cue=row.get("cue"),
        )
    elif study == "s33":
        typed_actions.episode(
            actor, *args("dialect", "constrained", "seed", "depth", "failed", "source")
        )
    elif study == "s35":
        thread_trial.episode(
            actor,
            *args("traversal", "ending", "memory", "seed", "depth", "swap", "source"),
        )
    elif study == "s36":
        terminal_trial.episode(
            actor, *args("bound", "stop_first", "foil", "seed", "depth", "failed")
        )
    elif study == "s37":
        switch_transfer.episode(
            actor, *args("bound", "stop_first", "seed", "length", "polarity", "source")
        )
    elif study == "s38":
        pointer_trial.episode(
            actor, *args("view", "join", "seed", "depth", "swap", "source")
        )
    elif study == "s39":
        pointer_transfer.episode(
            actor, *args("view", "join", "seed", "depth", "swap", "source")
        )
    elif study == "s40":
        anchor_trial.episode(
            actor, *args("named_ends", "sentence", "seed", "depth", "swap", "source")
        )
    else:
        raise ValueError(f"Unknown study {study}")
    if actor.index != len(row["turns"]):
        raise ValueError("Some recorded turns were not consumed")


def verify_template(engine):
    from jinja2 import Environment

    llm, p = engine.llm, engine.profile
    tmpl = Environment().from_string(llm.metadata["tokenizer.chat_template"])
    args = {
        "add_generation_prompt": True,
        "enable_thinking": False,
        "bos_token": llm.detokenize([llm.token_bos()], special=True).decode(),
    }
    msgs = [
        {"role": "system", "content": "Opening rule."},
        {"role": "user", "content": "First data."},
    ]
    if tmpl.render(messages=msgs, **args) != fragment(
        p, "Opening rule.", "First data."
    ):
        raise ValueError("Opening differs from the checkpoint template")
    msgs += [
        {"role": "assistant", "content": "PUBLICANSWER"},
        {"role": "user", "content": "Next data."},
    ]
    end = {
        "qwen": "<|im_end|>",
        "qwen35": "<|im_end|>",
        "gemma": "<end_of_turn>",
        "gemma4": "<turn|>",
    }[p]
    after = tmpl.render(messages=msgs, **args).split("PUBLICANSWER" + end, 1)
    if len(after) != 2 or after[1] != fragment(p, None, "Next data."):
        raise ValueError("Continuation differs from checkpoint template")


def reset_probe(engine, label):
    import numpy as np
    from llama_cpp import llama_get_logits_ith

    engine.reset()
    llm = engine.llm
    if llm.n_tokens:
        raise ValueError("Reset left visible positions")
    llm.eval(engine.tokens(fragment(engine.profile, "Copy the supplied label.", label)))
    scores = np.ctypeslib.as_array(
        llama_get_logits_ith(llm.ctx, -1), shape=(llm.n_vocab(),)
    ).copy()
    output = []
    for _ in range(6):
        token = llm.sample(temp=0, repeat_penalty=1.0)
        llm.eval([token])
        output.append(token)
        if token in engine.stops:
            break
    return digest(json.dumps(output)), scores


def verify(directory, models_root, profile):
    filename = {**FILES, **REPLICATION_FILES}[profile]
    model = next(models_root.rglob(filename))
    engine = Actor(
        profile, model, 4, gpu_layers=-1 if profile in REPLICATION_FILES else 0
    )
    try:
        verify_template(engine)
        before, first_scores = reset_probe(engine, "Quartz")
        between, middle_scores = reset_probe(engine, "Saffron")
        after, final_scores = reset_probe(engine, "Quartz")
        if before != after:
            raise ValueError("A repeated neutral probe changed after a session reset")
        totals = {"episodes": 0, "input_turns": 0, "input_tokens": 0}
        archive_hashes = {}
        paths = [
            *directory.glob(f"s3*-{profile}.jsonl"),
            *directory.glob(f"s40-{profile}.jsonl"),
        ]
        for path in sorted(paths):
            study = path.name.split("-", 1)[0]
            archive_hashes[path.name] = sha256(path.read_bytes()).hexdigest()
            for line in path.read_text(encoding="utf-8").splitlines():
                row = json.loads(line)
                if row["model"] != engine.meta:
                    raise ValueError("Checkpoint or runtime differs from archive")
                replay(row, study, TokenReplay(row, engine))
                totals["episodes"] += 1
                totals["input_turns"] += len(row["turns"])
                totals["input_tokens"] += sum(t["in_tokens"] for t in row["turns"])
        return {
            "profile": profile,
            **totals,
            "template_opening_and_delta_match": True,
            "neutral_reset_probes": 3,
            "repeated_probe_same": before == after,
            "intervening_probe_different": between != before,
            "repeated_input_max_logit_delta": float(
                abs(first_scores - final_scores).max()
            ),
            "different_input_max_logit_delta": float(
                abs(first_scores - middle_scores).max()
            ),
            "archive_sha256": archive_hashes,
        }
    finally:
        engine.llm.close()


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "--profiles", nargs="+", required=True, choices=(*FILES, *REPLICATION_FILES)
    )
    parser.add_argument("--directory", type=Path, default=Path("results"))
    parser.add_argument("--models-root", required=True, type=Path)
    parser.add_argument("--output", required=True, type=Path)
    args = parser.parse_args()
    report = [verify(args.directory, args.models_root, p) for p in args.profiles]
    args.output.write_text(
        json.dumps(report, indent=2) + "\n", encoding="utf-8", newline="\n"
    )
