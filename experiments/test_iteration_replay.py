import unittest

import iteration_replay as policy


class IterationReplayTests(unittest.TestCase):
    def test_matched_blocks_reproducibility_and_reward_updates(self):
        for profile in ("luna6", "luna56"):
            archive = policy.read_study(profile)
            steps = policy.replay(archive, 29)
            self.assertEqual(steps, policy.replay(archive, 29))
            cases = [case for step in steps for case in step["cases"]]
            self.assertCountEqual(cases, archive["english"].keys())
            self.assertEqual(steps[0]["candidate"]["wrong_stop"], ["dag-three-visits"])
            self.assertEqual(steps[0]["beta_after"], [1, 2])
            counts = {arm: [1, 1] for arm in policy.ARMS}
            for step in steps:
                arm = step["chosen"]
                self.assertEqual(step["beta_before"], counts[arm])
                reward = all(archive[arm][case]["exact"] for case in step["cases"])
                self.assertEqual(step["candidate"]["reward"], int(reward))
                counts[arm][0 if reward else 1] += 1
                self.assertEqual(step["beta_after"], counts[arm])
                self.assertEqual(step["control"]["reward"], 1)

    def test_no_access_to_outcomes_of_unchosen_arms_or_future_blocks(self):
        archive = policy.read_study("luna6")
        observed = policy.replay(archive, 29)
        # Withholding every unchosen answer must leave every decision and update identical.
        masked = {arm: {} for arm in archive}
        for step in observed:
            for case in step["cases"]:
                for arm in (policy.CONTROL, step["chosen"]):
                    masked[arm][case] = archive[arm][case]
        self.assertEqual(policy.replay(masked, 29), observed)
        arm = observed[-1]["chosen"]
        case = observed[-1]["cases"][0]
        masked[arm][case] = {**masked[arm][case], "exact": True}
        changed = policy.replay(masked, 29)
        self.assertEqual(changed[:-1], observed[:-1])
        self.assertEqual(changed[-1]["draws"], observed[-1]["draws"])
        self.assertNotEqual(changed[-1]["beta_after"], observed[-1]["beta_after"])
