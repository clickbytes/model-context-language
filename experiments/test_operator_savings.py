import json
import unittest

import operator_savings as savings


class OperatorSavingsTests(unittest.TestCase):
    def test_grouping_preserves_each_case_binding(self):
        for workload in savings.WORKLOADS:
            for n in savings.SIZES:
                expected = {
                    ident: {
                        savings.Annotation(name, savings.RULES[name].level, val)
                        for name, val in rules
                    }
                    for ident, rules in savings.assignments(workload, n)
                }
                for style in ("named", "ascii"):
                    msgs, base = savings.prompt(workload, n, style, "grouped")
                    self.assertEqual(
                        msgs[1], {"role": "user", "content": savings.packet(n)}
                    )
                    restored = {}
                    for line in base.splitlines()[1:]:
                        parsed = savings.parse_line(line)
                        target = parsed.body.removeprefix("Review ").removesuffix(".")
                        ids = (
                            savings.identifiers(n)
                            if target == "every case"
                            else target.split(", ")
                        )
                        for ident in ids:
                            self.assertNotIn(ident, restored)
                            restored[ident] = parsed.annotations
                    self.assertEqual(restored, expected)

    def test_used_only_legend_charged_once_for_either_spelling(self):
        for style in ("named", "ascii"):
            msgs, base = savings.prompt("individual-caps", 16, style, "per_case")
            legend = msgs[0]["content"].removeprefix(base + "\n\n")
            self.assertEqual(
                legend.splitlines(),
                [
                    savings.RULES[family].legend()
                    for family in ("verify", "evidence", "brief")
                ],
            )
        english, base = savings.prompt("individual-caps", 16, "english", "per_case")
        self.assertEqual(english[0]["content"], base)

    def test_crossing_is_strict_and_sustained(self):
        baseline = [10] * 16
        self.assertEqual(
            savings.strict_crossing(baseline, baseline),
            {"first": None, "sustained_through_16_from": None},
        )
        candidate = [10, 9, 10] + [9] * 13
        self.assertEqual(
            savings.strict_crossing(baseline, candidate),
            {"first": 2, "sustained_through_16_from": 4},
        )

    def test_archive_has_all_three_spellings_and_reproducible_thresholds(self):
        archive = json.loads(
            (savings.ROOT / "results/operator-savings.json").read_bytes()
        )
        self.assertEqual(list(savings.SIZES), archive["sizes"])
        self.assertEqual(set(savings.WORKLOADS), set(archive["workloads"]))
        for data in archive["workloads"].values():
            layouts = data["layouts"]
            best = {}
            for style in savings.SPELLINGS:
                vectors = [
                    layouts[k]["full_input_tokens"][style] for k in savings.LAYOUTS
                ]
                self.assertTrue(all(len(v) == len(savings.SIZES) for v in vectors))
                best[style] = [min(v) for v in zip(*vectors, strict=True)]
            for style in ("named", "ascii"):
                self.assertEqual(
                    data["best_layout_versus_best_english"][style],
                    savings.strict_crossing(best["english"], best[style]),
                )
