import json
import unittest

import handoff_ids as h1b
from test_handoff import fixture


class VocabularyTests(unittest.TestCase):
    def test_receivers_share_the_literal_first_packet(self):
        def call(ident, messages):
            result = fixture(ident.replace("both", "base"), messages)
            result["id"] = ident
            result["answer"] = json.dumps(dict(zip(("time", "open"), h1b.KEYS[ident.split("-")[1]])))
            return result
        rows = [h1b.run_cell(*cell, call) for cell in h1b.schedule()]
        self.assertEqual(sum(len(r["calls"]) for r in rows), 44)
        self.assertEqual(sum(h1b.replay(rows).values()), 32)
        for row in rows:
            a, b = row["calls"][-2:]
            self.assertEqual(a["messages"][1], b["messages"][1])
            self.assertEqual(sorted(len(c["messages"][0]["content"]) for c in (a, b))[1]
                             - min(len(c["messages"][0]["content"]) for c in (a, b)), len(h1b.IDS))
