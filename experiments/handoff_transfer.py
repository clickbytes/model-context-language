"""H7: one open-vocabulary state extraction, two wire formats, two new domains."""
import argparse
import json
import random
import re
from pathlib import Path

import handoff
import handoff_design as first
import handoff_dialect as dialect
import handoff_host_codec as codec
import handoff_two_queries as two

THEATER = """Target performance AX. Performance BX has its own confirmed start at 19:45.
AX opened dependencies lights and sound. Its producer confirmed 18:20 and later proposed 18:55.
The AX supervisor marked lights completed. The AX sound dependency is OPEN. BX sound is completed."""
PRESS = """Target print job AX. Print job BX had a confirmed pickup time of 06:20.
AX opened dependencies ink and proof. Its editor proposed pickup at 07:40. No pickup time is confirmed for AX.
The AX proof was completed. The AX ink dependency is open. BX ink is completed."""
HISTORIES = {"theater": THEATER, "theater_closed": THEATER.replace("sound dependency is OPEN", "sound dependency is COMPLETED"),
             "press": PRESS, "press_accepted": PRESS.replace("No pickup time is confirmed for AX.",
                                                           "The AX editor later confirmed pickup at 07:40.")}
KEYS = {"theater": ("18:20", "18:55", ["sound"]), "theater_closed": ("18:20", "18:55", []),
        "press": (None, "07:40", ["ink"]), "press_accepted": ("07:40", "07:40", ["ink"])}
SENDER = ("Extract the state of target AX from the log. Return exactly JSON keys confirmed (most recent "
          "explicitly confirmed time, HH:MM or null), proposed (most recent explicitly proposed time, "
          "HH:MM or null, even if later accepted), open (alphabetically sorted list of currently open "
          "dependency IDs as written in the log). Each ID is a lowercase word. Disregard other targets.")
READ = {
    "dispatch": 'For AX return only JSON keys time (confirmed HH:MM or null) and open (sorted open dependency IDs).',
    "proposal": 'For AX return only JSON key proposed (most recently proposed HH:MM, even if later accepted, or null).',
}
ARMS = ("json", "dialect")


def checked(text):
    obj = json.loads(text, object_pairs_hook=codec.unique_object)
    if not isinstance(obj, dict) or set(obj) != {"confirmed", "proposed", "open"}:
        raise ValueError("Invalid state fields")
    ids = obj["open"]
    if (not isinstance(ids, list) or not all(isinstance(s, str) and re.fullmatch("[a-z]+", s) for s in ids)
            or sorted(set(ids)) != ids):
        raise ValueError("Invalid literal dependency IDs")
    # Reuse the known time validator without imposing the older dependency vocabulary.
    c, p, _ = codec.decode_state(json.dumps(obj | {"open": []}))
    return c, p, ids


def packet(arm, spec, state):
    if arm == "json":
        return dialect.control(arm, state)
    if spec["legend"] or spec["carrier"] != "carrier" or spec["dock"] != "dock":
        raise ValueError("Registered transfer requires the selected literal-ID dialect")
    # Substitute a literal list here; slot names from another domain may overlap specification keys.
    c, p, deps = state
    return (spec["pattern"].replace("{C}", c or spec["null"]).replace("{P}", p or spec["null"])
            .replace("{D}", spec["join"].join(deps) if deps else spec["empty"]))


def schedule():
    cases = list(HISTORIES)
    random.Random(7412).shuffle(cases)
    return [(case, "joint") for case in cases]


def receivers(case):
    pairs = [(arm, role) for arm in ARMS for role in READ]
    random.Random("H7-" + case).shuffle(pairs)
    return pairs


def state_from(sent, spec):
    try:
        if sent["error"]:
            return None
        state = checked(sent["answer"])
        if state[2] and (spec["join"].join(state[2]) == spec["empty"]
                         or any(spec["join"] in item for item in state[2])):
            return None
        return state
    except (TypeError, ValueError):
        return None


def run_case(case, unused, call, spec):
    sent = call(f"h7-{case}-source", first.messages(SENDER, HISTORIES[case]))
    calls = [sent]
    state = state_from(sent, spec)
    if state is not None:
        for arm, role in receivers(case):
            calls.append(call(f"h7-{case}-{arm}-{role}", first.messages(READ[role], packet(arm, spec, state))))
    return {"case": case, "calls": calls}


def replay(rows, spec):
    if [r["case"] for r in rows] != [c for c, _ in schedule()]:
        raise ValueError("Incomplete or reordered H7 grid")
    scores = {}
    for row in rows:
        case = row["case"]
        caps = iter(row["calls"])
        sent = next(caps)
        handoff.verify_call(sent, f"h7-{case}-source", first.messages(SENDER, HISTORIES[case]))
        state = state_from(sent, spec)
        key = KEYS[case]
        out = {"source": state == key}
        for arm, role in receivers(case):
            ok = False
            if state is not None:
                cap = next(caps)
                handoff.verify_call(cap, f"h7-{case}-{arm}-{role}", first.messages(READ[role], packet(arm, spec, state)))
                obj = {"time": key[0], "open": key[2]} if role == "dispatch" else {"proposed": key[1]}
                ok = not cap["error"] and two.parsed(cap["answer"]) == obj
            out[arm + "/" + role] = ok
        if next(caps, None) is not None:
            raise ValueError("Unexpected additional H7 attempt")
        scores[case] = out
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
        raise SystemExit("No selected dialect")
    spec = choice["spec"]
    if args.command == "collect":
        handoff.collect(args.archive, schedule(), lambda case, unused, call: run_case(case, unused, call, spec), "mcl-h7")
    else:
        print(json.dumps(replay(handoff.read(args.archive), spec), indent=2))
