# -*- coding: utf-8 -*-
"""Pet AI v0 probe: local model chat -> emotion tag -> existing UDP 47832 bus.

This is a probe, not a second AI pipeline:
  - the production app already has local_llm.py / emotion_bridge.py / tts.py;
  - this script verifies the missing end-to-end link without touching engine code;
  - it defaults to dry-run and a private 47833 port, so a live 3D soak on 47832
    is never disturbed.

The default endpoint is the app's dafeiyu/llama.cpp OpenAI-compatible server on
8085. Ollama also works with:
  --endpoint http://127.0.0.1:11434/api/chat --model qwen3.5:4b

Examples:
  python tools/pet_ai_probe.py --text "今天有点累"
  python tools/pet_ai_probe.py --text "今天有点累" --send
  python tools/pet_ai_probe.py --check
"""
from __future__ import annotations

import argparse
import json
import sys
import time
import urllib.error
import urllib.request
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "app"))

import emotion_bridge as eb  # noqa: E402

FALLBACK = (
    ("tired", ("累", "困", "sleep", "tired", "exhaust")),
    ("sad", ("难过", "伤心", "sad", "upset", "lonely")),
    ("angry", ("生气", "气死", "angry", "annoy")),
    ("curious", ("好奇", "为什么", "curious", "wonder")),
    ("happy", ("开心", "高兴", "happy", "glad", "喜欢")),
)


def chat(endpoint: str, model: str, text: str, timeout: float) -> tuple[str, float]:
    system = (
        "你是桌面宠物鲸鱼娘。用一句自然中文回答，不超过40字。"
        "句末必须附一个情绪标签，格式严格为 [[emo:emotion:intensity]]，"
        "emotion 只能是 happy/sad/angry/tired/curious/neutral，"
        "intensity 是 0 到 1 的小数。不要输出别的格式。"
    )
    is_openai = "/v1/chat/completions" in endpoint
    payload = {
        "model": model,
        "stream": False,
        "messages": [
            {"role": "system", "content": system},
            {"role": "user", "content": text},
        ],
    }
    if is_openai:
        payload["temperature"] = 0.2
        payload["max_tokens"] = 80
        # Qwen3.5 defaults to a long reasoning trace; the pet needs the spoken
        # sentence, not the trace. llama.cpp reads this chat-template switch.
        payload["chat_template_kwargs"] = {"enable_thinking": False}
    else:
        payload["options"] = {"temperature": 0.2}
    data = json.dumps(payload, ensure_ascii=False).encode("utf-8")
    req = urllib.request.Request(
        endpoint, data=data, headers={"Content-Type": "application/json"})
    t0 = time.perf_counter()
    with urllib.request.urlopen(req, timeout=timeout) as resp:
        body = resp.read().decode("utf-8", "replace")
    elapsed = (time.perf_counter() - t0) * 1000.0
    obj = json.loads(body)
    if is_openai:
        content = ((obj.get("choices") or [{}])[0].get("message") or {}).get("content") or ""
    else:
        content = (obj.get("message") or {}).get("content") or obj.get("response") or ""
    return str(content).strip(), elapsed


def fallback_emotion(text: str) -> tuple[str, float]:
    low = text.lower()
    for emotion, words in FALLBACK:
        if any(w in low for w in words):
            return emotion, 0.55
    return "neutral", 0.3


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--text", default="今天有点累")
    ap.add_argument("--model", default="qwen35-4b-Q4_K_M.gguf")
    ap.add_argument("--endpoint", default="http://127.0.0.1:8085/v1/chat/completions")
    ap.add_argument("--timeout", type=float, default=60.0)
    ap.add_argument("--emotion-port", type=int, default=47833)
    ap.add_argument("--send", action="store_true",
                    help="actually send the emotion packet (default: dry-run)")
    ap.add_argument("--check", action="store_true",
                    help="only check that the UDP port and Ollama endpoint parse")
    ap.add_argument("--json", action="store_true")
    args = ap.parse_args()

    if args.check:
        print(json.dumps({
            "endpoint": args.endpoint,
            "model": args.model,
            "emotion_port": args.emotion_port,
            "emotion_module": str(Path(eb.__file__).name),
        }, ensure_ascii=False))
        return 0

    try:
        reply, latency = chat(args.endpoint, args.model, args.text, args.timeout)
    except (urllib.error.URLError, TimeoutError, OSError, json.JSONDecodeError) as exc:
        print(f"local model failed: {type(exc).__name__}: {exc}", file=sys.stderr)
        return 2

    tag = eb.parse_tag(reply)
    if tag is None:
        emotion, intensity = fallback_emotion(reply or args.text)
    else:
        emotion, intensity = tag
    clean = eb.strip_tag(reply)
    # The renderer vocabulary is the source of truth; an unknown model label
    # falls back to neutral instead of being sent as-is.
    if emotion not in eb.RENDER_EMOTIONS:
        emotion, intensity = "neutral", 0.3
    signal = eb.Signal(emotion, intensity, "llm", eb.P_LLM, 4.0,
                       time.monotonic() + 4.0)
    payload = eb.payload_for(signal)

    sent = False
    if args.send:
        bridge = eb.EmotionBridge(enabled=True, port=args.emotion_port)
        try:
            sent = bridge.llm_reply(reply) is not None
        finally:
            bridge.close()

    out = {
        "model": args.model,
        "latency_ms": round(latency, 1),
        "reply": reply,
        "clean": clean,
        "emotion": emotion,
        "intensity": round(float(intensity), 3),
        "sent": sent,
        "port": args.emotion_port,
        "payload": payload,
    }
    if args.json:
        print(json.dumps(out, ensure_ascii=False))
    else:
        print(f"model={args.model} latency={latency:.0f}ms")
        print(f"reply={reply}")
        print(f"emotion={emotion} intensity={intensity:.2f} sent={sent} "
              f"port={args.emotion_port}")
        print("payload=" + json.dumps(payload, ensure_ascii=False))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
