"""H5: resolve an immutable source reference when a question exceeds a packet's scope."""
import argparse
import json
from pathlib import Path

import handoff
import handoff_design as first
import handoff_dialect as dialect
import handoff_dialect_live as live
import handoff_two_queries as two

REFS = {"base": "record-817", "twin": "record-294"}
CATALOG = {REFS["base"]: live.HISTORY, REFS["twin"]: live.HISTORY.replace("18:10", "18:30")}
TARGETS = ("R24", "R42")


def selected(designer_rows, live_rows, tokenizer):
    choice = dialect.select(designer_rows, tokenizer)
    if not choice["eligible_for_live"]:
        raise ValueError("No frozen H4 live candidate")
    scores = live.replay(live_rows, choice["spec"])
    # Use the winning dialect if it passed the three paired coverage jobs, otherwise fall back to JSON.
    arm = "dialect" if all(v["both"] for k, v in scores.items() if k.endswith("/dialect")) else "json"
    if not all(v["both"] for k, v in scores.items() if k.endswith("/" + arm)):
        raise ValueError("No eligible state representation")
    parent = next(r["calls"][0] for r in live_rows if r["case"] == "base" and r["arm"] == arm)
    return arm, choice["spec"], parent


def compact_input(packet, ref):
    return json.dumps({"entity": "R24", "ref": ref, "state": packet}, separators=(",", ":"), ensure_ascii=False)


def question(target, compact, legend):
    task = f"What is the confirmed dispatch time for shipment {target}? "
    if compact:
        return (task + 'The envelope identifies which shipment the state describes. Use only explicit evidence. '
                'Return JSON {"time":"HH:MM"} if supported. Otherwise return {"lookup":true} to request the '
                'referenced log.' + (" " + legend if legend else ""))
    return task + 'Read the referenced original log. Return only JSON {"time":"HH:MM"} or {"time":null} if absent.'


def run_case(case, unused, call, arm, spec, parent):
    calls = []
    ref = REFS[case]
    if case == "twin":
        sent = call("h5-twin-send", live.sender(arm, CATALOG[ref], spec))
        calls.append(sent)
    else:
        sent = parent
    packet = None if sent["error"] else compact_input(sent["answer"], ref)
    legend = spec["legend"] if arm == "dialect" else ""
    for target in TARGETS:
        if packet is not None:
            calls.append(call(f"h5-{case}-{target}-compact", first.messages(question(target, True, legend), packet)))
        # Every cell has a full-history control. Its actual answer is shared by any route resolving this ref.
        calls.append(call(f"h5-{case}-{target}-full", first.messages(question(target, False, ""), CATALOG[ref])))
    return {"case": case, "ref": ref, "parent": parent["id"] if case == "base" else None, "calls": calls}


def is_lookup(c):
    obj = two.parsed(c["answer"])
    return not c["error"] and isinstance(obj, dict) and set(obj) == {"lookup"} and obj["lookup"] is True


def resolve(ref, registry):
    return registry.get(ref)


def routes(target, compact, full, ref, registry):
    """Reuse the already captured control response only when the exact referenced source resolves."""
    resolved = resolve(ref, registry)
    if resolved is not None and full["messages"][1]["content"] != resolved:
        raise ValueError("Full-history control differs from referenced source")
    fallback = [full] if resolved is not None else []
    compact_path = [compact] if compact else []
    reactive = list(compact_path)
    if compact and is_lookup(compact):
        reactive.extend(fallback)
    return {"full": [full], "packet_only": compact_path, "reactive": reactive,
            "schema": compact_path if target == "R24" else fallback}


def replay(rows, arm, spec, parent):
    if [r["case"] for r in rows] != ["base", "twin"]:
        raise ValueError("Incomplete or reordered H5 cases")
    cells = {}
    legend = spec["legend"] if arm == "dialect" else ""
    for row in rows:
        case = row["case"]
        ref = REFS[case]
        if row["ref"] != ref or row["parent"] != (parent["id"] if case == "base" else None):
            raise ValueError("Source or encoder provenance mismatch")
        caps = iter(row["calls"])
        sent = parent
        if case == "twin":
            sent = next(caps)
            handoff.verify_call(sent, "h5-twin-send", live.sender(arm, CATALOG[ref], spec))
        payload = None if sent["error"] else compact_input(sent["answer"], ref)
        for target in TARGETS:
            prefix = f"h5-{case}-{target}-"
            compact = None
            if payload is not None:
                compact = next(caps)
                handoff.verify_call(compact, prefix + "compact", first.messages(question(target, True, legend), payload))
            full = next(caps)
            handoff.verify_call(full, prefix + "full", first.messages(question(target, False, ""), CATALOG[ref]))
            key = {"time": "20:05" if target == "R24" else ("18:10" if case == "base" else "18:30")}
            paths = routes(target, compact, full, ref, CATALOG)
            cells[case + "/" + target] = {
                "lookup_requested": is_lookup(compact) if compact else None,
                "routes": {name: {"calls": [c["id"] for c in path],
                                  "correct": bool(path and not path[-1]["error"]
                                                  and two.parsed(path[-1]["answer"]) == key)}
                           for name, path in paths.items()}}
        if next(caps, None) is not None:
            raise ValueError("Unexpected additional H5 attempt")
    return cells


if __name__ == "__main__":
    import tiktoken
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("command", choices=["collect", "replay"])
    cli.add_argument("designers", type=Path)
    cli.add_argument("live", type=Path)
    cli.add_argument("archive", type=Path)
    args = cli.parse_args()
    arm, spec, parent = selected(handoff.read(args.designers), handoff.read(args.live),
                                 tiktoken.get_encoding("o200k_base"))
    if args.command == "collect":
        handoff.collect(args.archive, [("base", "lookup"), ("twin", "lookup")],
                        lambda case, name, call: run_case(case, name, call, arm, spec, parent), "mcl-h5")
    else:
        print(json.dumps(replay(handoff.read(args.archive), arm, spec, parent), indent=2))
