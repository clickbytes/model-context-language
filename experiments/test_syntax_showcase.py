import unittest

from syntax_showcase import ARMS, RULES, fixture, grade, instruction, oracle, schedule


class SyntaxShowcase(unittest.TestCase):
    def test_independent_handwritten_keys(self):
        keys = {
            "development": {
                "verify": [False, True], "history": [0, 20], "select": ["B", "A"],
                "optimize": [["A"], ["B"]], "reconcile": [5, -4],
                "traverse": [0, "cycle"], "topics": [[["A", "B"], ["C"]], [["A"], ["B", "C"]]],
                "handoff": ["10:00", "11:00"]},
            "transfer": {
                "verify": [False, True], "history": [7, 27], "select": ["M4", "R9"],
                "optimize": [["R9"], ["M4"]], "reconcile": [12, 3],
                "traverse": [7, "cycle"],
                "topics": [[["M4", "R9"], ["V2"]], [["M4", "V2"], ["R9"]]],
                "handoff": ["10:00", "11:30"]},
        }
        for split, tasks in keys.items():
            self.assertEqual(len(schedule(split)), 64)
            self.assertEqual(len(set(schedule(split))), 64)
            for task, expected in tasks.items():
                for side in (0, 1):
                    self.assertEqual(oracle(task, fixture(task, side, split)), expected[side])
                self.assertNotEqual(expected[0], expected[1])

    def test_type_sensitive_scoring_and_rules_shared(self):
        self.assertEqual(grade("0", False), "wrong")
        self.assertEqual(grade("false", False), "exact")
        self.assertEqual(grade('```json\nfalse\n```', False), "format")
        for task, rule in RULES.items():
            for arm in ARMS:
                self.assertIn(rule, instruction(task, arm))

    def test_boundary_keys(self):
        self.assertIsNone(oracle("history", {"rows": []}))
        self.assertIsNone(oracle("select", {"offers": []}))
        self.assertEqual(oracle("optimize", {"offers": [], "budget": 0}), [])
        self.assertEqual(oracle("traverse", {
            "root": "a", "max_visits": 0, "nodes": {"a": {"value": 0}}}), "limit")
        self.assertEqual(oracle("topics", {"messages": []}), [])
        self.assertIsNone(oracle("handoff", {"selected": "a", "events": [
            {"target": "a", "kind": "PROPOSED", "value": "11:00"}]}))


if __name__ == "__main__":
    unittest.main()
