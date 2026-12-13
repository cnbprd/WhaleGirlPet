# -*- coding: utf-8 -*-
"""v3.2 step 2: Python-side emotion signals -> 3D UDP bus.

The 3D renderer only understands a small vocabulary (happy/sad/angry/tired/
curious/neutral). This module keeps the production and arbitration policy in
the Python process so the renderer stays a dumb, local consumer.

Priority:
    P_USER  3  explicit user wording ("笑一个", "别难过")
    P_LLM   2  an emotion tag emitted by the chat model, or a conservative
               fallback read from the final reply text
    P_AUTO  1  the existing EmotionState / expression hint

A higher-priority signal masks lower ones until its TTL expires. When the
current signal changes, a single UDP datagram is sent; lower-priority packets
are not allowed to overwrite an active higher-priority face.
"""
from __future__ import annotations

import json
import os
import re
import socket
import time
from dataclasses import dataclass, field
from typing import Optional

P_USER = 3
P_LLM = 2
P_AUTO = 1

# Wire-level origin. Priority stays internal (P_USER/P_LLM/P_AUTO); the
# `source` field is the stable, cross-stage identifier required by the
# phase-2 tool feedback bus.
SOURCE_USER = "user"
SOURCE_LLM = "llm"
SOURCE_AGENT = "agent"

# v3.4 authored visemes. The engine exposes exactly these five named morph
# targets; a caller sends one shape at a time with an optional weight.
VISEMES = ("aa", "ih", "ou", "ee", "oh")
DEFAULT_PORT = 47832
DEFAULT_HOST = "127.0.0.1"
# v3.2 step 4: renderer-side intensity envelope. Python only sends the
# parameters; the 3D process owns the actual interpolation.
ATTACK_MS = 180
RELEASE_MS = 420

# v3.2 asset bridge: keep the old renderer compatible. The 3D process may
# ignore `card`; the sprite layer can consume it later.
CARD_FOR_EMOTION = {
    "happy": "expression/happy",
    "sad": "expression/sad",
    "angry": "expression/angry",
    "curious": "expression/curious",
    "shy": "expression/shy",
    "tired": "expression/sleepy",
    "neutral": "expression/idle",
}

# These are renderer-side names, not the eight EmotionState dimensions.
RENDER_EMOTIONS = {
    "happy", "joy", "excited", "smile", "laugh",
    "curious", "thinking", "interested",
    "neutral", "calm", "idle",
    "sad", "angry", "tired", "sleepy", "bored",
    # v3.4: surprise is jaw-open + brow lift in the engine, not a smile.
    "surprised", "surprise",
}

# v3.3.2 performance layer. The renderer only understands multipliers; the
# semantic mapping stays here so a new emotion never needs a C++ change.
# Defaults are the old fixed idle feel (1.0 / 0.0).
PERFORMANCE_FOR_EMOTION = {
    "neutral": {"breath_rate": 1.00, "breath_depth": 1.00, "sway_amp": 1.00,
                "head_tilt": 0.00, "spring_stiffness": 1.00, "spring_drag": 1.00},
    "happy":   {"breath_rate": 1.15, "breath_depth": 1.10, "sway_amp": 1.30,
                "head_tilt": 0.00, "spring_stiffness": 0.92, "spring_drag": 0.96},
    "curious": {"breath_rate": 1.10, "breath_depth": 0.85, "sway_amp": 0.70,
                "head_tilt": 0.85, "spring_stiffness": 1.12, "spring_drag": 1.02},
    "sad":     {"breath_rate": 0.72, "breath_depth": 1.25, "sway_amp": 0.55,
                "head_tilt": -0.55, "spring_stiffness": 0.88, "spring_drag": 1.10},
    "angry":   {"breath_rate": 1.25, "breath_depth": 1.15, "sway_amp": 1.05,
                "head_tilt": -0.35, "spring_stiffness": 1.10, "spring_drag": 0.95},
    "tired":   {"breath_rate": 0.65, "breath_depth": 1.15, "sway_amp": 0.45,
                "head_tilt": -0.35, "spring_stiffness": 0.82, "spring_drag": 1.15},
    "shy":     {"breath_rate": 1.05, "breath_depth": 0.85, "sway_amp": 0.75,
                "head_tilt": 0.65, "spring_stiffness": 1.05, "spring_drag": 1.05},
    "surprised": {"breath_rate": 1.35, "breath_depth": 1.10, "sway_amp": 0.60,
                  "head_tilt": 0.25, "spring_stiffness": 1.20, "spring_drag": 0.92},
    "surprise":  {"breath_rate": 1.35, "breath_depth": 1.10, "sway_amp": 0.60,
                  "head_tilt": 0.25, "spring_stiffness": 1.20, "spring_drag": 0.92},
}

