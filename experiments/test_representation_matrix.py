import unittest

import representation_matrix as r


class RepresentationTests(unittest.TestCase):
    def test_closed_and_resolved_anchor_reads_share_encoder(self):
        requests = []

        def capture(ident, msgs):
            requests.append((ident, msgs))
            return {"answer": '["U4","P3","V7"]', "error": None}
        r.run("base", "anchors", capture)
        self.assertEqual(len(requests), 3)
        self.assertEqual(requests[1][1][1]["content"], '["U4","P3","V7"]')
        self.assertEqual(r.json.loads(requests[2][1][1]["content"]), [r.SOURCE[i] for i in (0, 2, 3)])

    def test_resolution_and_missingness(self):
        for bad in ('["unknown"]', '["P3","P3"]', '{}', 'true', ''):
            self.assertIsNone(r.resolve(bad, r.SOURCE))
        self.assertEqual(r.field_scores(None, r.KEY["base"]), ["absent"] * 4)
        ans = dict(zip(r.FIELDS, ["UNKNOWN", "Mira", "V7", ["CONFIRMED"]]))
        self.assertEqual(r.field_scores({"answer": r.compact(ans), "error": None}, r.KEY["base"]),
                         ["abstain", "pass", "pass", "wrong"])
