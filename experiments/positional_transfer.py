"""Transfer the frozen first-attempt S4 messages to GPT-5.6 Luna/xhigh."""

import argparse
import json
from pathlib import Path
import shutil
import subprocess
import tempfile
import time

import handoff
import permutation_trial as prior
import positional_trial as source

MODEL = "gpt-5.6-luna"
EFFORT = "xhigh"
ARCHIVE = handoff.ROOT / "results/s6-first-attempts.jsonl"


def grid():
    parents = handoff.read(handoff.ROOT / "results/s4-first-attempts.jsonl")
    checked = {r["id"]: c for r, c, _ in source.replay(parents)}
    if len(checked) != 64:
        raise ValueError("Incomplete S4 parent grid")
    return [
        {**r, "id": r["id"].replace("s4-", "s6-", 1), "messages": checked[r["id"]]["messages"]}
        for r in source.schedule()
    ]


def profile_client(raw, series):
    executable = shutil.which("codex.cmd") or shutil.which("codex")
    if not executable:
        raise RuntimeError("Codex client unavailable")
    version = subprocess.check_output([executable, "--version"], text=True).strip()

    def invoke(ident, messages):
        wrapper = (
            "Answer the user directly in English. Use no tools. Return only your answer to the task.\n\n"
            + messages[0]["content"]
        )
        cap = dict(
            id=ident,
            messages=messages,
            wrapper=wrapper,
            client=version,
            model=MODEL,
            effort=EFFORT,
            answer=None,
            usage=None,
            item_types=[],
            error=None,
            exit_code=None,
        )
        start = time.monotonic()
        events = []
        with tempfile.TemporaryDirectory() as temporary:
            path = Path(temporary) / "instructions.txt"
            path.write_text(wrapper, encoding="utf-8")
            args = [
                executable,
                "exec",
                "--ignore-user-config",
                "--ephemeral",
                "--disable",
                "shell_tool",
                "--disable",
                "unified_exec",
                "--skip-git-repo-check",
                "-s",
                "read-only",
                "-m",
                MODEL,
                "-c",
                "model_reasoning_effort=" + EFFORT,
                "-c",
                "model_instructions_file=" + json.dumps(path.as_posix()),
                "--json",
                "-",
            ]
            try:
                result = subprocess.run(
                    args,
                    cwd=temporary,
                    input=messages[1]["content"],
                    capture_output=True,
                    text=True,
                    encoding="utf-8",
                    errors="replace",
                    timeout=120,
                )
                cap["exit_code"] = result.returncode
                events = [json.loads(line) for line in result.stdout.splitlines() if line.startswith("{")]
                items = [e["item"] for e in events if e["type"] == "item.completed"]
                cap["item_types"] = [i["type"] for i in items]
                cap["answer"] = next(
                    (i["text"] for i in reversed(items) if i["type"] == "agent_message"), None
                )
                cap["usage"] = next(
                    (e.get("usage") for e in reversed(events) if e["type"] == "turn.completed"), None
                )
                if (
                    result.returncode
                    or not cap["answer"]
                    or not cap["usage"]
                    or set(cap["item_types"]) - {"agent_message", "reasoning"}
                ):
                    cap["error"] = "client_error"
            except (OSError, ValueError, KeyError, subprocess.TimeoutExpired) as exc:
                cap["error"] = type(exc).__name__
        cap["seconds"] = round(time.monotonic() - start, 6)
        with (raw / (ident + ".json")).open("x", encoding="utf-8") as file:
            json.dump({**cap, "series": series, "events": events}, file, ensure_ascii=True)
        return cap

    return invoke


def replay(caps):
    expected = {r["id"]: r for r in grid()}
    seen = set()
    scored = []
    for c in caps:
        if c["id"] in seen or c["id"] not in expected:
            raise ValueError(f"Unknown or duplicate assignment {c['id']}")
        seen.add(c["id"])
        r = expected[c["id"]]
        handoff.verify_call(c, r["id"], r["messages"], model=MODEL, effort=EFFORT)
        scored.append((r, c, prior.grade(c, r["key"])))
    return scored


if __name__ == "__main__":
    from collections import Counter

    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("command", choices=["collect", "replay"])
    args = cli.parse_args()
    if args.command == "collect":
        prior.collect("s6", ARCHIVE, assignments=grid(), series="mcl-s6", client_factory=profile_client)
    else:
        print(Counter((r["arm"], s) for r, _, s in replay(handoff.read(ARCHIVE))))
