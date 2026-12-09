"""H2: change an omitted fact, then question the H1 encodings in fresh sessions."""
import argparse
import json
import random
from pathlib import Path

import handoff
import handoff_design as h1
import handoff_ids as h1b
import handoff_encoder as h1c

BASE = h1.CASES["base"]
HISTORIES = {"base": BASE, "later": BASE.replace("11:00 dispatch time PROPOSED",
                                                  "11:30 dispatch time PROPOSED")}
KEYS = {"base": "11:00", "later": "11:30"}
H1B_TWIN = {"base": h1b.HISTORY, "later": h1b.HISTORY.replace("14:45 dispatch", "15:10 dispatch")}
H1B_KEYS = {"base": "14:45", "later": "15:10"}
QUESTION = ("For shipment K17, what time did the dispatcher most recently propose for dispatch? "
            "Use only the supplied record. If the proposed time is absent, give UNKNOWN. "
            'Return only a JSON object {"proposed":"HH:MM"} or {"proposed":"UNKNOWN"}.')
HELP = {"history": "", "summary": "", "json": "",
        "mcl": " The handoff uses T|D: confirmed time and comma-separated open names; - means absent."}


def schedule():
    cells = [(case, arm) for case in HISTORIES for arm in h1.ARMS]
    random.Random(2269).shuffle(cells)
    return cells


def base_senders(rows, series, encoder_rows=None):
    saved = {r["arm"]: r["calls"][0] for r in rows if r["case"] == "base" and r["arm"] != "history"}
    if series == "h2c":
        scores = h1c.replay(encoder_rows, rows)
        eligible = [v["sender_and_receiver_ids"] for v in scores.values()]
        eligible += [v for k, v in h1b.replay(rows).items() if k.endswith("/summary/ids")]
        saved.update({r["arm"]: r["calls"][0] for r in encoder_rows if r["case"] == "base"})
    elif series == "h2b":
        scores = h1b.replay(rows)
        eligible = [v for k, v in scores.items() if k.endswith("/ids") and "/history/" not in k]
    else:
        scores = handoff.replay(rows)
        eligible = [v for k, v in scores.items() if not k.endswith("/history")]
    if not all(eligible):
        raise ValueError(f"{series} gate closed: a compressed arm failed the prerequisite task")
    return saved


def sender(series, arm, history):
    return h1c.sender(arm, history) if series == "h2c" and arm in h1c.ARMS else h1.sender(arm, history)


def get_packet(case, arm, saved, new, histories):
    if arm == "history":
        return histories[case]
    sender = saved[arm] if case == "base" else new
    return None if sender["error"] else sender["answer"]


def run_cell(case, arm, call, saved, series, histories):
    calls = []
    reused = None
    if arm != "history":
        if case == "base":
            reused = saved[arm]["id"]
        else:
            calls.append(call(f"{series}-{case}-{arm}-send", sender(series, arm, histories[case])))
    packet = get_packet(case, arm, saved, calls[0] if calls else None, histories)
    if packet is not None:
        calls.append(call(f"{series}-{case}-{arm}-receive", h1.messages(QUESTION + HELP[arm], packet)))
    return {"case": case, "arm": arm, "reused": reused, "calls": calls}


def replay(rows, saved, series, histories, keys):
    if [(r["case"], r["arm"]) for r in rows] != schedule():
        raise ValueError("Incomplete, duplicated or reordered H2 grid")
    outcomes = {}
    packets = {}
    for row in rows:
        case, arm = row["case"], row["arm"]
        cap_iter = iter(row["calls"])
        send = None
        reused = saved[arm]["id"] if case == "base" and arm != "history" else None
        if row["reused"] != reused:
            raise ValueError("Wrong reused sender reference")
        if arm != "history" and case != "base":
            send = next(cap_iter)
            handoff.verify_call(send, f"{series}-{case}-{arm}-send", sender(series, arm, histories[case]))
        packet = get_packet(case, arm, saved, send, histories)
        packets[case, arm] = packet
        category = "sender failure"
        if packet is not None:
            receiver = next(cap_iter)
            handoff.verify_call(receiver, f"{series}-{case}-{arm}-receive", h1.messages(QUESTION + HELP[arm], packet))
            try:
                ans = json.loads(receiver["answer"])
            except (TypeError, ValueError):
                ans = None
            if receiver["error"]:
                category = "receiver failure"
            elif ans == {"proposed": keys[case]}:
                category = "recovered"
            elif ans == {"proposed": "UNKNOWN"}:
                category = "abstained"
            else:
                category = "incorrect"
        if next(cap_iter, None) is not None:
            raise ValueError("Additional attempt in H2")
        outcomes[case + "/" + arm] = category
    return {"outcomes": outcomes, "byte_identical_user_packets": {
        a: packets["base", a] is not None and packets["base", a] == packets["later", a] for a in h1.ARMS}}


if __name__ == "__main__":
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("command", choices=["collect", "replay"])
    cli.add_argument("h1", type=Path)
    cli.add_argument("archive", type=Path)
    cli.add_argument("--series", choices=("h2", "h2b", "h2c"), default="h2")
    cli.add_argument("--encoder", type=Path, help="H1c encoder archive, required for h2c")
    args = cli.parse_args()
    if args.series == "h2c" and not args.encoder:
        cli.error("--encoder is required for h2c")
    saved = base_senders(handoff.read(args.h1), args.series, handoff.read(args.encoder) if args.encoder else None)
    histories, keys = (HISTORIES, KEYS) if args.series == "h2" else (H1B_TWIN, H1B_KEYS)
    if args.command == "collect":
        handoff.collect(args.archive, schedule(),
                        lambda case, arm, call: run_cell(case, arm, call, saved, args.series, histories),
                        "mcl-" + args.series)
    else:
        print(json.dumps(replay(handoff.read(args.archive), saved, args.series, histories, keys), indent=2))
