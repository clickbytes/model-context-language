import csv
import io
import unittest

import handoff_tables as t


class BatchTests(unittest.TestCase):
    def test_normalized_table_controls_preserve_every_row_under_reordering(self):
        for states in (t.STATES, list(reversed(t.STATES))):
            for schema in t.FIELDS:
                variants = t.packets(schema, states)
                csv_rows = list(csv.reader(io.StringIO(variants["canonical_csv"][1])))
                self.assertEqual(csv_rows[0], ["id", "confirmed", "proposed", "open"])
                pipe_rows = [line.split("|") for line in variants["compact_table"][1].splitlines()]
                expected = [[i, c or "null", p or "null", ",".join(deps) or "none"] for i, c, p, deps in states]
                self.assertEqual(csv_rows[1:], expected)
                self.assertEqual(pipe_rows, expected)
