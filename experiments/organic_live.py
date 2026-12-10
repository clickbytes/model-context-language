"""Incremental GGUF inference for S30. A session receives its instruction once."""

import argparse
from hashlib import sha256
import json
from pathlib import Path
import random

from organic_trial import CANDIDATES, World, cases, perform, system_text


FILES = {
    "qwen": "Qwen2.5-0.5B-Instruct-Q3_K_M.gguf",
    "gemma": "gemma-3-1B-it-QAT-Q4_0.gguf",
}
REPLICATION_FILES = {
    "qwen35": "Qwen3.5-4B.Q4_K_M.gguf",
    "gemma4": "gemma-4-E2B-it-Q4_K_M.gguf",
}


def digest(text):
    return sha256(text.encode()).hexdigest()


def fragment(profile, instruction, data):
    if profile in ("qwen", "qwen35"):
        head = (
            "<|im_start|>system\n" + instruction + "<|im_end|>\n"
            if instruction is not None
            else "\n"
        )
        suffix = "<think>\n\n</think>\n\n" if profile == "qwen35" else ""
        return (
            head
            + "<|im_start|>user\n"
            + data
            + "<|im_end|>\n<|im_start|>assistant\n"
            + suffix
        )
    if profile == "gemma4":
        head = (
            "<bos><|turn>system\n" + instruction + "<turn|>\n"
            if instruction is not None
            else "\n"
        )
        return head + "<|turn>user\n" + data + "<turn|>\n<|turn>model\n"
    if profile != "gemma":
        raise ValueError(f"Unregistered chat template {profile}")
    head = (
        "<bos><start_of_turn>user\n" + instruction + "\n\n"
        if instruction is not None
        else "\n<start_of_turn>user\n"
    )
    return head + data + "<end_of_turn>\n<start_of_turn>model\n"


class Actor:
    def __init__(self, profile, model, threads, gpu_layers=0):
        import llama_cpp

        self.llm = llama_cpp.Llama(
            model_path=str(model),
            n_ctx=3072,
            n_threads=threads,
            n_threads_batch=threads,
            n_gpu_layers=gpu_layers,
            seed=30,
            verbose=False,
        )
        self.profile = profile
        marker = {
            "qwen": "<|im_end|>",
            "gemma": "<end_of_turn>",
            "qwen35": "<|im_end|>",
            "gemma4": "<turn|>",
        }[profile]
        ids = self.tokens(marker)
        if len(ids) != 1:
            raise ValueError(f"Unknown end-of-turn marker {marker}")
        self.stops = {self.llm.token_eos(), *ids}
        with model.open("rb") as file:
            from hashlib import file_digest

            checksum = file_digest(file, "sha256").hexdigest()
        self.meta = {
            "profile": profile,
            "file": model.name,
            "sha256": checksum,
            "backend": "llama-cpp-python-" + llama_cpp.__version__,
            "threads": threads,
            "temperature": 0,
            "context": 3072,
            "chat_template_sha256": digest(
                self.llm.metadata["tokenizer.chat_template"]
            ),
        }
        if gpu_layers:
            self.meta.update(
                gpu_layers=gpu_layers, backend_build="Vulkan", thinking_template=False
            )

    def tokens(self, value):
        return self.llm.tokenize(value.encode(), add_bos=False, special=True)

    def reset(self):
        self.llm.reset()

    def reply(self, instruction, data, max_output=80):
        if max_output < 1:
            raise ValueError("An answer requires a positive token allowance")
        llm = self.llm
        start = llm.n_tokens
        if (start == 0) != (instruction is not None):
            raise ValueError("An episode requires exactly one opening")
        rendered = fragment(self.profile, instruction, data)
        new = self.tokens(rendered)
        if start + len(new) + max_output > llm.n_ctx():
            raise RuntimeError("Insufficient context for assigned turn")
        llm.eval(new)
        answer = []
        for _ in range(max_output):
            token = llm.sample(temp=0, repeat_penalty=1.0)
            llm.eval([token])
            if token in self.stops:
                break
            answer.append(token)
        ended = token in self.stops
        text = self.public_action(answer)
        if llm.n_tokens != start + len(new) + len(answer) + int(ended):
            raise RuntimeError("KV positions diverged from measured usage")
        return {
            "opening": instruction is not None,
            "start_pos": start,
            "delta_sha256": digest(rendered),
            "in_tokens": len(new),
            "out_tokens": len(answer) + int(ended),
            "ended": ended,
            "text": text,
        }

    def public_action(self, answer):
        return self.llm.detokenize(answer).decode("utf-8", errors="replace")


def collect(actor, name, form, split, case):
    from dataclasses import asdict

    seed, depth, failed = case
    result = perform(actor, form, World.create(seed, depth, failed))
    return {
        "candidate": name,
        "form": asdict(form),
        "split": split,
        "seed": seed,
        "depth": depth,
        "failed": failed,
        "system_sha256": digest(system_text(form)),
        "model": actor.meta,
        **result,
    }


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--profile", required=True, choices=FILES)
    parser.add_argument("--model", type=Path, required=True)
    parser.add_argument("--candidates", required=True, nargs="+", choices=CANDIDATES)
    parser.add_argument("--split", choices=("dev", "transfer"), required=True)
    parser.add_argument("--output", type=Path, required=True)
    parser.add_argument("--threads", type=int, default=4)
    args = parser.parse_args()
    if args.model.name != FILES[args.profile]:
        parser.error("Provide the checkpoint specified by the selected profile")
    actor = Actor(args.profile, args.model, args.threads)
    assigned = [(name, *case) for name in args.candidates for case in cases(args.split)]
    random.Random(30).shuffle(assigned)
    # Refuse to replace an archive or silently recapture a failed episode.
    with args.output.open("x", encoding="utf-8", newline="\n") as out:
        for name, seed, depth, failed in assigned:
            form = CANDIDATES[name].form
            row = collect(actor, name, form, args.split, (seed, depth, failed))
            out.write(json.dumps(row, ensure_ascii=False) + "\n")
            out.flush()
    print(f"{len(assigned)} first attempts written to {args.output}")


if __name__ == "__main__":
    main()
