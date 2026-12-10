from dataclasses import replace
from itertools import product
import json
import unittest

import organic_trial as t
from organic_live import fragment
from organic_score import summarize
from organic_search import grade
from relative_trial import CASES, INTERFACES, Stage, bind, episode
import terminal_trial
import switch_transfer
import pointer_trial
import pointer_transfer
import anchor_trial
import thread_trial
import typed_actions


class Script:
    meta = {"profile": "fixture"}

    def __init__(self, outputs):
        self.outputs = outputs

    def reset(self):
        self.inputs = []
        self.iterator = iter(self.outputs)

    def reply(self, system, data):
        self.inputs.append((system, data))
        return {
            "text": next(self.iterator),
            "ended": True,
            "in_tokens": 2,
            "out_tokens": 1,
        }

    def configure(self, dialect, constrained):
        self.dialect = dialect


class OrganicTests(unittest.TestCase):
    def test_world_twins_and_sealed_cases(self):
        self.assertFalse(set(t.cases("dev")) & set(t.cases("transfer")))
        for seed, depth, _ in t.cases("transfer"):
            a, b = [t.World.create(seed, depth, n) for n in (0, 1)]
            self.assertEqual(len(set(a.chain + (a.decoy,))), depth + 1)
            self.assertEqual(a.chain, b.chain)
            self.assertEqual(a.opening(), b.opening())
            for key in a.chain[:-1]:
                self.assertEqual(a.rows(key), b.rows(key))
            for ra, rb in zip(a.rows(a.chain[-1]), b.rows(b.chain[-1])):
                self.assertEqual(
                    rb, {**ra, "failed": 1} if ra["source"] == "Registry" else ra
                )

    def test_every_action_codec_and_only_one_instruction(self):
        for action, example, records in product(
            ("verbs", "json", "flat", "words", "marks"),
            ("none", "start", "contrast", "worked"),
            ("objects", "lines", "tuples", "edges"),
        ):
            form = t.Form(actions=action, example=example, records=records)
            w = t.World.create(11, 4, 1)
            script = Script(
                [t.action_text(form, "read", k) for k in w.chain]
                + [t.action_text(form, "contradicted", w.chain[-1])]
            )
            self.assertEqual(t.perform(script, form, w)["status"], "exact")
            self.assertEqual(
                [x[0] for x in script.inputs],
                [t.system_text(form), None, None, None, None],
            )
            for index, key in enumerate(w.chain):
                self.assertEqual(
                    script.inputs[index + 1][1], t.observation(form, key, w.rows(key))
                )

    def test_guesses_repeats_decoys_and_plan(self):
        form = t.Form()
        w = t.World.create(23, 1, 0)
        read = t.action_text(form, "read", w.chain[0])
        correct = t.action_text(form, "supported", w.chain[0])
        examples = [
            ([correct], "wrong_path"),
            ([t.action_text(form, "read", "never-seen")], "undisclosed_id"),
            ([read] * 9, "read_budget"),
            ([read, t.action_text(form, "read", w.decoy), correct], "wrong_path"),
            ([read, t.action_text(form, "contradicted", w.chain[0])], "wrong_finish"),
            ([read, correct], "exact"),
        ]
        for outputs, status in examples:
            self.assertEqual(t.perform(Script(outputs), form, w)["status"], status)
        plan = replace(form, execution="plan_first")
        self.assertEqual(t.perform(Script([read]), plan, w)["status"], "missing_plan")
        self.assertEqual(
            t.perform(Script(['{"plan":["inspect"]}', read, correct]), plan, w)[
                "status"
            ],
            "exact",
        )

    def test_failed_attempts_charged_both_twins_required(self):
        rows = [
            {
                "seed": 1,
                "depth": 1,
                "failed": i,
                "prefix": 1,
                "status": s,
                "turns": [{"in_tokens": 10, "out_tokens": 2}],
            }
            for i, s in enumerate(("wrong_finish", "exact"))
        ]
        stats = summarize(rows)
        self.assertEqual(
            (stats["pairs"], stats["both"], stats["tokens_per_exact"]), (1, 0, 24)
        )
        self.assertIsNone(summarize(rows[:1])["tokens_per_exact"])
        self.assertGreater(
            grade(summarize([{**r, "status": "exact"} for r in rows])), grade(stats)
        )

    def test_incremental_markers_at_real_turn_boundary(self):
        for profile in ("gemma", "qwen"):
            opening = fragment(profile, "UNIQUE-RULE", "first")
            update = fragment(profile, None, "second")
            self.assertEqual((opening + update).count("UNIQUE-RULE"), 1)
            self.assertNotIn("system", update)
            self.assertIn("second", update)


