import json
import unittest

import dual_reads as run
import dual_permutations as dual
import guarded_last
import note_permutations


class DualReadTests(unittest.TestCase):
    def test_exact_contract_intervention(self):
        seen = {}
        for r in run.contract_grid():
            seen[r["case"], r["field"], r["rep"], r["arm"]] = r["messages"]
        self.assertEqual(len(seen), 60)
        for (case, field, rep, arm), messages in seen.items():
            if arm != "plain":
                continue
            other = seen[case, field, rep, "scalar"]
            self.assertEqual(other[1], messages[1])
            self.assertEqual(
                other[0]["content"], messages[0]["content"].replace("as JSON.", "as a JSON scalar.")
            )

    def test_permutation_keys_and_condition_switch(self):
        cells = dual.screen()
        self.assertEqual(len({r["id"] for r in cells}), 216)
        for r in cells:
            packet = json.loads(r["messages"][1]["content"])
            rows = [dict(zip(r["layout"], row, strict=True)) for row in packet]
            accepted = [row for row in rows if row["status"] == "CONFIRMED"]
            expected = (rows if r["mode"] == "last" else accepted)[-1]["value"]
            self.assertEqual(expected, r["key"])
        cases = {r["case"] for r in cells if r["divergent"]}
        self.assertEqual(len(cases), 12)
        for case in {r["case"] for r in cells}:
            self.assertEqual(len({r["messages"][1]["content"] for r in cells if r["case"] == case}), 1)

    def test_reserved_types_deduplication_and_invalid_modes(self):
        named = {mode: {"arm": "named"} for mode in dual.MODES}
        self.assertEqual(len(dual.validation(named)), 24)
        rows = dual.validation({mode: {"arm": "ordinal"} for mode in dual.MODES})
        self.assertEqual(len(rows), 48)
        typed = next(r for r in rows if r["case"] == "typed-zero" and r["mode"] == "qualified")
        self.assertIs(type(typed["key"]), int)
        self.assertTrue(typed["divergent"])
        with self.assertRaises(ValueError):
            dual.instruction("ordinal", "typo", dual.FIELDS, "value", "CONFIRMED")
        with self.assertRaises(ValueError):
            dual.instruction("ordinal", "qualified", ("ref", "value", "value"), "value", "CONFIRMED")

    def test_raw_notes_do_not_expose_keys(self):
        rows = note_permutations.schedule()
        self.assertEqual(len(rows), 72)
        for r in rows:
            self.assertTrue(all(len(item) == 3 for item in json.loads(r["messages"][1]["content"])))
        self.assertTrue(any(r["key"] != r["semantic_key"] for r in rows if r["arm"] == "literal"))

    def test_guarantee_and_negative_control(self):
        proof = guarded_last.theorem()
        self.assertEqual(
            (
                proof["worlds"],
                proof["unconditional_on_raw_mismatches"],
                proof["unconditional_after_stable_filter_mismatches"],
            ),
            (443, 221, 0),
        )
        cells = guarded_last.schedule()
        self.assertEqual(len(cells), 48)
        for r in cells:
            if r["visibility"] == "prefiltered" or r["mode"] == "qualified":
                self.assertEqual(r["key"], r["semantic_key"])