_PERF_ALIAS = {
    "joy": "happy", "excited": "happy", "smile": "happy", "laugh": "happy",
    "thinking": "curious", "interested": "curious",
    "calm": "neutral", "idle": "neutral",
    "sleepy": "tired", "bored": "tired",
}


def performance_for(emotion: str, intensity: float = 1.0,
                    speaking: bool = False) -> dict:
    """Map a renderer emotion to continuous body multipliers.

    The engine clamps every value again. Intensity scales the deviation from
    neutral, so a 0.2 "curious" is a small head tilt, not the full pose.
    """
    intensity = max(0.0, min(1.0, float(intensity)))
    if intensity <= 0.01:
        return dict(PERFORMANCE_FOR_EMOTION["neutral"])
    name = _PERF_ALIAS.get((emotion or "").strip().lower(), (emotion or "").strip().lower())
    preset = dict(PERFORMANCE_FOR_EMOTION.get(name, PERFORMANCE_FOR_EMOTION["neutral"]))
    weight = 0.55 + 0.45 * intensity
    for key in ("breath_rate", "breath_depth", "sway_amp",
                "spring_stiffness", "spring_drag"):
        preset[key] = 1.0 + (preset[key] - 1.0) * weight
    preset["head_tilt"] *= weight
    if speaking:
        # Speech already adds mouth motion; keep the torso from over-acting.
        preset["breath_rate"] *= 0.95
        preset["breath_depth"] = min(1.4, preset["breath_depth"] * 0.95)
    return {key: round(float(value), 3) for key, value in preset.items()}


TAG_RE = re.compile(
    r"\[\[\s*emo(?:tion)?\s*:\s*([a-zA-Z_]+)\s*(?::\s*([0-9]*\.?[0-9]+))?\s*\]\]",
    re.I,
)


@dataclass
class Signal:
    emotion: str
    intensity: float
    source: str
    priority: int
    ttl: float
    expires_at: float = field(default=0.0)
    # Optional 2D card. Empty means emotion-only; the renderer must not
    # require this field.
    card: str = ""
    card_ttl_ms: int = 1800
    # v3.3 coarse mouth: true only while TTS audio is actually playing. The
    # renderer may use this to flap between the neutral and smile atlas frames.
    speaking: bool = False
    # v3.3 optional speech envelope level 0..1. It lets the renderer scale
    # the mouth flap with actual TTS loudness instead of using a fixed pulse.
    level: float = 0.0


class Arbiter:
    """Small deterministic priority arbiter; no threads, no external deps."""

    def __init__(self, clock=time.monotonic):
        self._clock = clock
        self._signals: list[Signal] = []

    def clear(self):
        self._signals.clear()

    def submit(self, emotion: str, intensity: float, source: str,
               priority: int, ttl: float, speaking: bool = False,
               level: float = 0.0) -> Optional[Signal]:
        emotion = (emotion or "").strip().lower()
        if emotion not in RENDER_EMOTIONS:
            return None
        intensity = max(0.0, min(1.0, float(intensity)))
        level = max(0.0, min(1.0, float(level)))
        now = self._clock()
        self._signals = [s for s in self._signals if s.expires_at > now]
        signal = Signal(emotion, intensity, source, priority, max(0.05, ttl),
                        now + max(0.05, ttl), speaking=bool(speaking),
                        level=level)
        # Same source: newer wins. Different source: keep both until expiry.
        self._signals = [s for s in self._signals if s.source != source]
        self._signals.append(signal)
        return signal

    def current(self) -> Optional[Signal]:
        now = self._clock()
        self._signals = [s for s in self._signals if s.expires_at > now]
        if not self._signals:
            return None
        # Highest priority wins; among equals, the newest submission wins.
        return max(self._signals, key=lambda s: (s.priority, s.expires_at))


