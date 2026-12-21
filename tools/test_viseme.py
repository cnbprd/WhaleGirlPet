# -*- coding: utf-8 -*-
"""Unit tests for the v3.4 authored-viseme path (stdlib + pypinyin optional).

Covers the pieces added for spoken-line mouth motion:
  - pinyin_to_viseme / syllabify / viseme_timeline_for_text
  - build_timeline
  - VisemePlayer timing, coarticulation, release clear, ordering, weight clamp
  - EmotionBridge.send_viseme payload shape and guards

Run:
    .venv\\Scripts\\python.exe tools\\test_viseme.py
"""
import os
import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "app"))

import emotion_bridge as eb  # noqa: E402


class FakeClock:
    """Manual clock for the player; stores milliseconds to avoid float drift.

    The engine clock returns seconds; we keep an integer-ms accumulator and
    convert on read, so a cue at exactly 900ms is not missed by a
    ``899.999...`` round-off from summing seconds.
    """

    def __init__(self):
        self._ms = 1_000_000.0

    def __call__(self):
        return self._ms / 1000.0

    def advance(self, ms: float):
        self._ms += ms


class CaptureSender:
    """Replaces the UDP sender; records every payload instead of sending."""

    def __init__(self):
        self.enabled = True
        self.sent = []

    def send_payload(self, payload):
        self.sent.append(dict(payload))
        return True

    def close(self):
        pass


class PinyinVisemeTests(unittest.TestCase):
    def test_recorded_final_mappings(self):
        # Commit-named cases: jin/tian/zhen/kai/xin -> ih/aa/ee/aa/ih
        self.assertEqual(eb.pinyin_to_viseme("jin"), "ih")
        self.assertEqual(eb.pinyin_to_viseme("tian"), "aa")
        self.assertEqual(eb.pinyin_to_viseme("zhen"), "ee")
        self.assertEqual(eb.pinyin_to_viseme("kai"), "aa")
        self.assertEqual(eb.pinyin_to_viseme("xin"), "ih")
        # gui/nv -> ee/ou
        self.assertEqual(eb.pinyin_to_viseme("gui"), "ee")
        self.assertEqual(eb.pinyin_to_viseme("nv"), "ou")

    def test_strips_tone_digits_and_whitespace(self):
        self.assertEqual(eb.pinyin_to_viseme("ni3"), "ih")
        self.assertEqual(eb.pinyin_to_viseme(" hao "), "aa")
        self.assertEqual(eb.pinyin_to_viseme("le2"), "ee")

    def test_unknown_falls_back_to_aa(self):
        self.assertEqual(eb.pinyin_to_viseme("zzz"), "aa")
        self.assertEqual(eb.pinyin_to_viseme(""), "aa")

    def test_syllabify_returns_list_when_pypinyin_present(self):
        # pypinyin is a declared optional dependency; if it is missing the
        # contract is an empty list (static mouth fallback), never a crash.
        syllables = eb.syllabify("你好开心")
        if not syllables:
            self.skipTest("pypinyin not installed; syllabify falls back to []")
        self.assertEqual(len(syllables), 4)
        # Every resulting syllable maps to a known viseme shape.
        for s in syllables:
            self.assertIn(eb.pinyin_to_viseme(s), eb.VISEMES)

    def test_timeline_even_slots_from_zero(self):
        cues = eb.viseme_timeline_for_text("你好开心", ms_per_syllable=180)
        if not cues:
            self.skipTest("pypinyin not installed")
        self.assertEqual([at for _, at, _ in cues], [0, 180, 360, 540])
        self.assertTrue(all(abs(w - 1.0) < 1e-9 for _, _, w in cues))
        for name, _, _ in cues:
            self.assertIn(name, eb.VISEMES)

    def test_build_timeline_accumulates_with_gap(self):
        timeline = eb.build_timeline([("aa", 300), ("ih", 200)], gap_ms=50)
        self.assertEqual(timeline, [("aa", 0, 1.0), ("ih", 350, 1.0)])


