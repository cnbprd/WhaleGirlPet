# -*- coding: utf-8 -*-
"""One-shot voice loop probe: WAV -> faster-whisper -> local LLM -> SAPI WAV.

This is the measurable end-to-end path the pet app uses:
  ASR text -> chat reply -> [[emo]] tag -> local TTS WAV (and optional UDP
  emotion packet via the existing 47833-safe bridge).

It does not touch the production chat pipeline or the 3D engine.
"""
from __future__ import annotations

import argparse
import json
import sys
import time
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "app"))
sys.path.insert(0, str(ROOT / "tools"))

import asr_whisper  # noqa: E402
import emotion_bridge as eb  # noqa: E402
import local_tts  # noqa: E402
from pet_ai_probe import chat, fallback_emotion  # noqa: E402


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--wav", required=True)
    ap.add_argument("--model", default="qwen35-4b-Q4_K_M.gguf")
    ap.add_argument("--endpoint", default="http://127.0.0.1:8085/v1/chat/completions")
    ap.add_argument("--timeout", type=float, default=120.0)
    ap.add_argument("--out", default=str(ROOT / "build" / "pet_voice_reply.wav"))
    ap.add_argument("--send", action="store_true")
    ap.add_argument("--emotion-port", type=int, default=47833)
    ap.add_argument("--json", action="store_true")
    args = ap.parse_args()

    t0 = time.perf_counter()
    asr = asr_whisper.recognize(wav_path=args.wav, timeout_s=args.timeout)
    if not asr.get("ok") or not asr.get("text"):
        print(json.dumps({"stage": "asr", "result": asr}, ensure_ascii=False))
        return 2
    text = str(asr["text"]).strip()

    try:
        reply, chat_ms = chat(args.endpoint, args.model, text, args.timeout)
    except Exception as exc:  # noqa: BLE001
        print(json.dumps({"stage": "llm", "error": f"{type(exc).__name__}: {exc}",
                          "text": text}, ensure_ascii=False))
        return 3

    tag = eb.parse_tag(reply)
    if tag is None:
        emotion, intensity = fallback_emotion(reply or text)
    else:
        emotion, intensity = tag
    if emotion not in eb.RENDER_EMOTIONS:
        emotion, intensity = "neutral", 0.3
    clean = eb.strip_tag(reply).strip() or reply.strip()

    tts_ms = 0.0
    out = ""
    if clean:
        t1 = time.perf_counter()
        out = local_tts.synthesize(clean, args.out, 0)
        tts_ms = (time.perf_counter() - t1) * 1000.0

    sent = False
    if args.send:
        bridge = eb.EmotionBridge(enabled=True, port=args.emotion_port)
        try:
            sent = bridge.llm_reply(reply) is not None
        finally:
            bridge.close()

    result = {
        "asr_text": text,
        "asr_conf": asr.get("conf"),
        "asr_ms": asr.get("elapsed_ms"),
        "chat_ms": round(chat_ms, 1),
        "reply": reply,
        "clean": clean,
        "emotion": emotion,
        "intensity": round(float(intensity), 3),
        "tts_ms": round(tts_ms, 1),
        "tts_out": out,
        "tts_bytes": Path(out).stat().st_size if out else 0,
        "sent": sent,
        "total_ms": round((time.perf_counter() - t0) * 1000.0, 1),
    }
    print(json.dumps(result, ensure_ascii=False) if args.json else
          "\n".join(f"{k}={v}" for k, v in result.items()))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
