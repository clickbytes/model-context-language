import json
import unittest

import first_search_matrix as search
import master_matrix as space


class MasterMatrixTests(unittest.TestCase):
    def test_nested_levels_and_sources(self):
        catalog = space.catalog()
        axes = catalog["axes"]
        self.assertEqual(len(axes["registry_operator"]["levels"]), 23)
        self.assertEqual(len(axes["r2_representation"]["levels"]), 16)
        self.assertEqual(len(axes["s2_renderer"]["levels"]), 8)
        self.assertEqual(catalog["bridge"]["renderers"], search.FAMILIES)
        self.assertTrue(
            all((space.ROOT / d["source"]).is_file() for d in axes.values())
        )
        for panel in catalog["panels"].values():
            self.assertTrue(set(panel["axes"]) <= axes.keys())
            self.assertTrue((space.ROOT / panel["source"]).is_file())

    def test_screen_preserves_pairs_and_planned_interactions(self):
        full = space.backgrounds()
        subset = space.screen(full)
        self.assertEqual(len(set(full)), 45)
        self.assertTrue(set(space.pilot(full)) <= set(subset) < set(full))
        self.assertEqual(
            set().union(*map(space.pairs, full)), set().union(*map(space.pairs, subset))
        )
        self.assertTrue(
            set(map(tuple, space.SPEC["bridge"]["priority_triples"])) <= set(subset)
        )
        self.assertEqual(
            set(r[0] for r in full), {f"{a}/{q}" for a, q in search.ROUTES}
        )
        self.assertEqual(subset, space.screen(full))

    def test_same_payload_and_keys_within_rendering_block(self):
        seen = {}
        ids = set()
        for r in space.jobs(space.backgrounds()):
            ids.add(r["id"])
            system, user = r["reader_messages"]
            self.assertEqual((system["role"], user["role"]), ("system", "user"))
            previous, styles = seen.setdefault(
                r["matched_block"], ((user, r["scoring"]), set())
            )
            self.assertEqual(previous, (user, r["scoring"]))
            styles.add(r["reader_style"])
            if r["packet_view"] == "ids_only":
                self.assertFalse(r["scoring"]["answer_recoverable"])
            if r["task"] == "reconcile" and r["acquisition"] != "all":
                self.assertIsNone(r["scoring"]["packet_key"])
        self.assertEqual(len(ids), 1440)
        self.assertEqual(len(seen), 360)
        self.assertTrue(
            all(styles == search.FAMILIES.keys() for _, styles in seen.values())
        )

    def test_common_slice_matches_archived_search_and_costs(self):
        grid = json.loads((space.ROOT / "results/master-matrix.json").read_bytes())
        first = json.loads(
            (space.ROOT / "results/first-search-matrix.json").read_bytes()
        )
        cells = {
            (r["route"], r["style"]): r
            for r in grid["cells"]
            if r["view"] == "records" and r["task"] == "verify"
        }
        for r in first["summary"]:
            c = cells[f"{r['acquisition']}/{r['query_form']}", r["reader_style"]]
            self.assertEqual(c["estimated_model_input"], r["estimated_model_input"])
            self.assertEqual(c["recoverable"], r["evidence_jobs"])
        self.assertEqual(
            sum(r["jobs"] for r in grid["cells"]), grid["full"]["fixture_jobs"]
        )
        for stage, rows, histories in (
            ("pilot", space.pilot(space.backgrounds()), space.PILOT_HISTORIES),
            ("screen", space.screen(space.backgrounds()), None),
        ):
            self.assertEqual(
                sum(1 for _ in space.jobs(rows, histories)), grid[stage]["fixture_jobs"]
            )
