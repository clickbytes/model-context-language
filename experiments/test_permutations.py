import json
import unittest
import deferred_permutations as s5
import index_permutations as s7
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
        self.assertEqual(s3.grade({"error": None, "answer": "false"}, 0), "wrong")
        self.assertEqual(s3.grade({"error": None, "answer": "0"}, 0), "correct")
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

    def test_s5_handwritten_keys_follow_target_row_order(self):
        for case, source in s5.sources().items():
            target = [r for r in source if r["job"] == "P17"]
            approved = [r for r in target if r["status"] == "APPROVED"]
            current = approved[-1] if approved else {}
            self.assertEqual((current.get("copies"), current.get("id"), target[-1]["id"]), s5.KEYS[case])
        failed = [{"id": r["id"], "messages": r["messages"], "error": "timeout"} for r in s5.sender_grid()]
        readers = s5.reader_grid(failed)
        self.assertEqual(len(readers), 60)
        self.assertTrue(all(r["mode"] != "model" for r in readers))

    def test_s7_index_targets_id_after_each_permutation(self):
        grid = s7.schedule()
        self.assertEqual(len({r["id"] for r in grid}), 90)
        for idx, layout in enumerate(s5.LAYOUTS):
            for case, key in s7.KEYS.items():
                cells = [r for r in grid if r["layout"] == idx and r["case"] == case]
                self.assertEqual(len(cells), 3 if case == "empty" else 6)
                self.assertEqual(len({r["messages"][1]["content"] for r in cells}), 1)
                payload = json.loads(cells[0]["messages"][1]["content"])
                self.assertEqual(payload[-1][layout.index("id")] if payload else None, key)