def payload_for(signal: Signal, form: str = "") -> dict:
    """Wire payload shared by the real sender and tests."""
    payload = {
        "emotion": signal.emotion,
        "intensity": round(signal.intensity, 3),
        "source": signal.source,
        "curve": {"attack_ms": ATTACK_MS, "release_ms": RELEASE_MS},
    }
    if form in ("adult", "chibi"):
        payload["form"] = form
    if signal.card:
        payload["card"] = signal.card
        payload["card_ttl_ms"] = int(signal.card_ttl_ms)
    if signal.speaking:
        payload["speaking"] = True
        payload["level"] = round(max(0.0, min(1.0, signal.level)), 3)
    # v3.3.2: optional body-performance multipliers. Old renderers ignore this
    # unknown object; the current engine uses it for breath/sway/tilt/spring.
    payload["performance"] = performance_for(
        signal.emotion, signal.intensity, signal.speaking)
    return payload


class UdpSender:
    """Best-effort localhost sender. A missing 3D process costs one sendto."""

    def __init__(self, host: str = DEFAULT_HOST, port: int = DEFAULT_PORT,
                 enabled: Optional[bool] = None):
        if enabled is None:
            enabled = os.environ.get("WHALE3D_EMOTION_BRIDGE", "1").lower() not in (
                "0", "false", "no", "off")
        self.host = host
        self.port = int(port)
        self.enabled = bool(enabled)
        self._sock: Optional[socket.socket] = None
        if self.enabled:
            try:
                self._sock = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
            except OSError:
                self.enabled = False
                self._sock = None

    def send_payload(self, payload: dict) -> bool:
        if not self.enabled or self._sock is None:
            return False
        data = json.dumps(payload, ensure_ascii=False,
                          separators=(",", ":")).encode("utf-8")
        try:
            self._sock.sendto(data, (self.host, self.port))
            return True
        except OSError:
            return False

    def send(self, signal: Signal, form: str = "") -> bool:
        return self.send_payload(payload_for(signal, form))

    def close(self):
        if self._sock is not None:
            try:
                self._sock.close()
            except OSError:
                pass
            self._sock = None


def parse_tag(text: str) -> Optional[tuple[str, float]]:
    """Read the optional [[emo:happy:0.7]] marker emitted by the model."""
    m = TAG_RE.search(text or "")
    if not m:
        return None
    emotion = m.group(1).lower()
    if emotion not in RENDER_EMOTIONS:
        return None
    try:
        intensity = float(m.group(2)) if m.group(2) else 0.7
    except ValueError:
        intensity = 0.7
    return emotion, max(0.0, min(1.0, intensity))


def strip_tag(text: str) -> str:
    """Remove the hidden marker before the reply reaches bubble/TTS."""
    return TAG_RE.sub("", text or "").strip()


# Conservative keyword fallback. It is only P_LLM-level evidence, never used
# to override an explicit user request.
_LLM_CUES = (
    ("happy", ("开心", "高兴", "笑", "喜欢", "太棒", "好棒", "哈哈", "嘿嘿", "亲亲", "抱抱")),
    ("sad", ("难过", "伤心", "失落", "委屈", "想哭", "唉")),
    ("angry", ("生气", "气死", "讨厌", "烦", "哼", "坏蛋")),
    ("tired", ("累", "困", "没力气", "想睡")),
    ("curious", ("好奇", "想知道", "为什么", "看看")),
)


def infer_from_text(text: str) -> Optional[tuple[str, float]]:
    t = str(text or "")
    for emotion, cues in _LLM_CUES:
        if any(cue in t for cue in cues):
            return emotion, 0.65
    return None


# Explicit user wording gets P_USER. Keep this small and predictable: it is a
# command layer, not a general sentiment classifier.
_USER_CUES = (
    ("happy", 0.90, ("笑一个", "笑一下", "开心点", "开心一点", "高兴点", "高兴一点",
                     "别难过", "乐一个")),
    ("sad", 0.80, ("难过", "伤心", "失落", "委屈", "想哭")),
    ("angry", 0.80, ("生气", "气死", "哼", "讨厌")),
    ("tired", 0.75, ("好累", "困了", "没力气", "想睡")),
    ("neutral", 0.00, ("别笑", "正常点", "冷静点", "严肃点")),
)


def infer_user(text: str) -> Optional[tuple[str, float]]:
    t = str(text or "")
    for emotion, intensity, cues in _USER_CUES:
        if any(cue in t for cue in cues):
            return emotion, intensity
    return None


# State hint -> renderer vocabulary. This is the P_AUTO layer.
_AUTO_MAP = {
    "happy": "happy",
    "angry": "angry",
    "sad": "sad",
    "sleepy": "tired",
    "bored": "bored",
    "curious": "curious",
    "shy": "shy",
    "sleep": "tired",
    "idle": "neutral",
}
_NEGATIVE_EMOTIONS = {"sad", "angry", "tired", "sleepy", "bored"}


