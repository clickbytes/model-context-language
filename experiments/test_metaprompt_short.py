import json
import unittest

import metaprompt_short as study


class ShortPromptTests(unittest.TestCase):
    def test_all_keys_follow_from_the_rows_received(self):
        for case in study.KEY:
            requests = [study.messages(case, arm) for arm in study.ARMS]
            self.assertEqual(len({r[1]["content"] for r in requests}), 1)
            packet = json.loads(requests[0][1]["content"])
            harbor, quay = [next(row for row in packet[s]["rows"] if row["lot"] == packet["lot"])
                            for s in ("harbor", "quay")]
            delta = harbor["units"] - quay["units"]
            answer = (("SHORT" if delta < 0 else "READY"), delta)
            if harbor["revision"] != quay["revision"]:
                answer = ("AUDIT", None)
            self.assertEqual(answer, study.KEY[case])
