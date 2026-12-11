"""Rebuild full example cards and aggregate tables from immutable first answers."""

import argparse
import json
import re

from known_answer import ROOT
import syntax_showcase as trial


TITLES = {
    "verify": "Verify a claim against the selected source",
    "history": "Read the last qualifying value",
    "select": "Select an eligible offer",
    "optimize": "Choose a subset under a budget",
    "reconcile": "Reconcile two sources",
    "traverse": "Follow a graph and detect a cycle",
    "topics": "Group records by an explicit goal",
    "handoff": "Resume after a proposed correction",
}


def block(text, language="text"):
    width = max([3, *(len(run) + 1 for run in re.findall(r"`+", text))])
    fence = "`" * width
    return "\n\n" + fence + language + "\n" + text + "\n" + fence + "\n"


def read(profile, split):
    path = ROOT / "results" / f"s46-{split}-{profile}.jsonl"
    trial.replay(profile, split, path)
    return path, [json.loads(line) for line in path.read_bytes().splitlines()]


def build():
    files = {}
    summary = {}
    archives = {}
    for profile in trial.REPLICATION_FILES:
        for split in ("development", "transfer"):
            path, rows = read(profile, split)
            summary[f"{profile}/{split}"] = trial.replay(profile, split, path)
            archives[profile, split] = (path, rows)
    for task, title in TITLES.items():
        parts = [f"# {title}", "\nMeasured S46 examples. All outputs below are raw archived model text.",
                 "\nEach rendering includes its full local definition. The rule and JSON contract are shared.",
                 "\n[Catalogue](README.md) · [Frozen protocol](../../experiments/syntax-showcase-protocol.md)"]
        for split in ("development", "transfer"):
            parts.append(f"\n## {split.title()} pair")
            for side in (0, 1):
                data = trial.fixture(task, side, split)
                expected = trial.oracle(task, data)
                parts.append(f"\n### Payload {side + 1}")
                parts.append("Full L1" + block(trial.compact(data), "json"))
                parts.append("Independent expected L2" + block(trial.compact(expected), "json"))
                for arm in trial.ARMS:
                    parts.append(f"\n#### {arm.title()} L0")
                    parts.append(block(trial.instruction(task, arm)))
                    for profile in trial.REPLICATION_FILES:
                        path, rows = archives[profile, split]
                        index, row = next((i, r) for i, r in enumerate(rows, 1)
                                          if (r["task"], r["side"], r["arm"]) == (task, side, arm))
                        turn = row["turn"]
                        parts.append(f"**{profile}** returned {trial.grade(turn['text'], expected)}. "
                                     f"Input {turn['in_tokens']}, output {turn['out_tokens']} native tokens, "
                                     "one call. Raw L2" + block(turn["text"]))
                        parts.append(f"[Archive line {index}](../../results/{path.name}#L{index})")
            parts.append("\nA pair passes only when both payloads produce the exact expected JSON. "
                         "Quoted strings, booleans and numeric values keep their JSON types.")
        files[ROOT / "docs/examples" / f"{task}.md"] = "\n".join(parts) + "\n"
    parts = ["# S46 syntax comparison", "\nAll 256 scheduled first calls completed. "
             "Each row covers 16 calls and eight paired tasks. Each complete prompt, "
             "payload and raw response is available in the [example catalogue](../docs/examples/README.md).",
             "\n| Checkpoint / split | Rendering | Exact / 16 | Pairs / 8 | Format failures | Input | Output | Total |",
             "|---|---|---:|---:|---:|---:|---:|---:|"]
    for label, cells in summary.items():
        for arm, cell in cells.items():
            parts.append(f"| {label} | {arm} | {cell['exact']} | {cell['pairs']} | {cell['format']} | "
                         f"{cell['input']} | {cell['output']} | {cell['input'] + cell['output']} |")
    parts += ["\nEach non-English rendering adds a locally defined token or program in front of the same "
              "complete rule. Input cost includes that definition. These comparisons measure a rendering "
              "effect, with no attempt to remove parts of the underlying rule.",
              "\nThe reserved fixture shift changes names, quantities and graph depth. "
              "No prompt was tuned between splits. Two payloads per task and one greedy run per condition "
              "give diagnostic examples, with no estimate of real-world success rates.",
              "\nAcross these 256 calls, every non-English rendering consumed more total tokens "
              "than its checkpoint-and-split English control. Qwen's ASCII rendering passed four "
              "development pairs and three transfer pairs, versus three and two under English. "
              "Gemma's program rendering passed one pair in each split. A shorter-looking directive "
              "needs both accuracy and complete-token accounting before it can earn a saving.",
              "\nFull JSON equality is the primary score. A valid JSON answer with a wrong value is a "
              "decision failure. Invalid JSON is a format failure. No response was repaired or retried.",
              "\nRebuild and verify all prompt hashes, assignments and totals using "
              "`python experiments/build_syntax_catalogue.py --check`. "
              "[Study protocol](../experiments/syntax-showcase-protocol.md)"]
    files[ROOT / "results/syntax-showcase.md"] = "\n".join(parts) + "\n"
    files[ROOT / "results/syntax-showcase.json"] = json.dumps(summary, indent=2) + "\n"
    return files


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--check", action="store_true")
    args = parser.parse_args()
    files = build()
    for path, content in files.items():
        if args.check:
            if not path.exists() or path.read_text("utf-8") != content:
                raise ValueError(f"Stale generated card {path}")
        else:
            path.parent.mkdir(parents=True, exist_ok=True)
            path.write_text(content, encoding="utf-8", newline="\n")
    print(f"{len(files)} generated artifacts {'verified' if args.check else 'written'}")


if __name__ == "__main__":
    main()
