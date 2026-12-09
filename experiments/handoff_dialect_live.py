"""Fresh evaluation of a selected dialect, JSON and labeled English."""
import argparse
import json
import random
from pathlib import Path

import handoff
import handoff_design as first
import handoff_dialect as dialect
import handoff_two_queries as two

HISTORY = """R24 shift handover. The carrier booking and dock reservation for R24 were opened.
The latest confirmed R24 dispatch was recorded as 20:05.
The dock team for another shipment R42 completed its dock reservation; its confirmed dispatch is 18:10.
The R24 planner marked its 21:35 dispatch PROPOSED. That entry refers to R24 alone.
The R24 dispatcher completed the carrier booking. End of log."""
HISTORIES = {"base": HISTORY,
             "accepted": HISTORY.replace("21:35 dispatch PROPOSED", "21:35 dispatch CONFIRMED"),
             "closed": HISTORY.replace("completed the carrier booking.", "completed the carrier booking and dock reservation.")}
STATES = {"base": ("20:05", "21:35", ["dock"]), "accepted": ("21:35", None, ["dock"]),
          "closed": ("20:05", "21:35", [])}
ARMS = ("json", "english", "dialect")


def schedule():
    cells = [(case, arm) for case in HISTORIES for arm in ARMS]
    random.Random(4902).shuffle(cells)
    return cells


def sender(arm, history, spec):
    if arm == "json":
        return two.sender("json", history)
    if arm == "english":
        form = "Use exactly: confirmed C; proposed P; open D. Times are HH:MM or none. D is comma-joined IDs or none."
    else:
        fmt = json.dumps(spec, ensure_ascii=False, separators=(",", ":"), sort_keys=True)
        form = ("Substitute confirmed HH:MM for {C}, proposed HH:MM for {P}, joined sorted IDs for {D} "
                "in pattern. Use null for absent times, empty for an empty list and the given ID spellings. "
                "Return only the resulting packet. Encoding specification: " + fmt)
    return first.messages(two.GOAL + " " + form, history)


def receiver(arm, role, packet, spec):
    legend = spec["legend"] if arm == "dialect" else ""
    return first.messages(two.READ[role] + (" " + legend if legend else ""), packet)


def roles(case, arm):
    return ("dispatch", "proposal") if (list(STATES).index(case) + ARMS.index(arm)) % 2 else ("proposal", "dispatch")


def run_cell(case, arm, call, spec):
    sent = call(f"h4-{case}-{arm}-send", sender(arm, HISTORIES[case], spec))
    caps = [sent]
    if not sent["error"]:
        for role in roles(case, arm):
            caps.append(call(f"h4-{case}-{arm}-{role}", receiver(arm, role, sent["answer"], spec)))
    return {"case": case, "arm": arm, "calls": caps}


def replay(rows, spec):
    if [(r["case"], r["arm"]) for r in rows] != schedule():
        raise ValueError("Incomplete or reordered H4 cells")
    scores = {}
    for r in rows:
        case, arm = r["case"], r["arm"]
        state = STATES[case]
        caps = iter(r["calls"])
        sent = next(caps)
        handoff.verify_call(sent, f"h4-{case}-{arm}-send", sender(arm, HISTORIES[case], spec))
        wanted = dialect.render(spec, state) if arm == "dialect" else dialect.control(arm, state)
        scores[case + "/" + arm] = cell = {"canonical_bytes": sent["answer"] == wanted and not sent["error"]}
        for role in roles(case, arm):
            key = {"time": state[0], "open": state[2]} if role == "dispatch" else {"proposed": state[1]}
            ok = False
            if not sent["error"]:
                cap = next(caps)
                handoff.verify_call(cap, f"h4-{case}-{arm}-{role}", receiver(arm, role, sent["answer"], spec))
                ok = not cap["error"] and two.parsed(cap["answer"]) == key
            cell[role] = ok
        if next(caps, None) is not None:
            raise ValueError("Unexpected additional H4 attempt")
        cell["both"] = cell["dispatch"] and cell["proposal"]
    return scores


if __name__ == "__main__":
    import tiktoken
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("command", choices=["collect", "replay"])
    cli.add_argument("designers", type=Path)
    cli.add_argument("archive", type=Path)
    args = cli.parse_args()
    choice = dialect.select(handoff.read(args.designers), tiktoken.get_encoding("o200k_base"))
    if not choice["eligible_for_live"]:
        raise SystemExit("Training gate closed")
    spec = choice["spec"]
    if args.command == "collect":
        handoff.collect(args.archive, schedule(), lambda case, arm, call: run_cell(case, arm, call, spec), "mcl-h4")
    else:
        print(json.dumps(replay(handoff.read(args.archive), spec), indent=2))
