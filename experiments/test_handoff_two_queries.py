import json
import re
import unittest

import handoff_two_queries as h3
from test_handoff import fixture


class TwoReaderTests(unittest.TestCase):
    def test_histories_independently_imply_registered_time_pairs(self):
        for case, history in h3.HISTORIES.items():
            confirmed = re.search(r"R24 planner recorded a confirmed dispatch of (\d\d:\d\d)", history)
            proposed = re.search(r"proposal to dispatch R24 at (\d\d:\d\d)", history)
            self.assertEqual((confirmed[1] if confirmed else None, proposed[1] if proposed else None), h3.KEYS[case])
            self.assertIn("Carrier booking remains open", history)
            self.assertIn("dock reservation was completed", history)

    def test_no_reader_can_borrow_another_readers_answer(self):
        def call(ident, messages):
            result = fixture("h1-base-summary-send", messages)
            _, case, arm, kind = ident.split("-")
            c, p = h3.KEYS[case]
            outputs = {"send": (f"{c or '-'}|{p or '-'}|carrier" if arm == "mcl" else
                                json.dumps({"confirmed": c, "proposed": p, "open": ["carrier"]})),
                       "dispatch": json.dumps({"time": c, "open": ["carrier"]}),
                       "proposal": json.dumps({"proposed": p})}
            result.update(id=ident, answer=outputs[kind])
            return result
        rows = [h3.run_cell(*cell, call) for cell in h3.schedule()]
        scores = h3.replay(rows)
        self.assertEqual(sum(r["both"] for r in scores.values()), 16)
        self.assertEqual(sum(len(r["calls"]) for r in rows), 44)
        row = next(r for r in rows if r["arm"] == "mcl")
        row["calls"][-1]["messages"][1]["content"] = row["calls"][-2]["answer"]
        with self.assertRaisesRegex(ValueError, "message chain"):
            h3.replay(rows)

    def test_two_missing_field_positions_are_not_interchangeable(self):
        self.assertTrue(h3.state_ok("no_confirmation", "mcl", "-|16:50|carrier"))
        self.assertFalse(h3.state_ok("no_proposal", "mcl", "-|16:50|carrier"))
