"""H1c: add canonical dependency IDs to structured senders, keeping receivers fixed."""
import argparse
import json
from pathlib import Path

import handoff
import handoff_ids as h1b

ARMS = ("json", "mcl")


def schedule():
    return [cell for cell in h1b.schedule() if cell[1] in ARMS]


def sender(arm, history):
    messages = h1b.h1.sender(arm, history)
    messages[0]["content"] += h1b.IDS
    return messages


def run_cell(case, arm, call):
    send = call(f"h1c-{case}-{arm}-send", sender(arm, h1b.HISTORIES[case]))
    calls = [send]
    if not send["error"]:
        calls.append(call(f"h1c-{case}-{arm}-ids", h1b.receiver(arm, send["answer"], "ids")))
    return {"case": case, "arm": arm, "calls": calls}


def normalized(answer, key):
    """Retrospective alias-only control. Preserve cardinality, ordering and other fields."""
    try:
        obj = json.loads(answer)
    except (ValueError, TypeError):
        return False
    if not isinstance(obj, dict) or not isinstance(obj.get("open"), list):
        return False
    aliases = {"carrier booking": "carrier", "dock reservation": "dock"}
    if not all(isinstance(item, str) for item in obj["open"]):
        return False
    obj["open"] = [aliases.get(item, item) for item in obj["open"]]
    return obj == {"time": key[0], "open": key[1]}


def replay(rows, reference):
    old = h1b.replay(reference)
    if [(r["case"], r["arm"]) for r in rows] != schedule():
        raise ValueError("Incomplete, duplicated or reordered H1c grid")
    scores = {}
    for row in rows:
        case, arm = row["case"], row["arm"]
        caps = iter(row["calls"])
        send = next(caps)
        handoff.verify_call(send, f"h1c-{case}-{arm}-send", sender(arm, h1b.HISTORIES[case]))
        ok = False
        if not send["error"]:
            cap = next(caps)
            handoff.verify_call(cap, f"h1c-{case}-{arm}-ids", h1b.receiver(arm, send["answer"], "ids"))
            ok = not cap["error"] and handoff.valid_answer(cap["answer"], h1b.KEYS[case])
        if next(caps, None) is not None:
            raise ValueError("Additional H1c attempt")
        scores[case + "/" + arm] = {"receiver_ids_only": old[case + "/" + arm + "/ids"],
                                    "sender_and_receiver_ids": ok}
    return scores


if __name__ == "__main__":
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("command", choices=["collect", "replay"])
    cli.add_argument("reference", type=Path)
    cli.add_argument("archive", type=Path)
    args = cli.parse_args()
    reference = handoff.read(args.reference)
    checked = h1b.replay(reference)
    if args.command == "collect":
        if all(v for k, v in checked.items() if k.endswith("/json/ids") or k.endswith("/mcl/ids")):
            raise ValueError("H1c repair gate closed")
        handoff.collect(args.archive, schedule(), run_cell, "mcl-h1c")
    else:
        print(json.dumps(replay(handoff.read(args.archive), reference), indent=2))
