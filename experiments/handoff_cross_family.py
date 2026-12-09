"""Replay the immutable H7 receiver messages on an independently authenticated Claude client."""
import argparse
import json
import random
import shutil
import subprocess
import tempfile
import time
from pathlib import Path

import handoff
import handoff_transfer as transfer


def grid():
    rows = handoff.read(handoff.ROOT / "results/h7-first-attempts.jsonl")
    caps = [(row["case"], cap) for row in rows for cap in row["calls"][1:]]
    if len(caps) != 16 or len({c["id"] for _, c in caps}) != 16:
        raise ValueError("Incomplete H7 receiver grid")
    random.Random(1010).shuffle(caps)
    return caps


def collect(path):
    exe = shutil.which("claude")
    if not exe:
        raise RuntimeError("Claude CLI unavailable")
    version = subprocess.check_output([exe, "--version"], text=True).strip()
    with path.open("x", encoding="utf-8", newline="\n") as out:
        for case, parent in grid():
            args = [exe, "-p", "--model", "haiku", "--output-format", "json", "--tools", "",
                    "--disable-slash-commands", "--strict-mcp-config", "--setting-sources", "",
                    "--no-session-persistence", "--max-budget-usd", "0.10", "--system-prompt", parent["wrapper"]]
            row = {"parent": parent["id"], "version": version, "requested_model": "haiku",
                   "system": parent["wrapper"], "user": parent["messages"][1]["content"]}
            start = time.monotonic()
            with tempfile.TemporaryDirectory() as temp:
                try:
                    p = subprocess.run(args, cwd=temp, input=row["user"], capture_output=True,
                                       text=True, encoding="utf-8", timeout=90)
                    rec = json.loads(p.stdout)
                    row.update(exit=p.returncode, subtype=rec.get("subtype"), turns=rec.get("num_turns"),
                               models=list((rec.get("modelUsage") or {}).keys()), usage=rec.get("usage"),
                               reported_usd=rec.get("total_cost_usd"))
                    if p.returncode or rec.get("is_error") or rec.get("subtype") != "success":
                        row["error"] = "client_error"
                    else:
                        row["answer"] = rec["result"]
                except (OSError, ValueError, KeyError, subprocess.TimeoutExpired) as exc:
                    row["error"] = type(exc).__name__
            row["seconds"] = round(time.monotonic() - start, 3)
            out.write(json.dumps(row, ensure_ascii=True) + "\n")
            out.flush()
            print(row["parent"], row.get("error", "returned"), flush=True)
            if row.get("error"):
                break


def replay(rows):
    cells = {}
    scheduled = grid()
    if len(rows) > len(scheduled):
        raise ValueError("More observations than scheduled")
    for (case, cap), row in zip(scheduled, rows):
        if (row["parent"], row["system"], row["user"]) != (cap["id"], cap["wrapper"], cap["messages"][1]["content"]):
            raise ValueError("Changed receiver input or assignment")
        role = cap["id"].rsplit("-", 1)[1]
        c, p, deps = transfer.KEYS[case]
        key = {"time": c, "open": deps} if role == "dispatch" else {"proposed": p}
        cells[cap["id"]] = {"luna": transfer.two.parsed(cap["answer"]) == key,
                            "claude": None if row.get("error") else transfer.two.parsed(row.get("answer")) == key}
    return {"scheduled": len(scheduled), "attempted": len(rows),
            "errors": sum(bool(r.get("error")) for r in rows), "cells": cells}


if __name__ == "__main__":
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("command", choices=["collect", "replay"])
    cli.add_argument("archive", type=Path)
    args = cli.parse_args()
    if args.command == "collect":
        collect(args.archive)
    else:
        print(json.dumps(replay(handoff.read(args.archive)), indent=2))
