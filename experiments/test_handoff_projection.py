import json
import unittest

import handoff_projection as h


class ProjectionTests(unittest.TestCase):
    def setUp(self):
        self.rows = json.loads(h.tables.packets("regular", h.tables.STATES)["json"][1])

    def test_every_id_in_every_position(self):
        for start in range(len(self.rows)):
            batch = h.Batch(self.rows[start:] + self.rows[:start])
            for ident, c, p, deps in h.tables.STATES:
                self.assertEqual(batch.lookup(ident), {"status": "found", "value": {
                    "confirmed": c, "proposed": p, "open": deps}})

    def test_missing_ambiguous_and_null_are_distinct(self):
        batch = h.Batch(self.rows + [self.rows[0] | {"confirmed": "12:00"}])
        self.assertEqual(batch.lookup("A1"), {"status": "ambiguous"})
        self.assertEqual(batch.lookup("a1"), {"status": "missing"})
        self.assertEqual(batch.lookup("F6")["value"], {"confirmed": None, "proposed": None, "open": []})
        with self.assertRaises(ValueError):
            h.Batch([{"id": "X"}]).lookup("X")
