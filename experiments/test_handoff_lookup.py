import unittest

import handoff_lookup as lookup


class LookupTests(unittest.TestCase):
    def setUp(self):
        self.packet = {"answer": '{"lookup":true}', "error": None}
        self.full = {"messages": [{"content": "question"}, {"content": "source"}]}

    def test_missing_ref_yields_no_fallback(self):
        paths = lookup.routes("R42", self.packet, self.full, "missing", {})
        self.assertEqual(paths["reactive"], [self.packet])
        self.assertEqual(paths["schema"], [])

    def test_scope_and_actual_request_gate_full_response(self):
        registry = {"bound": "source"}
        inside = lookup.routes("R24", self.packet, self.full, "bound", registry)
        self.assertEqual(inside["reactive"], [self.packet, self.full])
        self.assertEqual(inside["schema"], [self.packet])
        wrong = {"answer": '{"time":"20:05"}', "error": None}
        outside = lookup.routes("R42", wrong, self.full, "bound", registry)
        self.assertEqual(outside["reactive"], [wrong])
        self.assertEqual(outside["schema"], [self.full])
        with self.assertRaisesRegex(ValueError, "differs from referenced source"):
            lookup.routes("R42", self.packet, self.full, "bound", {"bound": "another log"})

    def test_lookup_is_an_exact_boolean_contract(self):
        for text in ('{"lookup":1}', '{"lookup":false}', '{"lookup":true,"time":"10:05"}'):
            self.assertFalse(lookup.is_lookup({"answer": text, "error": None}))
