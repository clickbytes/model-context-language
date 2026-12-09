"""H1b: receiver-only clarification, paired on the same first-encoder output."""
import argparse
import json
import random
from pathlib import Path

import handoff
import handoff_design as h1

HISTORY = """Resume the day shift for shipment K17. The transfer log is chronological.
07:30 K17: The carrier booking and dock reservation were opened. Each needs its own completion.
07:45 K71: Dispatch was confirmed for 08:15. Carrier booking was completed for K71.
08:10 K17: The dispatcher confirmed dispatch at 13:20 for this shipment.
08:25 K17: The bay schedule changed. This note leaves all dependency statuses as they were.
08:40 K17: The dock reservation was COMPLETED.
08:55 K17: The 14:45 dispatch was marked PROPOSED.
09:05 K17: Carrier booking is OPEN. End of transfer log."""
HISTORIES = {
    "base": HISTORY,
    "confirmed": HISTORY.replace("14:45 dispatch was marked PROPOSED", "14:45 dispatch was marked CONFIRMED"),
    "both": HISTORY.replace("dock reservation was COMPLETED", "dock reservation remained OPEN"),
    "no_time": HISTORY.replace("dispatcher confirmed dispatch at 13:20", "dispatcher proposed dispatch at 13:20"),
}
KEYS = {"base": ("13:20", ["carrier"]), "confirmed": ("14:45", ["carrier"]),
        "both": ("13:20", ["carrier", "dock"]), "no_time": (None, ["carrier"])}
IDS = " Use ID carrier for carrier booking and ID dock for dock reservation."


def schedule():
    cells = [(case, arm) for case in HISTORIES for arm in h1.ARMS]
    random.Random(2261).shuffle(cells)
    return cells


def variants(case, arm):
    # Balance which receiver runs first within each arm and each case.
    flip = (list(HISTORIES).index(case) + h1.ARMS.index(arm)) % 2
    return ("ids", "original") if flip else ("original", "ids")


def receiver(arm, packet, variant):
    return h1.messages(h1.ROLE + h1.READ[arm] + (IDS if variant == "ids" else ""), packet)


def run_cell(case, arm, call):
    calls = []
    packet = HISTORIES[case]
    if arm != "history":
        send = call(f"h1b-{case}-{arm}-send", h1.sender(arm, packet))
        calls.append(send)
        packet = None if send["error"] else send["answer"]
    if packet is not None:
        for var in variants(case, arm):
            calls.append(call(f"h1b-{case}-{arm}-{var}", receiver(arm, packet, var)))
    return {"case": case, "arm": arm, "calls": calls}


def replay(rows):
    if [(r["case"], r["arm"]) for r in rows] != schedule():
        raise ValueError("Incomplete, duplicated or reordered H1b grid")
    scores = {}
    for row in rows:
        case, arm = row["case"], row["arm"]
        caps = iter(row["calls"])
        packet = HISTORIES[case]
        if arm != "history":
            send = next(caps)
            handoff.verify_call(send, f"h1b-{case}-{arm}-send", h1.sender(arm, packet))
            packet = None if send["error"] else send["answer"]
        for var in variants(case, arm):
            ok = False
            if packet is not None:
                cap = next(caps)
                handoff.verify_call(cap, f"h1b-{case}-{arm}-{var}", receiver(arm, packet, var))
                ok = not cap["error"] and handoff.valid_answer(cap["answer"], KEYS[case])
            scores[case + "/" + arm + "/" + var] = ok
        if next(caps, None) is not None:
            raise ValueError("Unexpected additional H1b attempt")
    return scores


if __name__ == "__main__":
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("command", choices=["collect", "replay"])
    cli.add_argument("archive", type=Path)
    args = cli.parse_args()
    if args.command == "collect":
        handoff.collect(args.archive, schedule(), run_cell, "mcl-h1b")
    else:
        print(json.dumps(replay(handoff.read(args.archive)), indent=2))
