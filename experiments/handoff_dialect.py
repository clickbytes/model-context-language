"""H4: ask model designers for data-only handoff dialects and measure them."""
import argparse
import itertools
import json
from pathlib import Path

import handoff
import handoff_design as first
import handoff_two_queries as two

TRAIN = [("08:10", "09:20", ["carrier"]), ("12:30", None, ["dock"]),
         (None, "18:00", ["carrier", "dock"]), ("10:05", "10:05", [])]
DESIGNERS = ("a", "b", "c")
FIELDS = ("pattern", "null", "empty", "carrier", "dock", "join", "legend")
SYSTEM = ("Design one compact text encoding of dispatch state for two fresh language model readers. "
          "The dispatch reader needs confirmed time and open dependencies; the other needs proposed time. "
          "Minimize the token count of each complete packet plus the decoder legend, which is repeated "
          "for EVERY reader. Short ordinary words are allowed. Provide only a JSON object with seven "
          "string fields: pattern containing {C}, {P}, {D} once each, null (absent time), empty "
          "(no dependencies), carrier and dock (spellings of the corresponding IDs), join (delimiter "
          "for multiple IDs) and legend (exact short receiver instructions; may be empty if clear). "
          "Times must remain literal HH:MM; lists are sorted by canonical ID. Distinct states must encode "
          "differently. Keep labels meaningful for fresh readers and preserve both null positions.")
USER = json.dumps([{"confirmed": c, "proposed": p, "open": d} for c, p, d in TRAIN],
                  separators=(",", ":"))


def designer_messages():
    return first.messages(SYSTEM, USER)


def design_call(ident, arm, call):
    return {"designer": ident, "calls": [call("h4-design-" + ident, designer_messages())]}


def render(spec, state):
    c, p, deps = state
    dep = spec["join"].join(spec[name] for name in deps) if deps else spec["empty"]
    return spec["pattern"].replace("{C}", c or spec["null"]).replace("{P}", p or spec["null"]).replace("{D}", dep)


def validate(spec):
    if not isinstance(spec, dict) or set(spec) != set(FIELDS) or not all(isinstance(s, str) for s in spec.values()):
        raise ValueError("Invalid seven-string dialect object")
    if len(spec["pattern"]) > 160 or len(spec["legend"]) > 240:
        raise ValueError("Overlength pattern or legend")
    if any(len(spec[k]) > 24 for k in ("null", "empty", "carrier", "dock", "join")):
        raise ValueError("Overlength literal")
    literal = spec["pattern"]
    for token in ("{C}", "{P}", "{D}"):
        if literal.count(token) != 1:
            raise ValueError("Each placeholder must occur once")
        literal = literal.replace(token, "")
    if any(ch in (literal + "".join(spec[k] for k in FIELDS if k not in ("pattern", "legend"))) for ch in "{}"):
        raise ValueError("Unbound brace in a literal")
    times = (None, "00:00", "12:30", "23:59")
    states = itertools.product(times, times, ([], ["carrier"], ["dock"], ["carrier", "dock"]))
    if len({render(spec, state) for state in states}) != 64:
        raise ValueError("Collision in the registered 64-state grid")


def control(arm, s):
    c, p, deps = s
    if arm == "json":
        return json.dumps({"confirmed": c, "proposed": p, "open": deps}, separators=(",", ":"))
    return f"confirmed {c or 'none'}; proposed {p or 'none'}; open {','.join(deps) or 'none'}"


def train_score(packets, legend, encoder):
    return sum(len(encoder.encode(two.READ[role] + (" " + legend if legend else ""))) + len(encoder.encode(packet))
               for role in two.READ for packet in packets)


def select(rows, encoder):
    if [r["designer"] for r in rows] != list(DESIGNERS):
        raise ValueError("Incomplete designer grid")
    controls = {arm: train_score([control(arm, s) for s in TRAIN], "", encoder) for arm in ("json", "english")}
    results = {}
    valid = {}
    for row in rows:
        ident = row["designer"]
        if len(row["calls"]) != 1:
            raise ValueError("Unexpected designer retries")
        cap = row["calls"][0]
        handoff.verify_call(cap, "h4-design-" + ident, designer_messages())
        try:
            if cap["error"]:
                raise ValueError("designer transport failure")
            spec = json.loads(cap["answer"])
            validate(spec)
        except (ValueError, TypeError) as exc:
            results[ident] = {"rejected": str(exc)}
            continue
        score = train_score([render(spec, s) for s in TRAIN], spec["legend"], encoder)
        results[ident] = {"complete_receiver_tokens": score}
        valid[ident] = (score, spec)
    winner = min(valid, key=lambda k: (valid[k][0], k)) if valid else None
    passed = winner is not None and valid[winner][0] < controls["json"]
    return {"controls": controls, "designers": results, "smallest": winner,
            "eligible_for_live": passed, "spec": valid[winner][1] if winner else None}


if __name__ == "__main__":
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("command", choices=["collect", "select"])
    cli.add_argument("archive", type=Path)
    args = cli.parse_args()
    if args.command == "collect":
        handoff.collect(args.archive, [(d, "design") for d in DESIGNERS], design_call, "mcl-h4-design")
    else:
        import tiktoken
        print(json.dumps(select(handoff.read(args.archive), tiktoken.get_encoding("o200k_base")), indent=2))
