import copy
import json
import sys
import unittest

from known_answer import ROOT

sys.path.insert(0, str(ROOT / "codec"))
from rowref import Table  # noqa: E402
from rowref_general_trial import CASES, scenario, schedule, score  # noqa: E402


class GeneralRowReference(unittest.TestCase):
    def test_fixed_keys_and_unique_record_ids(self):
        self.assertEqual(len(CASES), 5)
        self.assertEqual(len(schedule()), 80)
        for case in CASES:
            for query in case["queries"]:
                expected = query["expected"]
                if expected is not None:
                    self.assertIn(expected, [[row[field] for field in case["fields"]]
                                             for row in query["rows"]])
                ids = [row["id"] for row in query["rows"]]
                self.assertEqual(len(set(ids)), len(ids))

    def test_all_oracles_and_row_order_transfers(self):
        for job in schedule():
            system, data, table, expected, rows = scenario(job)
            self.assertTrue(system)
            self.assertEqual(json.loads(data)["records"], rows)
            self.assertEqual(score("full", json.dumps(expected), table, expected), "exact")
            model_choice = "null" if expected is None else expected[0]
            self.assertEqual(score("id", model_choice, table, expected), "exact")
            self.assertEqual(score("id", "NOT-A-RECORD", table, expected), "format")
            rotated = copy.deepcopy(rows)
            rotated.reverse()
            other = Table({"rows": rotated, "return": CASES[job[0]]["fields"]})
            self.assertEqual(other.decode(other.encode(model_choice, key="id")), expected)

    def test_scores_separate_wrong_from_malformed(self):
        job = (0, 0, 0, "full")
        _, _, table, expected, _ = scenario(job)
        self.assertEqual(score("full", '["wrong",0,"North"]', table, expected), "wrong")
        self.assertEqual(score("full", '["wrong"]', table, expected), "format")
        self.assertEqual(score("full", "null", table, expected), "wrong")
        no_match = scenario((0, 3, 0, "full"))[3]
        self.assertIsNone(no_match)


if __name__ == "__main__":
    unittest.main()
