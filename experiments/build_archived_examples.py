"""Publish complete historical examples using the original assignment builders."""

import argparse
import json

from known_answer import ROOT, assignments, instruction, outcome, request
from organic_live import digest, fragment
import gate_transfer
import handoff_transfer
import paired_read_programs
import pointer_trial
import portfolio_trial
import rowref_trial
import thread_trial
import topic_trial
from build_syntax_catalogue import block


def load(name):
    path = ROOT / "results" / name
    return path, [(i, json.loads(line)) for i, line in enumerate(path.read_bytes().splitlines(), 1)]


def prior_card(path, line, call, expected):
    # Older client captures preserve the task messages plus the actual system wrapper.
    parts = [f"### {call['id']}", "Expected answer" + block(json.dumps(expected), "json")]
    for message in call["messages"]:
        parts.append(f"Full task {message['role']} message" + block(message["content"]))
    parts.append("Actual client system wrapper" + block(call["wrapper"]))
    parts.append("Raw model answer" + block(call["answer"] or ""))
    try:
        exact = json.dumps(json.loads(call["answer"]), sort_keys=True) == json.dumps(expected, sort_keys=True)
    except (ValueError, TypeError):
        exact = False
    parts.append(f"Exact JSON content: **{exact}**. Transport error: {call['error']!r}. "
                 "Recorded client usage" + block(json.dumps(call["usage"], indent=2), "json"))
    parts.append(f"[Original archive, line {line}](../../results/{path.name}#L{line})")
    return "\n".join(parts)


