"""S33. Four decisions and a reopen action, expressed in words or learned letters."""

import argparse
from itertools import product
import json
from pathlib import Path
import random

from organic_live import Actor, FILES, digest, fragment
from organic_search import append
from relative_trial import SOURCES, Stage, record_data


MEANINGS = ("reopen", "first", "second", "pass", "fail")
DIALECTS = {
    "words": ("OPEN", "FIRST", "SECOND", "PASS", "FAIL"),
    "letters": ("A", "B", "C", "D", "E"),
    "rotated": ("C", "D", "E", "A", "B"),
}
CASES = tuple(product((107, 109), (1, 4, 8), (0, 1), SOURCES))


def system_text(dialect, source):
    a, b, c, d, e = DIALECTS[dialect]
    return (
        f"The first inspection record is already open. Read only the signed {source} row. "
        "When it contains next, follow that row. When it contains failed, finish: "
        "zero supports the claim; a positive count contradicts it.\n"
        f"Respond with exactly one code per turn. {a} reopens start. {b} follows row 1. "
        f"{c} follows row 2. {d} finishes supported. {e} finishes contradicted. "
        "The budget is 8 record reads, including the opening, and 10 decisions."
    )


def grammar_text(dialect):
    return "root ::= " + " | ".join(json.dumps(s) for s in sorted(DIALECTS[dialect]))


class CodeActor(Actor):
    def __init__(self, profile, model, threads):
        from llama_cpp import llama_vocab_is_eog

        super().__init__(profile, model, threads)
        self.stops.update(
            i
            for i in range(self.llm.n_vocab())
            if llama_vocab_is_eog(self.llm._model.vocab, i)
        )

    def configure(self, dialect, constrained):
        from llama_cpp import LlamaGrammar

        self.grammar = (
            LlamaGrammar.from_string(grammar_text(dialect), verbose=False)
            if constrained
            else None
        )

    def reply(self, system, data):
        llm = self.llm
        start = llm.n_tokens
        if (start == 0) != (system is not None):
            raise ValueError("Instruction may only be supplied at the start")
        rendered = fragment(self.profile, system, data)
        delta = self.tokens(rendered)
        if start + len(delta) + 80 > llm.n_ctx():
            raise RuntimeError("Insufficient context")
        stream = llm.generate(
            delta, reset=False, temp=0, repeat_penalty=1.0, grammar=self.grammar
        )
        generated = []
        try:
            for _ in range(80):
                token = next(stream)
                generated.append(token)
                if token in self.stops:
                    break
        finally:
            stream.close()
        # generate yields its final candidate before consuming it into the KV state.
        llm.eval([generated[-1]])
        ended = generated[-1] in self.stops
        visible = generated[:-1] if ended else generated
        if llm.n_tokens != start + len(delta) + len(generated):
            raise RuntimeError("Unexpected KV position after sampling")
        return {
            "opening": system is not None,
            "start_pos": start,
            "delta_sha256": digest(rendered),
            "in_tokens": len(delta),
            "out_tokens": len(generated),
            "ended": ended,
            "stop_id": generated[-1] if ended else None,
            "text": llm.detokenize(visible).decode("utf-8", errors="replace"),
        }


def episode(actor, dialect, constrained, seed, depth, failed, source):
    stage = Stage(seed, depth, failed)
    path, verdict = stage.expected(source)
    current = stage.start
    reads = [current]
    rows = stage.data(current)
    system = system_text(dialect, source)
    meanings = dict(zip(DIALECTS[dialect], MEANINGS))
    turns, choices = [], []
    actor.configure(dialect, constrained)
    actor.reset()
    status = "turn_budget"
    for index in range(10):
        data = record_data(current, rows, opening=index == 0)
        turn = actor.reply(system if index == 0 else None, data)
        turns.append(turn)
        if not turn["ended"]:
            status = "token_budget"
            break
        meaning = meanings.get(turn["text"].strip())
        if meaning is None:
            status = "format"
            break
        choices.append(meaning)
        if meaning in ("pass", "fail"):
            status = (
                "wrong_path"
                if reads != path
                else ("exact" if meaning.upper() == verdict else "wrong_finish")
            )
            break
        if len(reads) >= 8:
            status = "read_budget"
            break
        if meaning == "reopen":
            current = stage.start
        else:
            selected = rows[0 if meaning == "first" else 1]
            if "next" not in selected:
                status = "unbound"
                break
            current = selected["next"]
        reads.append(current)
        rows = stage.data(current)
    return {
        "dialect": dialect,
        "constrained": constrained,
        "seed": seed,
        "depth": depth,
        "failed": failed,
        "source": source,
        "system_sha256": digest(system),
        "host_reads": 1,
        "status": status,
        "choices": choices,
        "reads": reads,
        "turns": turns,
        "model": actor.meta,
    }


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--profile", choices=FILES, required=True)
    parser.add_argument("--model", type=Path, required=True)
    parser.add_argument("--output", type=Path, required=True)
    parser.add_argument("--threads", type=int, default=4)
    args = parser.parse_args()
    if args.model.name != FILES[args.profile]:
        parser.error("Provide the checkpoint specified by the selected profile")
    actor = CodeActor(args.profile, args.model, args.threads)
    jobs = list(product(DIALECTS, (False, True), CASES))
    random.Random(33).shuffle(jobs)
    with args.output.open("x", encoding="utf-8", newline="\n") as out:
        for dialect, constrained, case in jobs:
            append(out, episode(actor, dialect, constrained, *case))
    print(f"{len(jobs)} completed first attempts")