class RelativeTests(unittest.TestCase):
    def test_source_switch_on_same_visible_facts(self):
        for seed, depth, failed, source in CASES:
            stage = Stage(seed, depth, failed)
            path, verdict = stage.expected(source)
            other, opposite = stage.expected(
                "Registry" if source == "Bulletin" else "Bulletin"
            )
            self.assertNotEqual(verdict, opposite)
            if depth > 1:
                self.assertNotEqual(path[1:], other[1:])
            for interface in INTERFACES:
                outputs = (
                    ["READ " + path[0]]
                    if interface in ("absolute", "current")
                    else ["OPEN"]
                )
                for key, nxt in zip(path, path[1:]):
                    rows = stage.data(key)
                    idx = next(
                        i for i, r in enumerate(rows, 1) if r["source"] == source
                    )
                    self.assertEqual(rows[idx - 1]["next"], nxt)
                    outputs.append(
                        {"row": f"ROW {idx}", "source": "FOLLOW " + source}.get(
                            interface, "READ " + nxt
                        )
                    )
                outputs.append(
                    verdict + " " + path[-1] if interface == "absolute" else verdict
                )
                actor = Script(outputs)
                self.assertEqual(
                    episode(actor, interface, seed, depth, failed, source)["status"],
                    "exact",
                )
                self.assertEqual(sum(s is not None for s, _ in actor.inputs), 1)
                self.assertEqual(json.loads(actor.inputs[0][1]), {"start": stage.start})

    def test_bindings_do_not_filter_a_wrong_source(self):
        s = Stage(101, 4, 0)
        seen = s.data(s.start)
        for name in ("Registry", "Bulletin"):
            op, key, _ = bind("source", "FOLLOW " + name, s.start, s.start, seen)
            self.assertEqual((op, key), ("READ", s.expected(name)[0][1]))
        self.assertEqual(bind("current", "PASS", s.start, None, [])[0], "unbound")
        self.assertEqual(bind("absolute", "PASS", s.start, s.start, seen)[0], "format")
        self.assertEqual(
            bind("row", "ROW 2", s.start, "last", s.data(s.levels[-1][0]))[0], "unbound"
        )
        for interface in INTERFACES:
            self.assertEqual(
                bind(interface, "READ X2", s.start, s.start, seen),
                ("READ", "X2", "absolute"),
            )

    def test_typed_actions_all_meanings_remain_available_and_ledger_starts_once(self):
        self.assertEqual(
            typed_actions.grammar_text("letters"), typed_actions.grammar_text("rotated")
        )
        for dialect, codes in typed_actions.DIALECTS.items():
            for case in typed_actions.CASES:
                seed, depth, failed, source = case
                stage = Stage(seed, depth, failed)
                path, verdict = stage.expected(source)
                outputs = [
                    codes[
                        1
                        + next(
                            i
                            for i, r in enumerate(stage.data(key))
                            if r["source"] == source
                        )
                    ]
                    for key in path[:-1]
                ]
                outputs.append(codes[3 if verdict == "PASS" else 4])
                actor = Script(outputs)
                result = typed_actions.episode(actor, dialect, True, *case)
                self.assertEqual(result["status"], "exact")
                self.assertEqual(result["host_reads"], 1)
                self.assertEqual(len(result["turns"]), depth)

    def test_prologue_charges_the_first_read_and_keeps_source_choice_open(self):
        seed, depth, failed, source = 103, 1, 0, "Bulletin"
        stage = Stage(seed, depth, failed)
        path, verdict = stage.expected(source)
        actor = Script([verdict])
        result = episode(
            actor, "source", seed, depth, failed, source, prologue=True, cue=True
        )
        self.assertEqual(
            (result["status"], result["host_reads"], result["reads"]),
            ("exact", 1, path),
        )
        data = json.loads(actor.inputs[0][1])
        self.assertEqual({r["source"] for r in data["rows"]}, {"Bulletin", "Registry"})


