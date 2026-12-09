import json
import unittest

import m0


class PilotTests(unittest.TestCase):
    def test_paired_grid_and_controlled_changes(self):
        rows = list(m0.requests())
        self.assertEqual(len(set(r["id"] for r in rows)), 12)
        for case in m0.KEY:
            group = [r["messages"] for r in rows if r["id"].startswith(case + "/")]
            self.assertEqual(len({m[1]["content"] for m in group}), 1)
            self.assertEqual(len({m[0]["content"] for m in group}), 3)
            packet = json.loads(group[0][1]["content"])
            left, right = [next(x for x in packet[s]["rows"] if x["lot"] == packet["lot"])
                           for s in ("harbor", "quay")]
            delta = left["units"] - right["units"]
            wanted = ("READY" if delta >= 0 else "SHORT", delta)
            if left["revision"] != right["revision"]:
                wanted = ("AUDIT", None)
            self.assertEqual(wanted, m0.KEY[case])

    def test_answers_and_first_attempt_denominator(self):
        ok = {"id": "only_a/mcl", "answer": '{"delta":-3, "decision":"SHORT"}'}
        result = m0.score([ok])
        self.assertEqual(result["arms"]["mcl"], {"scheduled": 4, "recorded": 1, "usable": 1})
        self.assertEqual(len(result["missing"]), 11)
        with self.assertRaises(ValueError):
            m0.score([ok, ok])
        wrong = ['{"decision":"READY","delta":5}', '{"decision":"AUDIT","delta":false}',
                 'Audit requested', '{"decision":"AUDIT","delta":null,"receipt":"invented"}']
        for answer in wrong:
            self.assertFalse(m0.correct(answer, m0.KEY["discrepancy"]))
        self.assertTrue(m0.correct('{"delta":null,"decision":"AUDIT"}', m0.KEY["discrepancy"]))
