import unittest

import handoff
import handoff_followup as h2
from test_handoff import fixture


class FollowupTests(unittest.TestCase):
    def test_closed_h1_gate(self):
        def wrong(ident, messages):
            result = fixture(ident, messages)
            if ident == "h1-base-json-receive":
                result["answer"] = '{"time":"10:00","open":["carrier booking"]}'
            return result
        rows = [handoff.run_cell(*cell, wrong) for cell in h2.h1.schedule()]
        with self.assertRaisesRegex(ValueError, "gate closed"):
            h2.base_senders(rows, "h2")

    def test_identical_packet_and_abstention_are_distinct_from_recovery(self):
        def call(ident, messages):
            cap = fixture(ident.replace("later", "base"), messages)
            cap.update(id=ident, answer="13:20|carrier" if ident.endswith("send") else '{"proposed":"UNKNOWN"}')
            return cap
        saved = {}
        for arm in ("summary", "json", "mcl"):
            saved[arm] = {"id": f"h1b-base-{arm}-send", "answer": "13:20|carrier", "error": None}
        rows = [h2.run_cell(*cell, call, saved, "h2b", h2.H1B_TWIN) for cell in h2.schedule()]
        report = h2.replay(rows, saved, "h2b", h2.H1B_TWIN, h2.H1B_KEYS)
        self.assertEqual(sum(len(r["calls"]) for r in rows), 11)
        self.assertTrue(report["byte_identical_user_packets"]["mcl"])
        self.assertFalse(report["byte_identical_user_packets"]["history"])
        self.assertEqual(set(report["outcomes"].values()), {"abstained"})
        base = next(r for r in rows if r["case"] == "base" and r["arm"] == "mcl")
        base["reused"] = "wrong"
        with self.assertRaisesRegex(ValueError, "sender reference"):
            h2.replay(rows, saved, "h2b", h2.H1B_TWIN, h2.H1B_KEYS)
