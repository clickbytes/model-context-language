import unittest

import inspection_episode as scene


class InspectionEpisodeTests(unittest.TestCase):
    def test_schedule_and_instruction_boundary(self):
        full = {row["id"]: row for row in scene.assignments("full")}
        pilot = list(scene.assignments("pilot"))
        self.assertEqual(len(full), 128)
        self.assertEqual(len({row["id"] for row in pilot}), 64)
        self.assertTrue(all(full[row["id"]] == row for row in pilot))
        scripts, openings = {}, {}
        for row in full.values():
            system, user = row["opening"]
            self.assertEqual([system["role"], user["role"]], ["system", "user"])
            self.assertEqual(
                scripts.setdefault((row["style"], row["mode"]), system), system
            )
            self.assertEqual(
                openings.setdefault((row["world"], row["depth"]), user), user
            )

    def test_local_rehearsal_matches_independent_keys_and_twins(self):
        paths = {
            "north": ["T8", "V3", "H6", "Z9", "A7", "Q2", "M9", "P4"],
            "south": ["D4", "U8", "C5", "J7", "F2", "X3", "K6", "W9"],
        }
        for world, path in paths.items():
            for depth in scene.DEPTHS:
                for mode in scene.MODES:
                    twins = []
                    for failures, verdict in ((0, "supported"), (1, "contradicted")):
                        run = scene.reference(world, depth, failures, "english", mode)
                        events = run["events"]
                        self.assertEqual(
                            len(events), depth + 1 + (mode == "plan_first")
                        )
                        reads = [e for e in events if "read" in e["action"]]
                        self.assertEqual(
                            [e["action"]["read"] for e in reads], path[-depth:]
                        )
                        self.assertEqual(
                            events[-1],
                            {
                                "action": {
                                    "finish": {"id": path[-1], "verdict": verdict}
                                }
                            },
                        )
                        self.assertFalse(any("role" in e for e in events))
                        twins.append(reads)
                    self.assertEqual(twins[0][:-1], twins[1][:-1])
                    for a, b in zip(
                        twins[0][-1]["observation"]["rows"],
                        twins[1][-1]["observation"]["rows"],
                    ):
                        self.assertEqual(
                            b, {**a, "failed": 1} if a["source"] == "Registry" else a
                        )


if __name__ == "__main__":
    unittest.main()
