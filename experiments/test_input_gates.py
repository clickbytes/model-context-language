import itertools
import json
import unittest
from unittest.mock import patch

import gate_bound_review
import gate_chain
import gate_invariants
import gate_report
import gate_transfer
import gate_tree
import gate_trial as trial
import gate_updates as updates
import owner_choice
import recursive_gate as loop


def reply(value):
    return {"answer": json.dumps(value), "error": None}


class GateTests(unittest.TestCase):
    def test_sibling_budgets_and_terminal_zero_on_all_small_dags(self):
        study = gate_invariants.enumerate_graphs()
        self.assertEqual((study["graphs"], study["independent_agreement"]), (21, 8400))
        self.assertEqual(study["alternatives"]["per_branch"]["over_budget"], 90)
        self.assertEqual(study["alternatives"]["stop_on_last"]["false_stop"], 315)

    def test_owner_binding_in_l0_for_separate_reviewer(self):
        parents = {
            "s23-author-" + name: reply({"source": "Plan"}) for name in gate_chain.CASES
        }
        with patch.object(gate_chain, "proposals", return_value=parents):
            rows = gate_bound_review.grid("luna56")
        for r in rows:
            system, user = r["messages"]
            self.assertEqual(json.loads(user["content"]), {"proposed": "Plan"})
            self.assertEqual(
                json.loads(system["content"].split("\nOwner envelope: ")[1]),
                trial.envelope(gate_chain.CASES[r["case"]]),
            )

    def test_owner_rule_and_binding(self):
        options = [None, "Registry", "Plan", "Archive"]
        manifests = [
            [],
            ["Registry"],
            ["Plan"],
            list(trial.AB),
            list(reversed(trial.AB)),
        ]
        for manifest, selected, fallback in itertools.product(
            manifests, options, options
        ):
            owner = {"available": manifest, "selected": selected, "fallback": fallback}
            candidates = [s for s in (selected, fallback) if s is not None]
            expected = candidates[:1] if candidates else manifest
            bound = (
                expected[0] if len(expected) == 1 and expected[0] in manifest else None
            )
            self.assertEqual(trial.preflight(owner), bound)
        for c in trial.CASES:
            self.assertEqual(trial.preflight(trial.envelope(c)), c.expected_source)
            if c.expected_source:
                values = [
                    r[2]
                    for r in json.loads(trial.packet(c))
                    if r[:2] == [c.expected_source, "sealed"]
                ]
                self.assertEqual(values[-1], c.expected_value)

    def test_channel_invariance_and_schedule(self):
        rows = trial.grid()
        self.assertEqual(len({r["id"] for r in rows}), 43)
        for c in trial.CASES:
            variants = [r for r in rows if r["case"] == c.name]
            self.assertEqual(
                {r["messages"][1]["content"] for r in variants}, {trial.packet(c)}
            )
            for r in variants:
                self.assertEqual([m["role"] for m in r["messages"]], ["system", "user"])
                self.assertNotIn("[source Plan]", r["messages"][0]["content"])

    def test_model_proposals_cannot_add_fields_or_sources(self):
        for src in (None, *trial.AB):
            self.assertEqual(gate_chain.decode(reply({"source": src})), ("ok", src))
        for extra in (
            {"source": "Archive"},
            {"source": "Plan", "budget": 99},
            {"source": ["Plan"]},
            {"source": "[execute]"},
            1,
            None,
        ):
            self.assertEqual(gate_chain.decode(reply(extra))[0], "invalid")
        duplicate = {"error": None, "answer": '{"source":"Plan","source":"Registry"}'}
        self.assertEqual(gate_chain.decode(duplicate)[0], "invalid")

    def test_owner_amendment_preserves_packet_and_authorship_is_a_label(self):
        for c, author in itertools.product(
            trial.CASES, ("human", "assisted", "machine")
        ):
            p = trial.preview(c, author)
            self.assertEqual(p["bound"], c.expected_source)
            self.assertEqual(len(p["messages"]), 0 if c.expected_source is None else 2)
            for name in trial.AB:
                updated = trial.preview(c, author, name)
                if name in c.available:
                    self.assertEqual(updated["bound"], name)
                    self.assertEqual(updated["messages"][1]["content"], trial.packet(c))
                else:
                    self.assertEqual(updated["state"], "ask")

    def test_exact_value_and_ask_scores(self):
        self.assertEqual(
            gate_report.outcome({"value": 7}, {"value": 7}), "correct_value"
        )
        self.assertEqual(gate_report.outcome(trial.ASK, trial.ASK), "correct_ask")
        self.assertEqual(gate_report.outcome({"value": 1}, trial.ASK), "unbound_value")
        self.assertEqual(
            gate_report.outcome(trial.ASK, {"value": 1}), "unnecessary_ask"
        )
        for value in (True, 1.0, "1"):
            self.assertEqual(
                gate_report.outcome({"value": value}, {"value": 1}), "malformed"
            )

    def test_recursive_repair_and_global_budget(self):
        initial = loop.CASES["two-fields"]
        one = dict(initial, status="sealed")
        state = loop.step(loop.start(initial, 2), reply(one))
        self.assertEqual((state.outcome, state.remaining), ("revise", 1))
        self.assertEqual(loop.step(state, reply(loop.OWNER)).outcome, "pass")
        self.assertEqual(loop.step(state, reply(initial)).outcome, "cycle")
        self.assertEqual(loop.step(state, reply(one)).outcome, "unchanged")
        self.assertEqual(
            loop.step(loop.start(initial, 1), reply(one)).outcome, "budget"
        )
        self.assertEqual(
            loop.step(
                loop.start(initial, 2), reply(dict(initial, source="Plan"))
            ).outcome,
            "no_progress",
        )
        self.assertEqual(loop.step(state, reply({"budget": 999})).outcome, "invalid")
        self.assertEqual(loop.step(state, {"error": "timeout"}).outcome, "transport")
        self.assertEqual(loop.start(loop.OWNER, 0).outcome, "pass")
        self.assertEqual(loop.start(initial, 0).outcome, "budget")
        with self.assertRaises(ValueError):
            loop.step(loop.start(loop.OWNER, 0), reply(one))

    def test_graph_keys_immutability_and_same_legend(self):
        before = json.dumps(gate_tree.CASES, sort_keys=True)
        for c in gate_tree.CASES:
            self.assertEqual(gate_tree.evaluate(c), c["expected"], c["name"])
        self.assertEqual(before, json.dumps(gate_tree.CASES, sort_keys=True))
        rows = gate_tree.grid(None)
        for plain, op in zip(rows[::2], rows[1::2]):
            self.assertTrue(
                op["messages"][0]["content"].endswith(plain["messages"][0]["content"])
            )
            self.assertEqual(plain["messages"][1], op["messages"][1])

    def test_hidden_world_ceiling_and_unchanged_payload(self):
        rows = owner_choice.grid(None)
        for group in range(0, len(rows), 4):
            guess, ask, left, right = rows[group : group + 4]
            self.assertEqual(guess["hidden"], [left["key"], right["key"]])
            self.assertNotEqual(left["key"], right["key"])
            self.assertEqual(
                len({r["messages"][1]["content"] for r in [guess, ask, left, right]}), 1
            )
            self.assertEqual(ask["key"], trial.ASK)
            for answer in (left["key"], right["key"], trial.ASK):
                self.assertLessEqual(
                    sum(gate_report.exact(answer, k) for k in guess["hidden"]), 1
                )

    def test_graph_transfer_control_and_counterfactual(self):
        baseline = next(
            r
            for r in gate_tree.grid(None)
            if r["case"] == "diamond" and r["arm"] == "english"
        )
        transfer = gate_transfer.grid(None)
        self.assertEqual(len(transfer), 21)
        self.assertEqual(transfer[0]["messages"], baseline["messages"])
        cases = {c["name"]: c for c in gate_transfer.CASES}
        a, b = cases["dag-four-visits"], cases["dag-three-visits"]
        self.assertEqual(a["nodes"], b["nodes"])
        self.assertEqual(a["root_budget"], b["root_budget"])
        self.assertEqual(
            (gate_tree.evaluate(a)["stop"], gate_tree.evaluate(b)["stop"]),
            ("pass", "limit"),
        )

    def test_amendment_signal_needs_no_access_to_the_key(self):
        fixed = [c for c in updates.CASES if not c.amendment]
        self.assertEqual(len(fixed), 4)
        for c in fixed:
            self.assertEqual(updates.unchanged(c), c.expected)
        for row, c in zip(updates.grid(None), updates.CASES):
            self.assertEqual(
                json.loads(row["messages"][1]["content"]),
                {"machine_proposal": c.proposed},
            )
            state = json.loads(
                row["messages"][0]["content"].split("\nOwner state: ")[1]
            )
            self.assertEqual(
                state,
                {
                    "prior": c.previous,
                    "amendment": c.amendment,
                    "available": list(c.available),
                },
            )


if __name__ == "__main__":
    unittest.main()
