import json
import unittest

import handoff
import handoff_design as design


def fixture(ident, messages):
    case = ident.split("-")[1]
    answer = json.dumps(dict(zip(("time", "open"), design.KEY[case])))
    return dict(id=ident, messages=messages, answer=answer, usage={"input_tokens": 1},
                model="gpt-6-luna", effort="xhigh", error=None, exit_code=0, item_types=["agent_message"],
                wrapper="Answer the user directly in English. Use no tools. Return only your answer to the task.\n\n"
                        + messages[0]["content"])


class HandoffTests(unittest.TestCase):
    def test_exact_grid_and_verbatim_handoff(self):
        rows = [handoff.run_cell(*cell, fixture) for cell in design.schedule()]
        self.assertEqual(sum(len(r["calls"]) for r in rows), 28)
        self.assertEqual(sum(handoff.replay(rows).values()), 16)
        row = next(r for r in rows if r["arm"] == "summary")
        row["calls"][1]["messages"][1]["content"] += " correction"
        with self.assertRaisesRegex(ValueError, "message chain"):
            handoff.replay(rows)

    def test_sender_failure_stops_receiver(self):
        def fail(ident, messages):
            result = fixture(ident, messages)
            if ident == "h1-base-mcl-send":
                result.update(error="TimeoutExpired", answer=None, usage=None)
            return result
        rows = [handoff.run_cell(*cell, fail) for cell in design.schedule()]
        self.assertEqual(sum(len(r["calls"]) for r in rows), 27)
        self.assertFalse(handoff.replay(rows)["base/mcl"])

    def test_proposal_and_completion_are_distinct(self):
        self.assertFalse(handoff.valid_answer('{"time":"11:00","open":["carrier"]}', design.KEY["base"]))
        self.assertFalse(handoff.valid_answer('{"time":"10:00","open":["carrier"]}', design.KEY["closed"]))
        self.assertFalse(handoff.valid_answer('{"time":"10:00","open":[]}', design.KEY["no_time"]))
