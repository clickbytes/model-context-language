"""Offline tokenizer sensitivity on unchanged H3, H4 and H7 messages and outcomes."""
import json

import handoff
from replay_handoffs import report


def compare():
    import tiktoken
    observations = {}
    result = report(handoff.ROOT / "results", tiktoken.get_encoding("o200k_base"))
    for encoding in ("o200k_base", "cl100k_base"):
        # Design selection remains frozen under its registered tokenizer. Recount identical actual requests.
        tokenizer = tiktoken.get_encoding(encoding)
        rows = {}
        for study, series in (("H3", "h3"), ("H4", "h4-live"), ("H7", "h7")):
            totals = {}
            archive = handoff.read(handoff.ROOT / "results" / (series + "-first-attempts.jsonl"))
            for r in archive:
                for c in r["calls"]:
                    if not c["id"].endswith(("-dispatch", "-proposal")):
                        continue
                    arm = c["id"].rsplit("-", 2)[1]
                    totals[arm] = totals.get(arm, 0) + sum(len(tokenizer.encode(m["content"])) for m in c["messages"])
            rows[study] = totals
        rows["frozen_designer"] = result["H4_design"]["smallest"]
        observations[encoding] = rows
    return observations


if __name__ == "__main__":
    print(json.dumps(compare(), indent=2))
