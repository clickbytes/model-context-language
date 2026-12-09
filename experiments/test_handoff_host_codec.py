import unittest

import handoff_host_codec as codec


class HostCodecTests(unittest.TestCase):
    def test_strict_input_boundaries(self):
        for invalid in (
            '{"confirmed":"24:00","proposed":null,"open":[]}',
            '{"confirmed":"00:60","proposed":null,"open":[]}',
            '{"confirmed":0,"proposed":null,"open":[]}',
            '{"confirmed":null,"proposed":null,"open":["dock","carrier"]}',
            '{"confirmed":null,"proposed":null,"open":["carrier","carrier"]}',
            '{"confirmed":null,"proposed":null,"open":["carrier booking"]}',
            '{"confirmed":null,"confirmed":"07:15","proposed":null,"open":[]}',
            '{"confirmed":null,"open":[]}',
        ):
            with self.subTest(invalid=invalid), self.assertRaises(ValueError):
                codec.decode_state(invalid)

    def test_midnight_and_absence_remain_distinct(self):
        text = '{"confirmed":"00:00","proposed":null,"open":["carrier","dock"]}'
        self.assertEqual(codec.decode_state(text), ("00:00", None, ["carrier", "dock"]))
