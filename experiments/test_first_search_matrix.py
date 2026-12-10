import unittest

import first_search_matrix as search


class FirstSearchTests(unittest.TestCase):
    def test_matched_source_twins_and_query_ties(self):
        hits = {route: 0 for route in search.ROUTES}
        reverse_hits = hits.copy()
        for lot, form, counts in search.LOTS:
            docs = search.documents(lot, form, counts)
            self.assertNotEqual(counts[0] == 0, counts[1] == 0)
            for i, owner in enumerate(search.SOURCES):
                queries = {}
                for policy in search.ROUTES:
                    plan, alias, query, selected, ties = search.route(
                        lot, owner, docs, *policy
                    )
                    queries[policy] = query
                    target = f"{lot}-{i + 1}"
                    hits[policy] += target in [d["id"] for d in selected]
                    reverse = (
                        search.fetch(docs, query, reverse_ties=True)[0]
                        if query
                        else docs
                    )
                    reverse_hits[policy] += target in [d["id"] for d in reverse]
                    if policy[0] == "catalog_search":
                        self.assertEqual([m["role"] for m in plan], ["system", "user"])
                        self.assertEqual(alias, search.catalog_lookup(owner))
                    if policy == ("catalog_search", "bound"):
                        self.assertEqual(ties, [target])
                self.assertEqual(
                    queries["search", "generic"], queries["catalog_search", "generic"]
                )
                self.assertNotEqual(
                    queries["search", "bound"], queries["catalog_search", "bound"]
                )
        self.assertEqual(list(hits.values()), [8, 4, 6, 4, 8])
        self.assertEqual(reverse_hits, hits)

    def test_shared_packet_and_operator_legends(self):
        lot, form, counts = search.LOTS[0]
        docs = search.documents(lot, form, counts)
        instructions = {
            s: search.reader(lot, "Registry", s, docs) for s in search.FAMILIES
        }
        self.assertEqual(len({m[1]["content"] for m in instructions.values()}), 1)
        self.assertEqual(len({m[0]["content"] for m in instructions.values()}), 4)
        self.assertTrue(
            all(
                [step["role"] for step in m] == ["system", "user"]
                for m in instructions.values()
            )
        )
        for s in ("named", "ascii"):
            self.assertIn(search.ALIAS_LEGEND, instructions[s][0]["content"])

    def test_stage_costs_and_evidence_scores(self):
        # A deterministic character encoder exercises accounting without a tokenizer dependency.
        class Encoder:
            @staticmethod
            def encode(value):
                return value.encode("utf-8")

        report = search.build(Encoder())
        self.assertEqual(len(report["observations"]), 160)
        self.assertEqual(len(report["summary"]), 20)
        for row in report["observations"]:
            self.assertEqual(
                row["estimated_model_input"],
                row["estimated_preflight_input"]
                + row["estimated_reader_l0"]
                + row["estimated_reader_l1"],
            )
            self.assertEqual(
                row["estimated_preflight_input"] > 0,
                row["acquisition"] == "catalog_search",
            )
            self.assertEqual(row["tool_query_tokens"] > 0, row["acquisition"] != "all")
