"""Prepare, measure and score the four-packet M0 development pilot."""
import argparse
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
COORDINATION = ROOT / "vendor/prompt-syntax-operators/research/analysis/coordination"
sys.path.insert(0, str(COORDINATION))
try:
    from g15_design import CASES
except ModuleNotFoundError as exc:
    raise SystemExit("Initialize the pinned submodule with git submodule update --init --recursive") from exc

ARMS = ("english", "operators", "mcl")
KEY = {"base": ("READY", 5), "only_a": ("SHORT", -3),
       "only_b": ("SHORT", -4), "discrepancy": ("AUDIT", None)}


def instructions(arm):
    return (ROOT / "candidates/m0" / (arm + ".txt")).read_text(encoding="utf-8").strip()


def requests():
    for case, packet in CASES.items():
        user = json.dumps(packet, sort_keys=True, separators=(",", ":"))
        for arm in ARMS:
            yield {"id": case + "/" + arm, "messages": [
                {"role": "system", "content": instructions(arm)},
                {"role": "user", "content": user}]}


def correct(answer, key):
    if not isinstance(answer, str):
        return False
    try:
        value = json.loads(answer)
    except ValueError:
        return False
    if not isinstance(value, dict) or set(value) != {"decision", "delta"}:
        return False
    decision, delta = key
    return (value["decision"] == decision and type(value["delta"]) is type(delta)
            and value["delta"] == delta)


def score(rows):
    expected = {r["id"] for r in requests()}
    seen = set()
    totals = {arm: {"scheduled": len(KEY), "recorded": 0, "usable": 0} for arm in ARMS}
    for row in rows:
        ident = row["id"]
        if ident not in expected or ident in seen:
            raise ValueError(f"Unknown or duplicate assignment: {ident}")
        seen.add(ident)
        case, arm = ident.split("/")
        totals[arm]["recorded"] += 1
        if not row.get("error") and correct(row.get("answer"), KEY[case]):
            totals[arm]["usable"] += 1
    return {"arms": totals, "missing": sorted(expected - seen)}


def measure(encoding_name):
    import tiktoken
    encoder = tiktoken.get_encoding(encoding_name)
    counts = {}
    for arm in ARMS:
        prompt = instructions(arm)
        counts[arm] = {"utf8_bytes": len(prompt.encode()), "L0_tokens": len(encoder.encode(prompt))}
    return {"encoding": encoding_name, "scope": "complete L0 only, including legend", "arms": counts}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    sub = parser.add_subparsers(dest="command", required=True)
    sub.add_parser("prepare")
    sub.add_parser("measure").add_argument("--encoding", required=True)
    sub.add_parser("score").add_argument("observations", type=Path)
    args = parser.parse_args()
    if args.command == "prepare":
        for row in requests():
            print(json.dumps(row, ensure_ascii=True))
    elif args.command == "measure":
        print(json.dumps(measure(args.encoding), indent=2))
    else:
        with args.observations.open(encoding="utf-8-sig") as src:
            print(json.dumps(score(json.loads(line) for line in src if line.strip()), indent=2))


if __name__ == "__main__":
    main()
