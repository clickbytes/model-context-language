from collections import Counter
from copy import deepcopy
from itertools import permutations
import unittest

import design_findings as design
import gate_transfer
import operator_permutations as op


class DesignGuideTests(unittest.TestCase):
    def test_contract_cross_changes_only_one_field(self):
        baseline = {(r["case"], r["arm"]): r for r in gate_transfer.grid(None)}
        rows = op.stop_codes()
        self.assertEqual(len({r["id"] for r in rows}), 24)
        self.assertEqual(sum(r["archived_s27_arm"] is not None for r in rows), 12)
        for r in rows:
            old = baseline[r["case"], r["wording"]]
            self.assertEqual(old["key"], r["key"])
            self.assertEqual(old["messages"][1], r["messages"][1])
            before, after = old["messages"][0]["content"], r["messages"][0]["content"]
            self.assertEqual(
                before.replace(op.ENUM, op.FREE), after.replace(op.ENUM, op.FREE)
            )
            self.assertEqual(before == after, r["archived_s27_arm"] is not None)
            self.assertIn(op.ENUM if r["contract"] == "enum" else op.FREE, after)

    def test_cluster_order_and_source_switch(self):
        rows = op.clusters()
        self.assertEqual(
            Counter(r["style"] for r in rows), dict(english=2, named=12, ascii=12)
        )
        self.assertEqual({r["messages"][1]["content"] for r in rows}, {op.PACKET})
        for source, verdict in (("Table A", "contradicted"), ("Table B", "supported")):
            each = [r for r in rows if r["key"]["source"] == source]
            self.assertTrue(all(r["key"]["verdict"] == verdict for r in each))
            for style in ("ascii", "named"):
                arms = [r for r in each if r["style"] == style]
                self.assertEqual(
                    {r["order"] for r in arms}, set(permutations(range(3)))
                )
                self.assertTrue(
                    all(r["messages"][0]["content"].endswith(op.LEGEND) for r in arms)
                )

    def test_decision_reacts_to_cost_accuracy_and_profile_disagreement(self):
        baseline = design.Arm(4, 6, 100)

        def result(a, b):
            return design.decision([(baseline, a), (baseline, b)])

        cheaper = design.Arm(4, 6, 75)
        worse = design.Arm(3, 6, 75)
        self.assertIn("lower-cost", result(cheaper, cheaper))
        self.assertIn("revise", result(worse, worse))
        self.assertIn("another matched", result(cheaper, worse))
        self.assertIn("same measured", result(baseline, baseline))
        self.assertIn("variant forward", result(design.Arm(5, 6, 100), baseline))
        with self.assertRaises(ValueError):
            result(cheaper, design.Arm(4, 7, 75))

    def test_incomplete_gate_data_cannot_promote_a_variant(self):
        _, _, gates = design.reports()
        partial = deepcopy(gates)
        cases = partial["profiles"]["luna56"]["s27"]["compact"]["cases"]
        next(c for c in cases if c["case"] != "diamond")["state"] = "transport"
        with self.assertRaisesRegex(ValueError, "Incomplete S27"):
            design.gate_comparisons(partial)

    def test_readme_update_preserves_authored_text(self):
        original = "before\n" + design.BEGIN + "\nold\n" + design.END + "\nafter\n"
        output = design.readme_text(original, "new")
        self.assertEqual(output, original.replace("\nold\n", "\n\nnew\n\n"))
        self.assertEqual(output, design.readme_text(output, "new"))
        with self.assertRaises(ValueError):
            design.readme_text(output + design.END, "new")