_PINYIN_INITIALS = (
    "zh", "ch", "sh", "b", "p", "m", "f", "d", "t", "n", "l", "g", "k",
    "h", "j", "q", "x", "r", "z", "c", "s", "y", "w",
)

# Coarse but honest: these are finals, not phonemes. A syllable is one mouth
# shape here, so "jin" and "jing" look the same; real coarticulation would
# need forced alignment, which edge-tts does not give us for Chinese.
_FINAL_TO_VISEME = {
    "a": "aa", "ia": "aa", "ua": "aa", "ai": "aa", "uai": "aa",
    "an": "aa", "ian": "aa", "uan": "aa", "ao": "aa", "iao": "aa",
    "ang": "aa", "iang": "aa", "uang": "aa",
    "o": "oh", "uo": "oh", "ou": "oh", "iu": "oh", "ong": "oh",
    "iong": "oh",
    "e": "ee", "er": "ee", "ei": "ee", "ui": "ee", "en": "ee",
    "un": "ee", "eng": "ee",
    "i": "ih", "in": "ih", "ing": "ih",
    "u": "ou", "v": "ou", "ve": "ou", "vn": "ou", "ue": "ou",
}


def pinyin_to_viseme(syllable: str) -> str:
    """One pinyin syllable (tone digits allowed) -> one of the five shapes."""
    raw = "".join(ch for ch in str(syllable or "").lower()
                   if not ch.isdigit() and ch.strip())
    for initial in _PINYIN_INITIALS:
        if raw.startswith(initial):
            raw = raw[len(initial):]
            break
    # "yi"/"wu"/"yu" keep a medial that the initial strip ate.
    for final in sorted(_FINAL_TO_VISEME, key=len, reverse=True):
        if raw == final:
            return _FINAL_TO_VISEME[final]
    for final in sorted(_FINAL_TO_VISEME, key=len, reverse=True):
        if raw.endswith(final):
            return _FINAL_TO_VISEME[final]
    return "aa"


def syllabify(text: str) -> list[str]:
    """Chinese text -> tone-marked pinyin syllables; empty when pypinyin is
    missing, so callers can fall back to a static mouth instead of guessing."""
    try:
        from pypinyin import lazy_pinyin, Style
    except ImportError:
        return []
    return lazy_pinyin(str(text or ""), style=Style.TONE3, errors="ignore")


def viseme_timeline_for_text(text: str, ms_per_syllable: int = 180,
                             leading_ms: int = 0) -> list[tuple[str, int, float]]:
    """Text -> per-syllable cues at an even pace.

    This is a look-ahead approximation, not alignment: every syllable gets
    ``ms_per_syllable``. It is useful for previews and for a TTS path that
    cannot report timings; a real aligner should replace the durations.
    """
    syllables = syllabify(text)
    cues = []
    at = max(0, int(leading_ms))
    step = max(40, int(ms_per_syllable))
    for syllable in syllables:
        cues.append((pinyin_to_viseme(syllable), at, 1.0))
        at += step
    return cues