class ProductionTests(unittest.TestCase):
    def test_new_source_names_and_terminal_fields_preserve_the_join(self):
        stage = pointer_transfer.Production(251, 2, 1)
        paths, key = stage.expected("Cedar")
        for label in "AB":
            facts = stage.data(paths[label][-1])
            self.assertEqual({r["source"] for r in facts}, {"Atlas", "Cedar"})
            self.assertEqual(
                next(r["failed"] for r in facts if r["source"] == "Cedar"),
                key[label][1],
            )
        for named, sentence in anchor_trial.TREATMENTS:
            a, b = ("A_terminal_id", "B_terminal_id") if named else ("A", "B")
            cite = {"cite": {"source": "Cedar", a: key["A"][0], b: key["B"][0]}}
            actions = [json.dumps({"read": k}) for k in paths["A"] + paths["B"]] + [
                json.dumps(cite)
            ]
            r = anchor_trial.episode(
                Script(actions), named, sentence, 251, 2, 1, "Cedar"
            )
            self.assertEqual(
                (r["status"], r["cited_both_starts"], r["host_joins"]),
                ("exact", False, 1),
            )
            other = anchor_trial.Anchors("rows", "object", not named, sentence)
            self.assertEqual(other.decode(json.dumps(cite)), (None, None))

    def test_pointers_bind_only_observed_ids_in_the_chosen_source(self):
        interface = pointer_trial.Interface("rows", "object")
        facts = [
            ["Q6", "Registry", 0],
            ["Q6", "Bulletin", 2],
            ["M5", "Registry", 1],
            ["M5", "Bulletin", 0],
        ]
        for source, expected in (("Registry", [0, 1]), ("Bulletin", [2, 0])):
            proof = [source, "Q6", "M5"]
            unsigned = pointer_trial.Interface("by_source", "tuple")
            self.assertEqual(unsigned.decode(json.dumps(proof)), ("cite", proof))
            self.assertEqual(
                interface.decode(
                    json.dumps({"cite": dict(zip(("source", "A", "B"), proof))})
                ),
                ("cite", proof),
            )
            resolved = interface.resolve(facts, proof)
            self.assertEqual(
                [resolved["A"][1], resolved["B"][1], resolved["total"]],
                [*expected, sum(expected)],
            )
        self.assertIsNone(interface.resolve(facts, ["unknown", "Q6", "M5"]))
        self.assertIsNone(interface.resolve(facts, ["Registry", "Q6", "unread"]))

    def test_pointer_formats_charge_one_join_and_preserve_both_factual_views(self):
        for view, join in pointer_trial.TREATMENTS:
            seed, depth, swap, source = 199, 3, 0, "Bulletin"
            stage = thread_trial.Production(seed, depth, swap)
            paths, key = stage.expected(source)
            a, b = key["A"][0], key["B"][0]
            finish = {
                "literal": {"finish": key},
                "object": {"cite": {"source": source, "A": a, "B": b}},
                "tuple": [source, a, b],
            }[join]
            actor = Script(
                [json.dumps({"read": k}) for k in paths["A"] + paths["B"]]
                + [json.dumps(finish)]
            )
            row = pointer_trial.episode(actor, view, join, seed, depth, swap, source)
            self.assertEqual(row["status"], "exact")
            self.assertEqual(row["host_joins"], int(join != "literal"))
            last = json.loads(actor.inputs[-1][1])
            if view == "by_source":
                self.assertEqual(set(last["by_source"]), {"Registry", "Bulletin"})
                self.assertEqual(sum(map(len, last["ledger"]["terminal"].values())), 4)
            else:
                self.assertEqual(len(last["ledger"]["terminal"]), 4)
        base = thread_trial.instruction("prose", "formula", True, "Registry")
        self.assertEqual(
            pointer_trial.Interface("rows", "literal").instruction(base), base
        )

    def test_one_visible_fork_supports_both_counterfactual_decisions(self):
        for seed, length, polarity, source in switch_transfer.CASES:
            world = switch_transfer.SwitchingWorld(seed, length, polarity, source)
            other = switch_transfer.SwitchingWorld(
                seed,
                length,
                polarity,
                next(n for n in switch_transfer.NAMES if n != source),
            )
            self.assertEqual(world.opening("object"), other.opening("object"))
            for key in world.trunk:
                self.assertEqual(world.rows(key), other.rows(key))
            self.assertNotEqual(len(world.chain), len(other.chain))
            self.assertNotEqual(world.failed, other.failed)
            form = t.Form()
            actions = [t.action_text(form, "read", k) for k in world.chain]
            actions.append(
                t.action_text(
                    form,
                    "contradicted" if world.failed else "supported",
                    world.chain[-1],
                )
            )
            r = switch_transfer.episode(
                Script(actions), True, True, seed, length, polarity, source
            )
            self.assertTrue(r["fork_correct"])
            self.assertEqual(r["status"], "exact")

    def test_valid_interleavings_and_memory_never_select_a_source(self):
        for seed, depth, swap, source in thread_trial.CASES:
            stage = thread_trial.Production(seed, depth, swap)
            paths, key = stage.expected(source)
            orders = [
                paths["A"] + paths["B"],
                paths["B"] + paths["A"],
                [k for pair in zip(paths["A"], paths["B"]) for k in pair],
            ]
            for order in orders:
                actor = Script(
                    [json.dumps({"read": k}) for k in order]
                    + [json.dumps({"finish": key})]
                )
                row = thread_trial.episode(
                    actor, "loop", "prose", True, seed, depth, swap, source
                )
                self.assertEqual(
                    (row["status"], row["answer_exact"], row["both_terminals"]),
                    ("exact", True, True),
                )
                ledger = json.loads(actor.inputs[-1][1])["ledger"]
                self.assertEqual(ledger["reads"], order)
                self.assertEqual(len(ledger["terminal"]), 4)
                self.assertEqual(
                    {r[1] for r in ledger["terminal"]}, set(("Registry", "Bulletin"))
                )
                self.assertEqual(sum(s is not None for s, _ in actor.inputs), 1)

    def test_thread_join_needs_both_evidence_and_assignment_of_counts(self):
        stage = thread_trial.Production(151, 1, 0)
        paths, key = stage.expected("Registry")
        for reads, answer, expected in [
            ([], key, "wrong_path"),
            (paths["A"], key, "wrong_path"),
            (paths["A"] + paths["B"], {**key, "total": 9}, "wrong_finish"),
        ]:
            actor = Script(
                [json.dumps({"read": k}) for k in reads]
                + [json.dumps({"finish": answer})]
            )
            self.assertEqual(
                thread_trial.episode(
                    actor, "prose", "formula", False, 151, 1, 0, "Registry"
                )["status"],
                expected,
            )

    def test_foil_edits_only_one_terminal_row_and_original_text_matches(self):
        self.assertEqual(
            t.system_text(t.Form(rule="steps")),
            t.system_text(terminal_trial.form_for(False, False)),
        )
        for seed, depth, failed in terminal_trial.CASES:
            one = t.World.create(seed, depth, failed)
            two = terminal_trial.FoilWorld.create(seed, depth, failed)
            self.assertEqual(one.chain, two.chain)
            self.assertEqual(one.opening(), two.opening())
            for key in one.chain[:-1]:
                self.assertEqual(one.rows(key), two.rows(key))
            for a, b in zip(one.rows(one.chain[-1]), two.rows(two.chain[-1])):
                if a["source"] == "Registry":
                    self.assertEqual(a, b)
                else:
                    self.assertEqual(a["next"], one.decoy)
                    self.assertEqual(b["failed"], 1 - failed)


if __name__ == "__main__":
    unittest.main()
