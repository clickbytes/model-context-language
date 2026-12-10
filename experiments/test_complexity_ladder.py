import json
import unittest

import complexity_ladder as study
import complexity_report as report
import portfolio_trial
import offer_clarification


def reverse_read(packet, level):
    """Scan offers newest-first and inspect only later rows delivered before the cutoff."""
    events = packet["events"][: packet["through"]]
    for pos in reversed(range(len(events))):
        order, kind, quote, units = events[pos]
        if order != packet["target"] or kind != "offer":
            continue
        later = [
            (event, who)
            for lot, event, ref, who in events[pos + 1 :]
            if (lot, ref) == (order, quote) and event in ("release", "withdraw")
        ]
        decisions = [event for event, who in later if [order, who] in packet["rights"]]
        if level == "offer" or (
            level == "released" and any(event == "release" for event, _ in later)
        ):
            return [quote, units]
        if level == "active" and decisions[-1:] == ["release"]:
            return [quote, units]
    return [None, None]


class ComplexityTests(unittest.TestCase):
    def test_clarification_changes_only_the_registered_sentence(self):
        grids = offer_clarification.schedule()
        original = {
            r["case"]: r["messages"]
            for r in study.schedule()
            if r["style"] == "standard" and r["level"] == "offer"
        }
        transfer_payloads = {
            r["case"]: r["messages"][1] for r in portfolio_trial.schedule()
        }
        self.assertEqual(len({r["id"] for r in grids}), 42)
        for r in grids:
            if r["style"] == "explicit":
                amended = r["messages"][0]["content"].replace(
                    " " + offer_clarification.SENTENCE, ""
                )
                self.assertEqual(amended, study.prompt("standard", "offer"))
            if r["level"] == "repeat" and r["style"] == "standard":
                self.assertEqual(r["messages"], original[r["case"]])
            if r["level"] == "transfer":
                self.assertEqual(r["messages"][1], transfer_payloads[r["case"]])
            self.assertEqual(
                r["key"], reverse_read(json.loads(r["messages"][1]["content"]), "offer")
            )

    def test_portfolio_keys_with_forward_state_and_dynamic_programming(self):
        controls = study.LEVELS[-1]
        rows = portfolio_trial.schedule()
        self.assertEqual(len({r["id"] for r in rows}), 40)
        for r in rows:
            packet = json.loads(r["messages"][1]["content"])
            if r["level"] == controls:
                self.assertEqual(r["key"], study.oracle(packet)[2])
                self.assertEqual(
                    r["messages"][0]["content"], study.prompt(r["style"], controls)
                )
                continue
            active = {}
            for order, kind, ref, detail in packet["events"][: packet["through"]]:
                if order != packet["target"]:
                    continue
                if kind == "offer":
                    active[ref] = [detail, False]
                elif ref in active and [order, detail] in packet["rights"]:
                    active[ref][1] = kind == "release"
            items = list(active)
            choices = {0: ()}
            for index, (units, valid) in enumerate(active.values()):
                if valid:
                    for subtotal, prefix in list(choices.items()):
                        amount, selected = subtotal + units, (*prefix, index)
                        if amount > packet["budget"]:
                            continue
                        previous = choices.get(amount)
                        if previous is None or (len(selected), selected) < (
                            len(previous),
                            previous,
                        ):
                            choices[amount] = selected
            total = max(choices)
            self.assertEqual(r["key"], [[items[i] for i in choices[total]], total])

    def test_matched_cells_and_independent_keys(self):
        rows = study.schedule()
        self.assertEqual(len({r["id"] for r in rows}), 108)
        self.assertEqual(len({r["messages"][0]["content"] for r in rows}), 9)
        cases = {r["case"] for r in rows}
        self.assertEqual(len(cases), 12)
        for case in cases:
            batch = [r for r in rows if r["case"] == case]
            self.assertEqual(len(batch), 9)
            self.assertEqual(len({r["messages"][1]["content"] for r in batch}), 1)
            for r in batch:
                self.assertEqual([m["role"] for m in r["messages"]], ["system", "user"])
                packet = json.loads(r["messages"][1]["content"])
                self.assertEqual(set(packet), {"target", "through", "rights", "events"})
                self.assertEqual(reverse_read(packet, r["level"]), r["key"])

    def test_twins_change_only_the_frozen_factor_and_top_level_answer(self):
        cases = {r["id"]: r for r in json.loads(study.CASES.read_bytes())}
        for (a, b), change in zip(report.TWINS, ("rights", "through"), strict=True):
            left, right = cases[a], cases[b]
            differences = {
                k
                for k in ("target", "through", "rights", "events")
                if left[k] != right[k]
            }
            self.assertEqual(differences, {change})
            self.assertEqual(left["keys"][:2], right["keys"][:2])
            self.assertNotEqual(left["keys"][2], right["keys"][2])

    def test_partial_and_typed_scores(self):
        self.assertEqual(report.grade(None, ["07", 0]), "unsent")
        for text, expected in (
            ('["07",0]', "correct"),
            ('["07",false]', "wrong"),
            ("[7,0]", "wrong"),
            ('{"07":0}', "wrong"),
            ("", "malformed"),
        ):
            self.assertEqual(
                report.grade({"error": None, "answer": text}, ["07", 0]), expected
            )
        self.assertEqual(
            report.grade({"error": "RuntimeError", "answer": '["07",0]'}, ["07", 0]),
            "transport",
        )
