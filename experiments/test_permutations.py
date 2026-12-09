import unittest
import permutation_trial as s3
import positional_trial as s4


class PermutationTests(unittest.TestCase):
    def test_six_orders_and_crossed_arms(self):
        for panel, count in zip("abc", (144, 36, 24), strict=True):
            rows = s3.schedule(panel)
            self.assertEqual(len(rows), count)
            for case in {r["case"] for r in rows}:
                group = [r for r in rows if r["case"] == case]
                self.assertEqual(len({r["messages"][1]["content"] for r in group}), 1)
                self.assertEqual(len({r["key"] for r in group}), 1)
        changed = 0
        for task in s3.design.TASKS:
            for order in range(6):
                group = [
                    r
                    for r in s3.schedule("a")
                    if r["arm"] == "english" and r["task"] == task and r["order"] == order
                ]
                self.assertEqual(len(group), 2)
                changed += group[0]["key"] != group[1]["key"]
        self.assertEqual(changed, 12)

    def test_abstention_requires_json_and_is_conditional_on_evidence(self):
        self.assertEqual(s3.grade({"error": None, "answer": "null"}, None), "correct")
        self.assertEqual(s3.grade({"error": None, "answer": '"null"'}, None), "wrong")
        self.assertEqual(s3.grade({"error": None, "answer": "I cannot tell"}, None), "malformed")
        self.assertEqual(s3.grade({"error": "timeout", "answer": None}, None), "transport")
        for r in s3.schedule("c"):
            self.assertEqual(r["key"] is None, r["mode"] == "anchors_status")

    def test_heldout_factorial_reuses_inputs_across_wordings(self):
        rows = s4.schedule()
        self.assertEqual(len({r["id"] for r in rows}), 64)
        for case in s4.KEYS:
            for field in s4.SCHEMAS:
                for layout in ("full", "projected"):
                    group = [
                        r
                        for r in rows
                        if r["case"] == case and r["field"] == field and r["arm"].startswith(layout)
                    ]
                    self.assertEqual(len(group), 2)
                    self.assertEqual(group[0]["messages"][1], group[1]["messages"][1])
                    self.assertNotEqual(group[0]["messages"][0], group[1]["messages"][0])
