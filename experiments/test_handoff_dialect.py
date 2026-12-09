import unittest

import handoff_dialect as design
import handoff_dialect_live as live


class DialectTests(unittest.TestCase):
    def setUp(self):
        self.spec = dict(pattern="{C}|{P}|{D}", null="-", empty="-", carrier="c", dock="d", join=",", legend="")

    def test_literal_render_and_collision(self):
        design.validate(self.spec)
        self.assertEqual(design.render(self.spec, (None, "12:30", ["carrier", "dock"])), "-|12:30|c,d")
        for update in ({"carrier": "d"}, {"pattern": "{C}{D}{D}"}, {"join": "{P}"}):
            with self.assertRaises(ValueError):
                design.validate(self.spec | update)

    def test_candidate_legend_is_charged_only_if_present(self):
        state = live.STATES["base"]
        packet = design.render(self.spec, state)
        r = live.receiver("dialect", "dispatch", packet, self.spec)
        self.assertEqual(r[0]["content"], live.two.READ["dispatch"])
        spec = self.spec | {"legend": "C P D"}
        self.assertEqual(live.receiver("dialect", "dispatch", packet, spec)[0]["content"],
                         live.two.READ["dispatch"] + " C P D")
        self.assertNotEqual(live.sender("dialect", live.HISTORY, spec)[1]["content"], packet)
