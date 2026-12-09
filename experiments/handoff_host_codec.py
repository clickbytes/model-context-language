"""H6 retrospective: render actual H4 JSON states and verify exact receiver reuse."""
import json
import re

import handoff
import handoff_cost as costs
import handoff_dialect as dialect
import handoff_dialect_live as live
import handoff_two_queries as two


def unique_object(pairs):
    result = {}
    for key, value in pairs:
        if key in result:
            raise ValueError(f"Duplicate field: {key}")
        result[key] = value
    return result


def decode_state(text):
    obj = json.loads(text, object_pairs_hook=unique_object)
    if not isinstance(obj, dict) or set(obj) != {"confirmed", "proposed", "open"}:
        raise ValueError("Missing or unexpected state fields")
    for value in (obj["confirmed"], obj["proposed"]):
        if value is not None and (not isinstance(value, str) or not re.fullmatch(r"(?:[01][0-9]|2[0-3]):[0-5][0-9]", value)):
            raise ValueError("Invalid clock time")
    deps = obj["open"]
    if not isinstance(deps, list) or deps not in ([], ["carrier"], ["dock"], ["carrier", "dock"]):
        raise ValueError("Expected sorted canonical dependency IDs")
    return obj["confirmed"], obj["proposed"], deps


def replay(rows, spec, tokenizer):
    live.replay(rows, spec)
    index = {(r["case"], r["arm"]): r for r in rows}
    jobs = {}
    costs_by_arm = {}
    for arm in ("json", "english", "dialect"):
        path = []
        usable = 0
        unmatched = 0
        for case in live.STATES:
            sender = index[case, "json"]["calls"][0]
            direct = index[case, arm]
            path.append(sender)
            try:
                if sender["error"]:
                    raise ValueError("Failed source extraction")
                state = decode_state(sender["answer"])
            except (TypeError, ValueError):
                jobs[case + "/" + arm] = {"status": "invalid source state"}
                continue
            rendered = dialect.render(spec, state) if arm == "dialect" else dialect.control(arm, state)
            # Check both complete requests. If either differs, the archive cannot tell us its outcome.
            actual = {c["id"].rsplit("-", 1)[1]: c for c in direct["calls"][1:]}
            if any(role not in actual or actual[role]["messages"] != live.receiver(arm, role, rendered, spec)
                   for role in two.READ):
                jobs[case + "/" + arm] = {"status": "unmeasured rendered request"}
                unmatched += 1
                continue
            path.extend(actual.values())
            confirmed, proposed, deps = live.STATES[case]
            ok = (all(not c["error"] for c in actual.values())
                  and two.parsed(actual["dispatch"]["answer"]) == {"time": confirmed, "open": deps}
                  and two.parsed(actual["proposal"]["answer"]) == {"proposed": proposed})
            usable += ok
            jobs[case + "/" + arm] = {"status": "matched", "both": ok, "sender": sender["id"],
                                      "receivers": [actual[r]["id"] for r in two.READ]}
        costs_by_arm[arm] = {"usable": usable, "unmeasured": unmatched,
                             "application_input": sum(costs.text_size(tokenizer, c) for c in path),
                             "logical": costs.usage(path)}
    return {"jobs": jobs, "costs": costs_by_arm, "new_calls": 0}


if __name__ == "__main__":
    import tiktoken
    tokenizer = tiktoken.get_encoding("o200k_base")
    root = handoff.ROOT / "results"
    choice = dialect.select(handoff.read(root / "h4-design-first-attempts.jsonl"), tokenizer)
    result = replay(handoff.read(root / "h4-live-first-attempts.jsonl"), choice["spec"], tokenizer)
    print(json.dumps(result, indent=2))