class VisemePlayer:
    """Turn a phoneme timeline into timed ``send_viseme`` calls.

    The engine holds one shape and has no timer, so the sequence belongs here.
    A cue is ``(viseme_name, at_ms, weight)``; ``tick()`` is cheap and meant to
    be called from the existing UI timer, not from a thread. Between cues the
    mouth keeps the previous shape (that is what a coarticulated mouth looks
    like); after the last cue plus ``release_ms`` it clears.

    This is a playback clock, not a phonemizer: callers supply the timeline,
    typically from a TTS alignment.
    """

    def __init__(self, bridge, clock=time.monotonic, release_ms: int = 60):
        self.bridge = bridge
        self._clock = clock
        self.release_ms = max(0, int(release_ms))
        self._cues: list[tuple[str, int, float]] = []
        self._index = 0
        self._started = 0.0
        self._ended = 0.0
        self._playing = False
        self._last_sent = ""

    def play(self, cues, weight: float = 1.0) -> bool:
        """Start a timeline. Cues must be ordered by ``at_ms``; the last wins
        if two share a time. An unknown name poisons the whole call."""
        ordered = sorted(((str(name).lower(), int(at), float(w))
                          for name, at, w in cues),
                         key=lambda cue: cue[1])
        if any(name not in VISEMES for name, _, _ in ordered):
            return False
        if any(at < 0 for _, at, _ in ordered):
            return False
        self._cues = [(name, at, max(0.0, min(1.0, w * weight)))
                      for name, at, w in ordered]
        self._index = 0
        self._started = self._clock()
        self._ended = self._started + (
            (self._cues[-1][1] / 1000.0) if self._cues else 0.0)
        self._playing = True
        self._last_sent = ""
        return True

    def stop(self, clear: bool = True):
        self._playing = False
        self._cues = []
        self._index = 0
        if clear:
            self.bridge.send_viseme("", 0.0)
        self._last_sent = ""

    def playing(self) -> bool:
        return self._playing

    def tick(self) -> str:
        """Apply every cue that is due; returns the shape now held."""
        if not self._playing:
            return self._last_sent
        now = self._clock()
        elapsed_ms = (now - self._started) * 1000.0
        while self._index < len(self._cues) and                 self._cues[self._index][1] <= elapsed_ms:
            name, _, weight = self._cues[self._index]
            if name != self._last_sent:
                self.bridge.send_viseme(name, weight)
                self._last_sent = name
            self._index += 1
        if self._index >= len(self._cues) and                 (now - self._ended) * 1000.0 > self.release_ms:
            if self._last_sent:
                self.bridge.send_viseme("", 0.0)
                self._last_sent = ""
            self._playing = False
        return self._last_sent


def build_timeline(phonemes, gap_ms: int = 0) -> list[tuple[str, int, float]]:
    """``[(name, duration_ms)]`` -> ``[(name, at_ms, weight)]``.

    ``gap_ms`` inserts silence-slot spacing between cues; the default 0 is a
    continuous mouth. Weight is always 1.0 here: intensity belongs to the
    caller, ``VisemePlayer.play(weight=...)`` scales it.
    """
    timeline = []
    at = 0
    for name, duration in phonemes:
        timeline.append((str(name).lower(), int(at), 1.0))
        at += max(1, int(duration)) + max(0, int(gap_ms))
    return timeline


