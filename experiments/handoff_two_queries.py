"""H3: one sender and two independent questions about the same actual handoff."""
import argparse
import json
import random
from pathlib import Path

import handoff
import handoff_design as h1

HISTORY = """Next shift log. The target shipment is R24. Entries are in event order.
A dispatcher opened carrier booking and dock reservation for R24.
For R42, a separate shipment, the confirmed dispatch is 18:25 and the suggested replacement is 19:10.
The R24 planner recorded a confirmed dispatch of 16:10.
For R24 the dock reservation was completed. Carrier booking remains open.
The dispatcher recorded a proposal to dispatch R24 at 16:50. This entry changes no other status.
R42 returned to its original carrier. No other R24 entries were made."""
HISTORIES = {"base": HISTORY,
             "proposal_changed": HISTORY.replace("dispatch R24 at 16:50", "dispatch R24 at 17:20"),
             "no_confirmation": HISTORY.replace("a confirmed dispatch of 16:10", "that no dispatch had been confirmed"),
             "no_proposal": HISTORY.replace("a proposal to dispatch R24 at 16:50", "that no time had been proposed for R24")}
KEYS = {"base": ("16:10", "16:50"), "proposal_changed": ("16:10", "17:20"),
        "no_confirmation": (None, "16:50"), "no_proposal": ("16:10", None)}
OPEN = ["carrier"]
GOAL = ("Handoff shipment R24 to two fresh readers. Preserve its latest explicitly confirmed dispatch "
        "time, latest explicitly proposed dispatch time and all currently open dependencies. Keep confirmed "
        "and proposed times distinct. Use IDs carrier for carrier booking and dock for dock reservation.")
FORMS = {
    "summary": "Use a concise English summary. State explicitly if a time is absent.",
    "json": "Use only JSON keys confirmed, proposed, open. Times are HH:MM or null. Open is a list of IDs.",
    "mcl": "Use only C|P|D. C and P are the confirmed and proposed HH:MM or - if absent. "
           "D is comma-separated open IDs or - if none.",
}
READ = {
    "dispatch": ("For R24 return only JSON keys time (latest confirmed dispatch, HH:MM or null) and "
                 "open (sorted array of open dependency IDs: carrier for carrier booking, dock for dock reservation)."),
    "proposal": ('For R24 return only JSON {"proposed":"HH:MM"} with the latest explicitly proposed dispatch. '
                 'Use JSON null if no time was proposed.'),
}
LEGEND = " C|P|D means confirmed time, proposed time, open dependency IDs. - means absent."


def schedule():
    cells = [(case, arm) for case in HISTORIES for arm in h1.ARMS]
    random.Random(4901).shuffle(cells)
    return cells


def readers(case, arm):
    # Alternate which independent reader executes first. Readers never see one another's answer.
    return ("proposal", "dispatch") if (list(HISTORIES).index(case) + h1.ARMS.index(arm)) % 2 else ("dispatch", "proposal")


def sender(arm, history):
    return h1.messages(GOAL + " " + FORMS[arm], history)


def receiver(arm, kind, packet):
    return h1.messages(READ[kind] + (LEGEND if arm == "mcl" else ""), packet)


def run_cell(case, arm, call):
    calls = []
    packet = HISTORIES[case]
    if arm != "history":
        send = call(f"h3-{case}-{arm}-send", sender(arm, packet))
        calls.append(send)
        packet = None if send["error"] else send["answer"]
    if packet is not None:
        for kind in readers(case, arm):
            calls.append(call(f"h3-{case}-{arm}-{kind}", receiver(arm, kind, packet)))
    return {"case": case, "arm": arm, "calls": calls}


def parsed(text):
    try:
        return json.loads(text)
    except (ValueError, TypeError):
        return None


def state_ok(case, arm, packet):
    confirmed, proposed = KEYS[case]
    if arm == "mcl":
        return packet == "|".join((confirmed or "-", proposed or "-", ",".join(OPEN)))
    if arm == "json":
        return parsed(packet) == {"confirmed": confirmed, "proposed": proposed, "open": OPEN}
    return None


def replay(rows):
    if [(r["case"], r["arm"]) for r in rows] != schedule():
        raise ValueError("Incomplete, duplicated or reordered H3 grid")
    scores = {}
    for row in rows:
        case, arm = row["case"], row["arm"]
        caps = iter(row["calls"])
        packet = HISTORIES[case]
        if arm != "history":
            send = next(caps)
            handoff.verify_call(send, f"h3-{case}-{arm}-send", sender(arm, packet))
            packet = None if send["error"] else send["answer"]
        outcome = {"canonical_packet": state_ok(case, arm, packet)}
        for kind in readers(case, arm):
            ok = False
            if packet is not None:
                cap = next(caps)
                handoff.verify_call(cap, f"h3-{case}-{arm}-{kind}", receiver(arm, kind, packet))
                key = ({"time": KEYS[case][0], "open": OPEN} if kind == "dispatch"
                       else {"proposed": KEYS[case][1]})
                ok = not cap["error"] and parsed(cap["answer"]) == key
            outcome[kind] = ok
        if next(caps, None) is not None:
            raise ValueError("Unexpected additional H3 attempt")
        outcome["both"] = outcome["dispatch"] and outcome["proposal"]
        scores[case + "/" + arm] = outcome
    return scores


if __name__ == "__main__":
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("command", choices=["collect", "replay"])
    cli.add_argument("archive", type=Path)
    args = cli.parse_args()
    if args.command == "collect":
        handoff.collect(args.archive, schedule(), run_cell, "mcl-h3")
    else:
        print(json.dumps(replay(handoff.read(args.archive)), indent=2))