def build():
    files = {}
    parts = ["# Original named and ASCII source operators",
             "\nG1 tested selecting Table A or Table B while holding both tables fixed. "
             "The expected semantic verdict is contradicted for A and supported for B. "
             "These are open-text answers, so this page supplies the semantic key and preserves "
             "the literal archived answer without inventing an exact-string scorer.",
             "\nThe archive is pinned by the repository's vendor submodule. "
             "S46 uses the new locally defined [@] operator and a strict JSON contract.",
             "\n[Catalogue](README.md) · [G1 evidence and scoring](../evidence.md)"]
    path = ROOT / "vendor/prompt-syntax-operators/research/data/g1-client-observations.jsonl"
    for line, raw in enumerate(path.read_bytes().splitlines(), 1):
        row = json.loads(raw)
        if not any("Table A: 9" in m["content"] for m in row["messages"]):
            continue
        system = row["messages"][0]["content"]
        if not ("using Table" in system or "Check claims against Table" in system or "\n\n[verify]" in system):
            continue
        source = "B" if "Table B" in system else "A"
        parts.append(f"## {row['id']}, authorized Table {source}")
        parts.append("Expected semantic verdict: **" + ("supported" if source == "B" else "contradicted") + "**.")
        for message in row["messages"]:
            parts.append("Full task " + message["role"] + block(message["content"]))
        parts.append("Actual client instruction" + block(row["instruction_file_text"]))
        parts.append("Raw archived reply" + block(row["answer"]))
        parts.append("Recorded client usage" + block(json.dumps(row["usage"], indent=2), "json"))
        parts.append(f"[Pinned archive line {line}](../../vendor/prompt-syntax-operators/research/data/"
                     f"g1-client-observations.jsonl#L{line})")
    files[ROOT / "docs/examples/source-operators.md"] = "\n\n".join(parts) + "\n"
    definitions = [
        ("last-program", "LAST procedures and bundled reads", "s15",
         {r["id"]: r for fixture in paired_read_programs.RESERVED
          for layout in range(6) for style in paired_read_programs.STYLES
          for package in paired_read_programs.PACKAGES
          for r in [paired_read_programs.make("s15", fixture, layout, style, package)]},
         lambda r: r["case"] in {"leading", "reversal"}),
        ("portfolio-pipeline", "Portfolio selection with SUBSETS and BEST", "s20",
         {r["id"]: r for r in portfolio_trial.schedule()},
         lambda r: r["level"] == "portfolio" and r["case"] in {"greedy-trap", "below-budget"}),
        ("gate-tree", "Graph repair and exact stopping codes", "s27",
         {r["id"]: r for r in gate_transfer.grid(None)},
         lambda r: r["case"] in {"dag-three-visits", "dag-four-visits"}),
    ]
    for slug, title, study, keyed, choose in definitions:
        parts = [f"# {title}", "\nMeasured historical examples reconstructed from frozen assignments.",
                 "\nOlder client usage includes wrapper and client context overhead. "
                 "Compare these costs within the same transport. "
                 "S46 uses native local inference counts with a separate accounting boundary.",
                 "\n[Catalogue](README.md)"]
        count = 0
        for profile in ("luna6", "luna56"):
            path, rows = load(f"{study}-{profile}-first-attempts.jsonl")
            for line, cap in rows:
                base_id = cap["id"].removesuffix("-" + profile)
                assignment = keyed[base_id]
                if choose(assignment):
                    if cap["messages"] != assignment["messages"]:
                        raise ValueError(f"Changed historical messages {base_id}")
                    parts.append(prior_card(path, line, cap, assignment["key"]))
                    count += 1
        if not count:
            raise ValueError(f"No historical examples for {slug}")
        files[ROOT / "docs/examples" / f"{slug}.md"] = "\n\n".join(parts) + "\n"

    parts = ["# Clause ordering and retry cost", "\nS43 uses six permutations of source, decision and return "
             "clauses. The full English sentences appear in each labeled variant. "
             "Every failed retry resends the original data and previous submissions.",
             "\n[Catalogue](README.md) · [S43 report](../../results/known-answer.pl.md)"]
    for profile in ("qwen35", "gemma4"):
        path, rows = load(f"s43-{profile}.jsonl")
        for (line, row), (case, side, data, expected, order) in zip(rows, assignments(), strict=True):
            if case["family"] != "stock":
                continue
            parts.append(f"## {profile}, stock payload {side + 1}, {order}")
            parts.append("Expected JSON" + block(json.dumps(expected), "json"))
            parts.append("Full L0" + block(instruction(case, order)))
            previous = []
            for n, turn in enumerate(row["turns"], 1):
                sent = request(data, previous)
                if digest(fragment(profile, instruction(case, order), sent)) != turn["delta_sha256"]:
                    raise ValueError("S43 prompt hash mismatch")
                parts.append(f"### Call {n}")
                parts.append("Full L1" + block(sent))
                parts.append("Raw L2" + block(turn["text"]))
                parts.append(f"Score **{outcome(turn['text'], expected)}**. "
                             f"Input {turn['in_tokens']}, output {turn['out_tokens']} tokens.")
                previous.append(turn["text"])
            parts.append(f"[Archive line {line}](../../results/{path.name}#L{line})")
    files[ROOT / "docs/examples/clause-orders.md"] = "\n\n".join(parts) + "\n"

    parts = ["# Full answers, row indices and record IDs", "\nThe host decodes the index or ID against "
             "the exact table snapshot. The reference identifies a record. Correct choice remains a model task.",
             "\n[Catalogue](README.md) · [S44 report](../../results/rowref.pl.md)"]
    for profile in ("qwen35", "gemma4"):
        for id_followup in (False, True):
            prefix = "s44-id" if id_followup else "s44"
            path, rows = load(f"{prefix}-{profile}.jsonl")
            rowref_trial.replay(profile, path, id_followup)
            for line, row in rows:
                if row["arrival"] not in (540, 541):
                    continue
                system, data, table = rowref_trial.scenario(row["arrival"], row["offset"], row["arm"])
                expected = rowref_trial.KEYS[row["arrival"]]
                turn = row["turn"]
                parts.append(f"## {profile}, arrival {row['arrival']}, rotation {row['offset']}, {row['arm']}")
                parts.append("Expected decoded answer" + block(json.dumps(expected), "json"))
                parts.append("Full L0" + block(system))
                parts.append("Full L1" + block(data, "json"))
                parts.append("Raw L2" + block(turn["text"]))
                status = rowref_trial.score(row["arm"], turn["text"], table, expected)
                parts.append(f"Score **{status}**, input {turn['in_tokens']}, output "
                             f"{turn['out_tokens']} tokens. Table context `{table.context}`.")
                parts.append(f"[Archive line {line}](../../results/{path.name}#L{line})")
    files[ROOT / "docs/examples/record-references.md"] = "\n\n".join(parts) + "\n"

    parts = ["# Two live evidence threads and host-resolved citations",
             "\nS38 replays real sequential read actions. Each observation below is reconstructed "
             "from the frozen world seed, then checked against the archived input hash. "
             "The host resolves citations only against observed terminal evidence.",
             "\n[Catalogue](README.md) · [Sequential study](../../results/organic-series.pl.md)"]
    for profile in ("qwen35", "gemma4"):
        path, rows = load(f"s38-{profile}.jsonl")
        for line, row in rows:
            if not (row["seed"] == 211 and row["depth"] in (1, 3) and row["swap"] == 0
                    and row["source"] == "Bulletin" and row["view"] == "by_source"):
                continue
            parts.append(f"## {profile}, {row['join']}, depth {row['depth']}")
            world = thread_trial.Production(row["seed"], row["depth"], row["swap"])
            paths, expected = world.expected(row["source"])
            parts.append("Expected evidence paths and final answer" +
                         block(json.dumps({"paths": paths, "answer": expected}, indent=2), "json"))
            class ReplayActor:
                def __init__(self):
                    self.meta = row["model"]
                    self.index = 0

                def reset(self):
                    self.index = 0

                def reply(self, system, data):
                    turn = row["turns"][self.index]
                    self.index += 1
                    if digest(fragment(profile, system, data)) != turn["delta_sha256"]:
                        raise ValueError("Sequential prompt mismatch")
                    if system is not None:
                        parts.append("Full opening L0" + block(system))
                    parts.append(f"### Call {self.index}")
                    parts.append("Full L1 / next observation" + block(data, "json"))
                    parts.append("Raw model action" + block(turn["text"]))
                    parts.append(f"Incremental input {turn['in_tokens']}, output {turn['out_tokens']} tokens.")
                    return turn
            actor = ReplayActor()
            result = pointer_trial.episode(actor, row["view"], row["join"], row["seed"],
                                           row["depth"], row["swap"], row["source"])
            if result["status"] != row["status"] or actor.index != len(row["turns"]):
                raise ValueError("Sequential outcome mismatch")
            parts.append(f"Whole-episode status **{result['status']}**. "
                         f"Input {sum(t['in_tokens'] for t in row['turns'])}, "
                         f"output {sum(t['out_tokens'] for t in row['turns'])} tokens. "
                         f"[Archive line {line}](../../results/{path.name}#L{line})")
    files[ROOT / "docs/examples/evidence-threads.md"] = "\n\n".join(parts) + "\n"

    parts = ["# A real sender and two fresh readers",
             "\nH7 extracts state once, then sends a JSON or compact-text packet to separate readers. "
             "The dispatch reader needs confirmed time and open dependencies. The proposal reader "
             "needs the most recent proposal even if it was later accepted.",
             "\n[Catalogue](README.md) · [Handoff study](../../results/handoff-series.md)"]
    path, rows = load("h7-first-attempts.jsonl")
    for line, row in rows:
        key = handoff_transfer.KEYS[row["case"]]
        parts.append(f"## {row['case']}")
        for call in row["calls"]:
            if call["id"].endswith("-source"):
                expected = dict(confirmed=key[0], proposed=key[1], open=key[2])
            elif call["id"].endswith("-dispatch"):
                expected = dict(time=key[0], open=key[2])
            else:
                expected = dict(proposed=key[1])
            parts.append(prior_card(path, line, call, expected))
        parts.append("All calls including the sender must enter an end-to-end budget. "
                     "The same sender is shared across the two encoding alternatives in this archived comparison.")
    files[ROOT / "docs/examples/agent-handoff.md"] = "\n\n".join(parts) + "\n"

    parts = ["# Discover topics from message meaning",
             "\nS41 uses Polish messages with no explicit goal labels. The model invents topic names. "
             "The key scores ID membership independently of those names. This is a different task "
             "from the explicit-goal grouping in S46.",
             "\nS41 archived parsed JSON and a SHA-256 of the raw output, rather than raw text. "
             "The outputs displayed here are parsed archived values. A null value denotes a JSON "
             "decode failure. Its original text cannot be recovered from this archive.",
             "\n[Catalogue](README.md) · [S41/S42 report](../../results/topic-discovery.pl.md)"]
    for profile in topic_trial.PROFILES:
        path, rows = load(f"s41-{profile}.jsonl")
        for line, row in rows:
            if row["case"] not in ("hotel", "biblioteka") or row["arm"] not in ("english", "call"):
                continue
            i = next(i for i, c in enumerate(topic_trial.CASES) if c["case"] == row["case"])
            data, _ = topic_trial.prompt(i, row["version"], row["arm"], {})
            system = topic_trial.SYSTEM[row["arm"]]
            if digest(fragment(profile, system, data)) != row["delta_sha256"]:
                raise ValueError("S41 input hash mismatch")
            records, groups, _ = topic_trial.world(i, row["version"])
            expected = sorted([sorted(ids) for ids in groups])
            pred = topic_trial.partition(row["answer"], records)
            exact = pred == set(map(frozenset, groups))
            parts.append(f"## {profile}, {row['case']}, version {row['version']}, {row['arm']}")
            parts.append("Full L0" + block(system))
            parts.append("Full L1" + block(data, "json"))
            parts.append("Expected ID groups, ignoring topic names" + block(json.dumps(expected), "json"))
            parts.append("Parsed archived answer" + block(json.dumps(row["answer"], ensure_ascii=False), "json"))
            parts.append(f"Exact partition **{exact}**. Input {row['in_tokens']}, output "
                         f"{row['out_tokens']} tokens. Raw output digest `{row['output_sha256']}`. "
                         f"[Archive line {line}](../../results/{path.name}#L{line})")
    files[ROOT / "docs/examples/semantic-topics.md"] = "\n\n".join(parts) + "\n"
    return files


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--check", action="store_true")
    args = parser.parse_args()
    files = build()
    for path, content in files.items():
        if args.check:
            if not path.exists() or path.read_text("utf-8") != content:
                raise ValueError(f"Stale historical card {path}")
        else:
            path.parent.mkdir(parents=True, exist_ok=True)
            path.write_text(content, encoding="utf-8", newline="\n")
    print(f"{len(files)} historical pages {'verified' if args.check else 'written'}")


if __name__ == "__main__":
    main()
