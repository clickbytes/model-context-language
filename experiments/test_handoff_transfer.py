import unittest

import handoff_transfer as t


class TransferTests(unittest.TestCase):
    def test_domain_ids_and_reserved_literal(self):
        spec = {"empty": "none", "join": ","}
        def state(deps):
            return t.state_from({"error": None, "answer": t.json.dumps({"confirmed": "13:25",
                                "proposed": None, "open": deps})}, spec)
        self.assertEqual(state(["lights", "sound"]), ("13:25", None, ["lights", "sound"]))
        self.assertIsNone(state(["none"]))
        self.assertIsNone(state(["lights,sound"]))
        self.assertIsNone(state(["sound", "lights"]))
        self.assertEqual(state([]), ("13:25", None, []))
