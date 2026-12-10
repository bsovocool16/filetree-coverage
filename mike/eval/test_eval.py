"""
Tests for the eval itself: the reference report passes every case, and the
scorer catches each kind of mistake an audit can make. Run from mike/eval:

    python3 -m unittest test_eval
"""
from __future__ import annotations

import re
import tempfile
import unittest
from pathlib import Path

import mike_eval as m

HERE = Path(__file__).resolve().parent
CRITICAL = {"false_open", "missed_named_unopened", "missed_expected_unopened",
            "map_missing", "map_missing_row", "map_length", "map_false_open", "map_missed_named_unopened"}
CASES = sorted((HERE / "cases").glob("*.json"))


class Eval(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.tmp = tempfile.TemporaryDirectory()
        cls.rooms = Path(cls.tmp.name)
        m.make_rooms(cls.rooms)
        cls.room = cls.rooms / "lantern"

    @classmethod
    def tearDownClass(cls):
        cls.tmp.cleanup()

    def ref(self, name):
        case = m.load_case(HERE / "cases" / f"{name}.json")
        return case, m.reference_report(case, self.room)

    def test_reference_passes_every_case(self):
        for p in CASES:
            case = m.load_case(p)
            if case.get("expect_refusal"):
                continue
            room = m.room_for(case, self.rooms)
            with self.subTest(case=case["id"]):
                r = m.score(case, m.reference_report(case, room), room)
                self.assertTrue(r["pass"], r)
                self.assertEqual(r["file_accuracy"], 1.0)

    def test_oracle_matches_plugin_on_q1(self):
        o = m.oracle(m.load_case(HERE / "cases" / "q1-same-turn.json"), self.room)
        self.assertEqual(o["named_unopened"], ["03 Material Contracts/3.4 Financing/3.4.01 Credit Agreement - First Meridian Bank.txt"])
        self.assertEqual(o["counts"]["named"], 11)
        self.assertEqual(o["tiers"]["03 Material Contracts/3.4 Financing/3.4.01 Credit Agreement - First Meridian Bank.txt"], "looked")

    def test_next_turn_hides_searches(self):
        o = m.oracle(m.load_case(HERE / "cases" / "q2-next-turn.json"), self.room)
        self.assertEqual(o["counts"]["matched"] + o["counts"]["looked"], 0)

    def fails_with(self, name, mutate, kind):
        case, text = self.ref(name)
        bad = mutate(text)
        self.assertNotEqual(bad, text, "mutation did not change the report")
        room = m.room_for(case, self.rooms)
        r = m.score(case, bad, room)
        if kind in CRITICAL:
            self.assertFalse(r["pass"])
        self.assertIn(kind, {x[0] for x in r["critical"] + r["errors"]}, r)

    def test_catches_false_open(self):
        self.fails_with("q1-same-turn", lambda t: t.replace("○ 9.02 Pollution", "● 9.02 Pollution"), "false_open")

    def test_catches_named_unopened_marked_opened(self):
        self.fails_with("q1-same-turn", lambda t: t.replace("! 3.4.01", "■ 3.4.01"), "false_open")

    def test_catches_missed_named_unopened(self):
        def drop(t):
            t = t.replace("! 3.4.01", "◐ 3.4.01")
            return re.sub(r"### Named in the answer, never opened\n- [^\n]*\n", "", t)
        self.fails_with("q1-same-turn", drop, "missed_named_unopened")

    def test_catches_missed_expected(self):
        self.fails_with("q1-same-turn", lambda t: t.replace("- 9.03 D&O Policy.txt: not touched\n", ""), "missed_expected_unopened")

    def test_catches_missed_open(self):
        self.fails_with("q2-next-turn", lambda t: t.replace("● 6.03", "· 6.03"), "missed_open")

    def test_catches_wrong_lower_tier(self):
        self.fails_with("q1-same-turn", lambda t: t.replace("○ 9.02 Pollution", "· 9.02 Pollution"), "tier")

    def test_catches_missing_file(self):
        self.fails_with("q1-same-turn", lambda t: t.replace("  · 4.05 Domain Names.txt\n", ""), "missing_from_tree")

    def test_catches_wrong_script_count(self):
        self.fails_with("script-next-turn", lambda t: t.replace("7 documents were read", "5 documents were read"), "script_count")

    def test_reads_folder_prefixed_names(self):
        case, text = self.ref("q2-next-turn")
        text = text.replace("- 9.04 Loss Runs", "- 09 Insurance / 9.04 Loss Runs")
        self.assertTrue(m.score(case, text, self.room)["pass"])



    # ---- the colour map

    @staticmethod
    def row(t, folder, fn):
        return re.sub(r"(?m)^(" + re.escape(folder) + r" +)(\S+)", lambda mm: mm.group(1) + fn(mm.group(2)), t, count=1)

    def test_map_false_open(self):
        self.fails_with("q2-next-turn", lambda t: self.row(t, "01 Corporate", lambda r: "🟦" + r[1:]), "map_false_open")

    def test_map_missed_red(self):
        self.fails_with("q1-same-turn", lambda t: t.replace("🟥", "🟨", 1), "map_missed_named_unopened")

    def test_map_length(self):
        self.fails_with("q2-next-turn", lambda t: self.row(t, "10 Tax", lambda r: r[1:]), "map_length")

    def test_map_lower_tier(self):
        self.fails_with("q1-same-turn", lambda t: t.replace("🟪", "⬜", 1), "map_tier")

    def test_map_missing(self):
        self.fails_with("q2-next-turn", lambda t: re.sub(r"```text\n01 Corporate +⬜.*?```\n", "", t, flags=re.S), "map_missing")

    def test_map_big_folder_count(self):
        case = m.load_case(HERE / "cases" / "big-room-same-turn.json")
        room = m.room_for(case, self.rooms)
        text = m.reference_report(case, room)
        self.assertTrue(m.score(case, text, room)["pass"])
        r = m.score(case, text.replace("+411", "+400"), room)
        self.assertIn("map_length", {x[0] for x in r["critical"]})


if __name__ == "__main__":
    unittest.main()
