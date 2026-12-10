import json
import unittest

import topic_reader as reader
import topic_trial as trial
from topic_audit import unframe


class TopicTests(unittest.TestCase):
    def test_exactly_one_changed_message_switches_outcome(self):
        for i in range(len(trial.CASES)):
            before, groups, _ = trial.world(i, 0)
            after, edited_groups, _ = trial.world(i, 1)
            self.assertEqual(list(before), list(after))
            changed = {key for key in before if before[key] != after[key]}
            self.assertEqual(len(changed), 1)
            self.assertEqual(groups[0] - edited_groups[0], changed)
            self.assertEqual(edited_groups[1] - groups[1], changed)
            self.assertEqual(sorted(map(len, groups)), [2, 3])

    def test_partition_requires_each_id_once(self):
        a = {"topic": "a", "events": ["1"]}
        b = {"topic": "b", "events": ["2"]}
        self.assertEqual(trial.partition([b, a], ["1", "2"]), {frozenset("1"), frozenset("2")})
        for bad in ([a, a], [a], [b, a, a], [a, {"topic": "b", "events": ["3"]}]):
            self.assertIsNone(trial.partition(bad, ["1", "2"]))

    def test_reader_crosses_novelty_and_balances_key_and_position(self):
        placements = []
        for i in range(len(trial.CASES)):
            known, packet, goal = reader.scenario(i, True)
            novel, other, empty = reader.scenario(i, False)
            self.assertEqual(packet, other)
            self.assertNotEqual(json.loads(known)["new_message"], json.loads(novel)["new_message"])
            self.assertEqual(empty, set())
            pos, key = next((p, g["key"]) for p, g in enumerate(packet) if set(g["events"]) == goal)
            placements.append((pos, key))
            self.assertTrue(reader.correct("key", [key], packet, goal))
            self.assertFalse(reader.correct("key", [key], packet, empty))
            self.assertFalse(reader.correct("ids", list(goal) * 2, packet, goal))
        self.assertEqual({pair: placements.count(pair) for pair in set(placements)},
                         {(0, "T1"): 2, (0, "T2"): 2, (1, "T1"): 2, (1, "T2"): 2})

    def test_diagnostic_unwrap_accepts_only_a_single_outer_fence(self):
        self.assertEqual(unframe('```json\n["T1"]\n```'), ("fence", ["T1"]))
        self.assertEqual(unframe('Here is the result:\n```json\n[]\n```'), ("other", None))