class EmotionBridge:
    """Connects the existing EmotionState and chat pipeline to the 3D bus."""

    def __init__(self, enabled: Optional[bool] = None, port: Optional[int] = None,
                 clock=time.monotonic):
        if enabled is None:
            enabled = os.environ.get("WHALE3D_EMOTION_BRIDGE", "1").lower() not in (
                "0", "false", "no", "off")
        self.enabled = bool(enabled)
        self._clock = clock
        self.arbiter = Arbiter(clock=clock)
        self.sender = UdpSender(port=port or int(os.environ.get("WHALE3D_EMOTION_PORT", DEFAULT_PORT)),
                                enabled=self.enabled)
        self.last_emitted: Optional[Signal] = None
        self.last_llm: Optional[Signal] = None
        self.card_hold_until = 0.0
        # Empty means "do not include form"; the renderer keeps its current
        # body. "adult" / "chibi" is an explicit dual-form request.
        self.form = ""

    def close(self):
        self.sender.close()

    def hold_cards(self, seconds: float):
        """Suppress auto emotion cards while a user/action card owns the layer."""
        self.card_hold_until = max(
            self.card_hold_until,
            self._clock() + max(0.0, min(10.0, float(seconds))),
        )

    def set_form(self, form: str) -> bool:
        """Switch the 3D body without waiting for the next emotion change.

        The engine ignores form when it was launched without a second body.
        This is intentionally best-effort, like every other bridge send.
        """
        form = str(form or "").strip().lower()
        if form not in ("adult", "chibi"):
            return False
        self.form = form
        base = self.arbiter.current()
        if base is None:
            # No live emotion: send a neutral frame at zero intensity so the
            # switch does not invent a mood or reset the body's performance.
            base = Signal("neutral", 0.0, SOURCE_LLM, P_LLM, 4.0,
                          self._clock() + 4.0)
        return self.sender.send_payload(payload_for(base, self.form))

    def _submit_and_emit(self, emotion: str, intensity: float, source: str,
                         priority: int, ttl: float,
                         speaking: bool = False,
                         level: float = 0.0) -> Optional[Signal]:
        if not self.enabled:
            return None
        before = self.arbiter.current()
        submitted = self.arbiter.submit(emotion, intensity, source, priority, ttl,
                                        speaking=speaking, level=level)
        if submitted is None:
            return None
        after = self.arbiter.current()
        if after is None:
            return None
        changed = (before is None or before.source != after.source or
                   before.emotion != after.emotion or
                   before.speaking != after.speaking or
                   abs(before.level - after.level) >= 0.04 or
                   abs(before.intensity - after.intensity) >= 0.05)
        if changed:
            if not after.card and self._clock() >= self.card_hold_until:
                after.card = CARD_FOR_EMOTION.get(after.emotion, "")
            self.sender.send(after, self.form)
            self.last_emitted = after
        return after

    def user_text(self, text: str) -> Optional[Signal]:
        """Explicit user wording -> P_USER, 8 s."""
        found = infer_user(text)
        if found is None:
            return None
        return self._submit_and_emit(found[0], found[1], SOURCE_USER, P_USER, 8.0)

    def llm_reply(self, text: str) -> Optional[Signal]:
        """Model tag first; fallback to reply text -> P_LLM, 4 s."""
        found = parse_tag(text)
        if found is None:
            found = infer_from_text(text)
        if found is None:
            return None
        signal = self._submit_and_emit(found[0], found[1], SOURCE_LLM, P_LLM, 4.0)
        if signal is not None:
            self.last_llm = signal
        return signal

    def tts_active(self, active: bool) -> Optional[Signal]:
        """Keep the reply emotion alive while TTS is actually speaking.

        The normal P_LLM TTL is 4 s; a spoken reply can easily be longer. The
        audio layer calls this on real playback start/stop, so the face does
        not fall back to P_AUTO halfway through a sentence. This is a TTL
        extension, not a new priority level.
        """
        if not self.enabled:
            return None
        base = self.last_llm or Signal("neutral", 0.35, SOURCE_LLM, P_LLM, 4.0)
        ttl = 30.0 if active else 4.0
        return self._submit_and_emit(
            base.emotion, base.intensity, SOURCE_LLM, P_LLM, ttl,
            speaking=active, level=(0.55 if active else 0.0))

    def send_viseme(self, viseme: str, weight: float = 1.0) -> bool:
        """Push one authored mouth shape without touching the emotion arbiter.

        This is deliberately outside arbitration: a phoneme has no priority and
        no TTL, it is simply the mouth state the caller wants now. Sending an
        empty name clears the five vowel shapes. Returns whether the datagram
        left the process; a missing renderer is not an error.
        """
        if not self.enabled:
            return False
        name = str(viseme or "").strip().lower()
        if name and name not in VISEMES:
            return False
        base = self.arbiter.current()
        if base is None:
            base = Signal("neutral", 0.0, SOURCE_LLM, P_LLM, 4.0,
                          self._clock() + 4.0)
        payload = payload_for(base, self.form)
        payload["viseme"] = name
        payload["viseme_weight"] = round(
            max(0.0, min(1.0, float(weight))), 3)
        return self.sender.send_payload(payload)

    def tts_level(self, level: float) -> Optional[Signal]:
        """Push the current TTS envelope level while speech is active.

        Called by the controller's low-rate timer (about 20 Hz). Every call
        refreshes the P_LLM TTL, so a long sentence does not lose its face;
        only meaningful level changes cause a UDP packet (see
        ``_submit_and_emit``).
        """
        if not self.enabled:
            return None
        base = self.last_llm or Signal("neutral", 0.35, SOURCE_LLM, P_LLM, 4.0)
        return self._submit_and_emit(
            base.emotion, base.intensity, SOURCE_LLM, P_LLM, 30.0,
            speaking=True, level=max(0.0, min(1.0, float(level))))


    def auto_state(self, emotion_state) -> Optional[Signal]:
        """Existing expression hint -> P_AUTO, 12 s."""
        if emotion_state is None:
            return None
        try:
            hint = emotion_state.expression_hint()
            mood = float(emotion_state.mood_score())
        except Exception:  # noqa: BLE001
            return None
        emotion = _AUTO_MAP.get(hint)
        if emotion is None:
            return None
        intensity = max(0.15, min(0.85, 0.25 + mood / 100.0 * 0.5))
        # A 0.28 negative mix over the smile base still reads as a smile in the
        # 3D atlas, so mood-driven sadness/anger needs a visible floor. This is
        # a presentation floor, not a claim that the emotion is stronger.
        if emotion in _NEGATIVE_EMOTIONS:
            intensity = max(0.55, intensity)
        return self._submit_and_emit(emotion, intensity, SOURCE_AGENT, P_AUTO, 12.0)
