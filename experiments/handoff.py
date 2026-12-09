"""Collect first-attempt handoff trials and replay their recorded message chain."""
import argparse
import json
import shutil
import subprocess
import sys
import time
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

import handoff_design as design

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "vendor/prompt-syntax-operators/research/analysis"))
from client_pilot import capture


def make_client(raw_dir, series):
    exe = shutil.which("codex.cmd") or shutil.which("codex")
    if not exe:
        raise RuntimeError("Codex client is unavailable")
    version = subprocess.check_output([exe, "--version"], text=True).strip()

    def call(ident, messages):
        start = time.monotonic()
        error = None
        try:
            record = capture({"id": ident, "messages": messages}, raw_dir, exe, version, series)
        except (RuntimeError, subprocess.SubprocessError, OSError, ValueError) as exc:
            error = type(exc).__name__
            saved = raw_dir / (ident + ".json")
            record = json.loads(saved.read_text(encoding="utf-8")) if saved.exists() else {}
            if isinstance(exc, subprocess.TimeoutExpired) and exc.stdout:
                partial = exc.stdout if isinstance(exc.stdout, bytes) else exc.stdout.encode()
                (raw_dir / (ident + ".partial-output")).write_bytes(partial)
        return dict(id=ident, messages=messages, answer=record.get("answer"), usage=record.get("usage"),
                    seconds=record.get("elapsed_seconds", time.monotonic() - start),
                    wrapper=record.get("instruction_file_text"), client=version,
                    model=record.get("model", "gpt-6-luna"), effort=record.get("effort", "xhigh"),
                    exit_code=record.get("exit_code"), item_types=record.get("item_types"), error=error)
    return call


def run_cell(case, arm, call):
    calls = []
    packet = design.CASES[case]
    if arm != "history":
        sent = call(f"h1-{case}-{arm}-send", design.sender(arm, packet))
        calls.append(sent)
        packet = None if sent["error"] else sent["answer"]
    if packet is not None:
        calls.append(call(f"h1-{case}-{arm}-receive", design.receiver(arm, packet)))
    return {"case": case, "arm": arm, "calls": calls}


def collect(destination, cells, run, series):
    raw = ROOT / ".runs" / destination.stem
    if destination.exists() or raw.exists():
        raise FileExistsError("Choose a fresh archive and raw capture directory for a new series")
    raw.mkdir(parents=True)
    call = make_client(raw, series)
    with destination.open("x", encoding="utf-8", newline="\n") as out, ThreadPoolExecutor(3) as pool:
        # Submission order is frozen; simultaneous completions may differ.
        for cell, row in zip(cells, pool.map(lambda args: run(*args, call), cells), strict=True):
            out.write(json.dumps(row, ensure_ascii=True) + "\n")
            out.flush()
            print(*cell, len(row["calls"]), flush=True)


def valid_answer(answer, key):
    try:
        result = json.loads(answer)
    except (TypeError, ValueError):
        return False
    return result == {"time": key[0], "open": key[1]}


def verify_call(cap, expected_id, expected_messages, *, model="gpt-6-luna", effort="xhigh"):
    if cap["id"] != expected_id or cap["messages"] != expected_messages:
        raise ValueError(f"Incorrect message chain at {expected_id}")
    if not cap["error"]:
        expected_wrapper = ("Answer the user directly in English. Use no tools. "
                            "Return only your answer to the task.\n\n" + expected_messages[0]["content"])
        if (cap["model"] != model or cap["effort"] != effort or cap["exit_code"] != 0
                or cap["wrapper"] != expected_wrapper or not cap["answer"] or not cap["usage"]
                or "agent_message" not in cap["item_types"]
                or set(cap["item_types"]) - {"agent_message", "reasoning"}):
            raise ValueError(f"Unexpected client capture at {expected_id}")


def replay(rows):
    if [(r["case"], r["arm"]) for r in rows] != design.schedule():
        raise ValueError("Incomplete, duplicated or reordered assignment grid")
    result = {}
    for row in rows:
        case, arm = row["case"], row["arm"]
        caps = iter(row["calls"])
        packet = design.CASES[case]
        if arm != "history":
            sent = next(caps)
            verify_call(sent, f"h1-{case}-{arm}-send", design.sender(arm, packet))
            packet = None if sent["error"] else sent["answer"]
        usable = False
        if packet is not None:
            recv = next(caps)
            verify_call(recv, f"h1-{case}-{arm}-receive", design.receiver(arm, packet))
            usable = not recv["error"] and valid_answer(recv["answer"], design.KEY[case])
        if next(caps, None) is not None:
            raise ValueError("Unexpected additional attempt")
        result[case + "/" + arm] = usable
    return result


def read(path):
    return [json.loads(line) for line in path.read_text(encoding="utf-8").splitlines()]


if __name__ == "__main__":
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("command", choices=["collect", "replay"])
    cli.add_argument("archive", type=Path)
    args = cli.parse_args()
    if args.command == "collect":
        collect(args.archive, design.schedule(), run_cell, "mcl-h1")
    else:
        print(json.dumps(replay(read(args.archive)), indent=2))