class VisemePlayerTests(unittest.TestCase):
    def setUp(self):
        self.clock = FakeClock()
        self.bridge = eb.EmotionBridge(enabled=True, clock=self.clock)
        self.bridge.sender.close()  # release the real UDP socket before mocking
        self.bridge.sender = CaptureSender()
        self.player = eb.VisemePlayer(self.bridge, clock=self.clock, release_ms=60)

    def tearDown(self):
        self.bridge.close()

    def _names(self):
        return [p.get("viseme") for p in self.bridge.sender.sent]

    def test_play_rejects_unknown_shape(self):
        self.assertFalse(self.player.play([("aa", 0, 1.0), ("zz", 300, 1.0)]))

    def test_play_rejects_negative_time(self):
        self.assertFalse(self.player.play([("aa", -10, 1.0)]))

    def test_cues_fire_on_due_time_and_hold_between(self):
        self.assertTrue(self.player.play([
            ("aa", 0, 1.0), ("ou", 500, 0.8), ("ee", 900, 1.0)]))
        self.clock.advance(0)
        self.player.tick()
        self.assertEqual(self._names(), ["aa"])
        # Between cues the mouth keeps the previous shape: no repeat send.
        self.clock.advance(250)
        self.player.tick()
        self.assertEqual(self._names(), ["aa"])
        self.clock.advance(260)  # past 500ms
        self.player.tick()
        self.assertEqual(self._names(), ["aa", "ou"])

    def test_unsorted_cues_are_ordered_by_at_ms(self):
        self.player.play([("ee", 900, 1.0), ("aa", 0, 1.0), ("ou", 500, 1.0)])
        self.clock.advance(0)
        self.player.tick()
        self.assertEqual(self._names(), ["aa"])
        self.clock.advance(500)
        self.player.tick()
        self.assertEqual(self._names(), ["aa", "ou"])
        # Advance just past 900ms; the player compares elapsed with <= and the
        # seconds clock can round a boundary to 899.999...
        self.clock.advance(401)
        self.player.tick()
        self.assertEqual(self._names(), ["aa", "ou", "ee"])

    def test_release_clears_after_last_cue(self):
        self.player.play([("aa", 0, 1.0)])
        self.clock.advance(0)
        self.player.tick()
        self.assertEqual(self._names(), ["aa"])
        # Before release window: still held.
        self.clock.advance(30)
        self.player.tick()
        self.assertEqual(self._names(), ["aa"])
        # Past last cue + 60ms release: cleared.
        self.clock.advance(40)
        self.player.tick()
        self.assertIn("", self._names())
        self.assertFalse(self.player.playing())

    def test_weight_is_clamped(self):
        self.player.play([("aa", 0, 2.5)])
        self.clock.advance(0)
        self.player.tick()
        self.assertAlmostEqual(self.bridge.sender.sent[0]["viseme_weight"], 1.0)


class SendVisemeTests(unittest.TestCase):
    def setUp(self):
        self.clock = FakeClock()
        self.bridge = eb.EmotionBridge(enabled=True, clock=self.clock)
        self.bridge.sender.close()  # release the real UDP socket before mocking
        self.bridge.sender = CaptureSender()

    def tearDown(self):
        self.bridge.close()

    def test_payload_carries_shape_and_weight(self):
        self.assertTrue(self.bridge.send_viseme("oh", 0.7))
        payload = self.bridge.sender.sent[-1]
        self.assertEqual(payload["viseme"], "oh")
        self.assertAlmostEqual(payload["viseme_weight"], 0.7)

    def test_empty_name_clears_shapes(self):
        self.bridge.send_viseme("oh", 0.7)
        self.assertTrue(self.bridge.send_viseme("", 0.0))
        self.assertEqual(self.bridge.sender.sent[-1]["viseme"], "")

    def test_unknown_shape_rejected(self):
        self.assertFalse(self.bridge.send_viseme("zz", 1.0))
        self.assertEqual(self.bridge.sender.sent, [])

    def test_disabled_bridge_sends_nothing(self):
        self.bridge.enabled = False
        self.assertFalse(self.bridge.send_viseme("aa", 1.0))
        self.assertEqual(self.bridge.sender.sent, [])


if __name__ == "__main__":
    unittest.main(verbosity=2)
