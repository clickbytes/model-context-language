import json
import unittest
from itertools import product

import dual_packet_frontier as packets
import paired_read_programs as study
import selector_clause_order as clauses
import witness_transfer


class PairedReadTests(unittest.TestCase):
    def test_witness_transfer_uses_same_l0_and_retains_independent_keys(self):
        grids = witness_transfer.schedule()
        self.assertEqual(len({r["id"] for r in grids}), 32)
        for i, (name, label, _, fields, key) in enumerate(witness_transfer.CASES):
            layout = study.LAYOUTS[i % 6]
            for style in study.STYLES:
                full, projected = [r for r in grids if (r["case"], r["style"]) == (name, style)]
                self.assertEqual(full["messages"][0], projected["messages"][0])
                for assignment in (full, projected):
                    rows = json.loads(assignment["messages"][1]["content"])
                    selected = [r for r in rows if r[layout.index("status")] == label]
                    expected = [rows[-1][layout.index(fields[0])] if rows else None,
                                selected[-1][layout.index(fields[1])] if selected else None]
                    self.assertTrue(study.same(expected, key))
                self.assertLessEqual(len(json.loads(projected["messages"][1]["content"])), 2)

    def test_selected_source_rows_preserve_both_answers_even_after_deduplication(self):
        for n in range(6):
            for history in product(packets.EVENTS, repeat=n):
                projected = packets.packets(history)
                kept = projected["witness_rows"]
                self.assertLessEqual(len(kept), 2)
                observed = [
                    kept[-1][1] if kept else None,
                    next((v for s, v in reversed(kept) if s == "OK"), None),
                ]
                self.assertEqual(observed, projected["materialized_answers"])
        first = (("WAIT", "B"),)
        second = (("OK", "A"), ("WAIT", "B"))
        self.assertEqual(
            packets.packets(first)["suffix_1"], packets.packets(second)["suffix_1"]
        )
        self.assertNotEqual(
            packets.packets(first)["witness_rows"],
            packets.packets(second)["witness_rows"],
        )

    def test_cells_share_identical_inputs_and_queries_switch_order(self):
        grid = study.screen()
        self.assertEqual(len({r["id"] for r in grid}), 240)
        grouped = {}
        for r in grid:
            grouped.setdefault((r["case"], r["layout_idx"], r["style"]), {})[
                r["package"]
            ] = r
        self.assertEqual(len(grouped), 60)
        for cells in grouped.values():
            self.assertEqual(
                len({r["messages"][1]["content"] for r in cells.values()}), 1
            )
            self.assertTrue(
                study.same(
                    cells["last_first"]["key"],
                    [cells["last"]["key"], cells["qualified"]["key"]],
                )
            )
            self.assertTrue(
                study.same(
                    cells["qualified_first"]["key"],
                    list(reversed(cells["last_first"]["key"])),
                )
            )
        self.assertFalse(study.same([False, 0], [0, False]))
        self.assertFalse(study.same(["007", None], [7, None]))

    def test_reserved_selects_different_columns(self):
        grid = study.verification("words", "qualified_first")
        self.assertEqual(len(grid), 36)
        for fixture in study.RESERVED:
            case, _, _, fields, pair = fixture
            batch = next(
                r
                for r in grid
                if r["case"] == case and r["package"] == "qualified_first"
            )
            self.assertTrue(study.same(batch["key"], list(reversed(pair))))
        self.assertTrue(
            any(fixture[3][0] != fixture[3][1] for fixture in study.RESERVED)
        )

    def test_clause_permutation_changes_only_order(self):
        lex = (1, 2, 1)
        blocks = {clauses.system(lex, o, 0, 'A"B') for o in clauses.ORDERS}
        self.assertEqual(len(blocks), 6)
        self.assertTrue(all('last([0]=="A\\"B")[1]' in p for p in blocks))
        grid = clauses.screen(lex)
        self.assertEqual(len({r["id"] for r in grid}), 56)
        for r in grid:
            self.assertIsInstance(json.loads(r["messages"][1]["content"]), list)
        final = clauses.reserved({"lex": lex, "order": 0})
        self.assertEqual(len(final), 32)
