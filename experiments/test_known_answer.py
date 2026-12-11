import copy
import json
from pathlib import Path
import tempfile
import unittest

import known_answer as study


class KnownAnswerTrial(unittest.TestCase):
    def test_matched_problems_and_permutations(self):
        jobs = study.assignments()
        self.assertEqual(len(jobs), 42)
        for case in study.CASES:
            self.assertNotEqual(*case["keys"])
            reference = study.instruction(case, "SDR").splitlines()
            orders = [study.instruction(case, key).splitlines() for key in study.ORDERS[1:]]
            self.assertEqual(len({tuple(order) for order in orders}), 6)
            for order in orders:
                self.assertCountEqual(order, reference)
            self.assertEqual(study.instruction(case, "english").splitlines(),
                             [line.split("] ", 1)[1] for line in reference])

    def test_strict_answer_contract(self):
        key = ["K", 0]
        self.assertEqual(study.outcome(' ["K", 0] ', key), "exact")
        self.assertEqual(study.outcome('["M",0]', key), "wrong")
        for raw in ('["K",false]', '["K",0.0]', '["K"]', '```json\n["K",0]\n```'):
            self.assertEqual(study.outcome(raw, key), "format")
        for raw in ('[["K",0]]', '```json\n["K",0]\n```'):
            self.assertTrue(study.wrapper_hides_key(raw, key))
        self.assertFalse(study.wrapper_hides_key('[["K",false]]', key))

    def test_retry_replay_and_stopping(self):
        # A controlled actor solves on attempt 1, 2, 3 or never, in rotation.
        rows = []
        expected_counts = []
        for i, (case, side, data, key, order) in enumerate(study.assignments()):
            previous, turns = [], []
            success = i % 4 + 1
            for n in range(1, study.LIMIT + 1):
                sent = study.fragment("qwen35", study.instruction(case, order), study.request(data, previous))
                raw = json.dumps(key) if n == success else "[]"
                turns.append(dict(text=raw, start_pos=0, opening=True, delta_sha256=study.digest(sent),
                                  in_tokens=10, out_tokens=2))
                if n == success:
                    break
                previous.append(raw)
            rows.append(dict(family=case["family"], side=side, order=order, model={"profile": "qwen35"},
                             turns=turns))
            expected_counts.append(success if success <= study.LIMIT else None)

        with tempfile.TemporaryDirectory() as folder:
            path = Path(folder) / "attempts.jsonl"

            def replay(records):
                path.write_text("\n".join(map(json.dumps, records)), encoding="utf-8")
                return study.replay("qwen35", path)

            episodes = replay(rows)["episodes"]
            self.assertEqual([e["first_exact"] for e in episodes], expected_counts)
            self.assertEqual([e["prompts"] for e in episodes], [n or 3 for n in expected_counts])
            truncated = copy.deepcopy(rows)
            truncated[1]["turns"].pop()
            with self.assertRaisesRegex(ValueError, "Stopping rule"):
                replay(truncated)
            with self.assertRaises(ValueError):
                replay(rows[:-1])


if __name__ == "__main__":
    unittest.main()
