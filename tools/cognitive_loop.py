# -*- coding: utf-8 -*-
"""大肥鱼认知闭环 v0：麦克风 -> faster-whisper -> Ollama -> edge-tts -> UDP。

用法：
  # 纯文本，跳过麦克风（先验证 LLM/TTS/口型链路）
  .venv\\Scripts\\python.exe tools\\cognitive_loop.py --text "你觉得今天天气怎么样"

  # 真实麦克风，一轮
  .venv\\Scripts\\python.exe tools\\cognitive_loop.py --listen

  # 连续对话
  .venv\\Scripts\\python.exe tools\\cognitive_loop.py --listen --loop
"""
from __future__ import annotations

import argparse
import json
import os
import re
import socket
import sys
import threading
import time
import wave

import numpy as np

REPO = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(REPO, "app"))

UDP_HOST = "127.0.0.1"
UDP_PORT = 47832
SAMPLE_RATE = 16000
BLOCK = 0.05

# 本机不走 Ollama：三套权重已灌进 WhaleGirlPetApp\workspace，优先从那里直连。
APP_MODEL = r"F:\WhaleGirlPetApp\workspace\qwen3.5\4b\qwen3.5-4b.gguf"
APP_MODEL_OLD = r"F:\WhaleGirlPetApp\models\qwen3.5-4b.gguf"
FALLBACK_MODEL = r"F:\WhaleGirlPet\runtime\models\qwen35-4b-Q4_K_M.gguf"
LLM_MODEL = os.environ.get("WHALE_LLM_MODEL", "").strip()
if not LLM_MODEL:
    for _cand in (APP_MODEL, APP_MODEL_OLD, FALLBACK_MODEL):
        if os.path.exists(_cand):
            LLM_MODEL = _cand
            break
TTS_VOICE = os.environ.get("WHALE_TTS_VOICE", "zh-CN-XiaoxiaoNeural")
ASR_MODEL = (os.environ.get("WHALE_ASR_MODEL", "base").strip() or "base")

EMOTIONS = {"happy", "sad", "angry", "curious", "shy", "tired", "neutral",
            "surprised", "surprise"}

SYSTEM_PROMPT = """你是桌面宠物大肥鱼（鲸鱼娘）。回复短、口语化、黏人，不超过30字。
只输出JSON：{"reply":"...","emotion":"happy|sad|angry|curious|shy|tired|neutral|surprised","intensity":0.0-1.0}"""


def log(*a):
    print(time.strftime("[%H:%M:%S]"), *a, flush=True)


# ---------------------------------------------------------------- UDP
class Bus:
    def __init__(self, port: int = UDP_PORT):
        self.port = port
        self.sock = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)

    def send(self, payload: dict):
        self.sock.sendto(json.dumps(payload, ensure_ascii=False).encode("utf-8"),
                         (UDP_HOST, self.port))

    def emotion(self, emotion: str, intensity: float = 0.9, speaking: bool = False,
                level: float = 0.0):
        payload = {
            "emotion": emotion,
            "intensity": round(max(0.0, min(1.0, intensity)), 3),
            "source": "user",
            "curve": {"attack_ms": 160, "release_ms": 480},
        }
        if speaking:
            payload["speaking"] = True
            payload["level"] = round(max(0.0, min(1.0, level)), 3)
        self.send(payload)

    def level(self, level: float, emotion: str = "neutral", intensity: float = 0.6):
        self.send({
            "emotion": emotion,
            "intensity": round(max(0.0, min(1.0, intensity)), 3),
            "source": "user",
            "speaking": True,
            "level": round(max(0.0, min(1.0, level)), 3),
        })

    def stop_speaking(self, emotion: str = "neutral", intensity: float = 0.4):
        self.send({"emotion": emotion, "intensity": intensity,
                   "source": "user", "speaking": False, "level": 0.0})


# ---------------------------------------------------------------- ASR
class _UtteranceGate:
    """自适应能量 VAD：先量 0.35 秒底噪，再用相对门限收尾。

    固定阈值在 USB 声卡上很容易被底噪顶住，导致一直录到 max_seconds。
    这里沿用主应用 app/asr_whisper.py 的思路：门限 = 底噪中位数 × 倍数，
    并用 speech_peak 的相对跌幅判断说完，避免“录满 12 秒”。
    """

    CALIBRATION_SECONDS = 0.35
    PRE_ROLL_BLOCKS = 5  # 0.25 s
    MAX_GATE = 0.10  # 防止开口即说话时把门限抬到语音峰值以上

    def __init__(self, max_seconds: float = 8.0, silence_seconds: float = 0.9,
                 base_threshold: float = 0.008):
        self.max_seconds = max(0.8, float(max_seconds))
        self.silence_seconds = max(0.3, float(silence_seconds))
        self.base_threshold = max(0.002, float(base_threshold))
        self.threshold = self.base_threshold
        self.noise: list[float] = []
        self.speaking = False
        self.speech_start = -1
        self.last_voice = 0.0
        self.speech_peak = 0.0
        self.done = False
        self.reason = "ok"

    def push(self, rms: float, now: float, index: int) -> str:
        if self.done:
            return "done"
        if now >= self.max_seconds:
            self.done = True
            self.reason = "timeout" if self.speaking else "no_speech"
            return "done"

        if not self.speaking:
            # 开头先量底噪；这段里的语音块仍保留在 q 里，后面会按 pre-roll 截取。
            if now < self.CALIBRATION_SECONDS and len(self.noise) < 7:
                self.noise.append(rms)
                if len(self.noise) >= 4:
                    floor = float(np.median(self.noise))
                    self.threshold = max(self.base_threshold,
                                         min(floor * 2.5, floor + 0.03,
                                             self.MAX_GATE))
                return "wait"
            if rms > self.threshold:
                self.speaking = True
                self.speech_start = index
                self.last_voice = now
                self.speech_peak = rms
                return "start"
            return "wait"

        self.speech_peak = max(self.speech_peak, rms)
        # 相对跌幅收尾：热麦克风的底噪可能高于 threshold*0.7。
        quiet_gate = max(0.006, self.threshold * 0.50, self.speech_peak * 0.28)
        if rms > quiet_gate:
            self.last_voice = now
        elif now - self.last_voice >= self.silence_seconds:
            self.done = True
            self.reason = "ok"
            return "end"
        return "speech"


def record_utterance(max_seconds: float = 8.0, silence_seconds: float = 0.9,
                     threshold: float | None = None) -> np.ndarray:
    import sounddevice as sd

    base = float(threshold) if threshold is not None else 0.008
    try:
        base = max(0.002, float(os.environ.get("WHALE_LOOP_RMS", base)))
    except ValueError:
        pass
    try:
        max_seconds = float(os.environ.get("WHALE_LOOP_MAX_SECONDS", max_seconds))
    except ValueError:
        pass
    try:
        silence_seconds = float(os.environ.get("WHALE_LOOP_END_SILENCE", silence_seconds))
    except ValueError:
        pass

    log("等麦克风（说话即开始录音，最多 %.0f 秒）…" % max_seconds)
    q: list[np.ndarray] = []
    gate = _UtteranceGate(max_seconds, silence_seconds, base)
    started = time.monotonic()
    with sd.InputStream(samplerate=SAMPLE_RATE, channels=1, dtype="int16",
                        blocksize=int(SAMPLE_RATE * BLOCK)) as stream:
        while not gate.done:
            block, _ = stream.read(int(SAMPLE_RATE * BLOCK))
            mono = block[:, 0].astype(np.int16)
            rms = float(np.sqrt(np.mean((mono.astype(np.float32) / 32768.0) ** 2)))
            q.append(mono)
            state = gate.push(rms, time.monotonic() - started, len(q) - 1)
            if state == "start":
                log("检测到语音（门限 %.3f），开始录音" % gate.threshold)
    if gate.speech_start < 0 or not q:
        log("没有检测到语音：%s" % gate.reason)
        return np.zeros(0, dtype=np.int16)
    begin = max(0, gate.speech_start - gate.PRE_ROLL_BLOCKS)
    pcm = np.concatenate(q[begin:])
    log("录音结束：%s，%.2f 秒，峰值 %.3f" %
        (gate.reason, len(pcm) / float(SAMPLE_RATE), gate.speech_peak))
    return pcm


_WHISPER = None
_T2S = None
_T2S_READY = False


def _to_simplified(text: str) -> str:
    global _T2S, _T2S_READY
    if not _T2S_READY:
        _T2S_READY = True
        try:
            from opencc import OpenCC
            _T2S = OpenCC("t2s")
        except Exception as exc:  # noqa: BLE001
            log("opencc 不可用，跳过繁转简:", repr(exc))
    return _T2S.convert(text) if _T2S else text


def _whisper_model():
    """base 模型只加载一次；优先读本地缓存，避免每次联网检查卡 40 秒。"""
    global _WHISPER
    if _WHISPER is not None:
        return _WHISPER
    from faster_whisper import WhisperModel
    import paths

    model_dir = os.path.join(paths.runtime_dir(), "models", "asr")
    os.environ.setdefault("HF_ENDPOINT", "https://hf-mirror.com")
    log("加载 faster-whisper %s（缓存优先）…" % ASR_MODEL)
    t0 = time.time()
    try:
        _WHISPER = WhisperModel(ASR_MODEL, device="cpu", compute_type="int8",
                                download_root=model_dir, local_files_only=True)
    except Exception as exc:  # noqa: BLE001
        log("本地缓存不可用，尝试下载:", repr(exc))
        _WHISPER = WhisperModel(ASR_MODEL, device="cpu", compute_type="int8",
                                download_root=model_dir, local_files_only=False)
    log("ASR 模型就绪 %.1f 秒" % (time.time() - t0))
    return _WHISPER


def warm_asr():
    try:
        _whisper_model()
    except Exception as exc:  # noqa: BLE001
        log("ASR 预热失败:", repr(exc))


def transcribe(pcm: np.ndarray) -> str:
    model = _whisper_model()
    wav_path = os.path.join(REPO, "build", "cognitive_last.wav")
    os.makedirs(os.path.dirname(wav_path), exist_ok=True)
    with wave.open(wav_path, "wb") as fh:
        fh.setnchannels(1)
        fh.setsampwidth(2)
        fh.setframerate(SAMPLE_RATE)
        fh.writeframes(pcm.tobytes())
    t0 = time.time()
    segments, _ = model.transcribe(
        wav_path, language="zh", beam_size=5, best_of=5,
        temperature=0.0, without_timestamps=True,
        vad_filter=True, vad_parameters={"min_silence_duration_ms": 500},
        initial_prompt="大肥鱼，鲸鱼娘。",
        condition_on_previous_text=False,
        no_speech_threshold=0.60, log_prob_threshold=-1.0)
    raw = "".join(seg.text for seg in segments).strip()
    text = _to_simplified(raw)
    # base 仍可能把唤醒词听成近音；只纠这几个固定词，不改用户正文。
    for wrong in ("那肥鱼", "大飞鱼", "大飞魚", "打肥鱼"):
        text = text.replace(wrong, "大肥鱼")
    log("ASR %.2f 秒: %s" % (time.time() - t0, text))
    return text


# ---------------------------------------------------------------- LLM
_MANAGER = None
_MANAGER_LOCK = threading.Lock()


def _manager():
    global _MANAGER
    with _MANAGER_LOCK:
        if _MANAGER is not None:
            return _MANAGER
        import local_llm
        cfg = {"llm_port": 8092}
        try:
            cfg["llm_threads"] = max(1, min(8, int(
                os.environ.get("WHALE_LLM_THREADS", "8"))))
        except ValueError:
            cfg["llm_threads"] = 8
        if LLM_MODEL:
            cfg["llm_model_file"] = LLM_MODEL
        mgr = local_llm.ServerManager(cfg)
        # 本机不走 Ollama：workspace 只有 manifest 没有 blobs，且 Ollama 的
        # llama-server.exe 缺失，/api/tags 能通但推理 500。直接锁定 dafeiyu.cpp。
        mgr.ollama_broken = True
        # 同目录若残留 gemma 的 mmproj，会被误配给 qwen 权重，报 n_embd 不匹配。
        # 纯文本对话不需要多模态投影，直接关闭。
        mgr.mmproj_for = lambda _model: ""
        log("LLM 直连:", LLM_MODEL or "(自动扫描)")
        if not mgr.start():
            raise RuntimeError("本地引擎启动失败: " + (mgr.last_error or "unknown"))
        log("LLM 已加载:", mgr.active_model)
        _MANAGER = mgr
        return _MANAGER


def warm_llm():
    """后台预热：和“等麦克风/ASR”重叠，首轮少等 5–8 秒。"""
    try:
        _manager()
    except Exception as exc:  # noqa: BLE001
        log("LLM 预热失败:", repr(exc))


def ask_llm(text: str) -> tuple[str, str, float]:
    """走项目自带的 dafeiyu.cpp 引擎（Ollama 本机运行库缺失，实测 500）。"""
    mgr = _manager()
    messages = [
        {"role": "system", "content": SYSTEM_PROMPT},
        {"role": "user", "content": text},
    ]
    ok, raw = mgr.chat(messages, max_tokens=96, temperature=0.7,
                       timeout=120, fmt="json")
    if not ok:
        raise RuntimeError("LLM 失败: " + str(raw))
    raw = (raw or "").strip()
    log("LLM raw:", raw[:160])

    reply, emotion, intensity = "", "neutral", 0.7
    try:
        obj = json.loads(raw)
        reply = str(obj.get("reply", "")).strip()
        emotion = str(obj.get("emotion", "neutral")).strip().lower()
        intensity = float(obj.get("intensity", 0.7))
    except Exception:
        m = re.search(r"\{.*\}", raw, re.S)
        if m:
            try:
                obj = json.loads(m.group(0))
                reply = str(obj.get("reply", "")).strip()
                emotion = str(obj.get("emotion", "neutral")).strip().lower()
                intensity = float(obj.get("intensity", 0.7))
            except Exception:
                pass
        if not reply:
            reply = re.sub(r"\{.*\}", "", raw, flags=re.S).strip() or "我在呢。"
    if emotion not in EMOTIONS:
        emotion = "neutral"
    if emotion == "surprise":
        emotion = "surprised"
    return reply, emotion, max(0.0, min(1.0, intensity))


# ---------------------------------------------------------------- TTS
def synth(text: str) -> str:
    import asyncio
    import edge_tts

    out_dir = os.path.join(REPO, "build", "tts")
    os.makedirs(out_dir, exist_ok=True)
    dst = os.path.join(out_dir, "cognitive_reply.mp3")
    async def _run():
        await edge_tts.Communicate(text, TTS_VOICE).save(dst)
    asyncio.run(_run())
    if os.path.getsize(dst) < 2000:
        raise RuntimeError("edge-tts returned too little audio")
    log("TTS:", dst, os.path.getsize(dst), "bytes")
    return dst


def decode_mp3(path: str, rate: int = 24000) -> np.ndarray:
    import av

    container = av.open(path)
    stream = container.streams.audio[0]
    resampler = av.AudioResampler(format="s16", layout="mono", rate=rate)
    chunks: list[np.ndarray] = []
    for frame in container.decode(stream):
        for out in resampler.resample(frame):
            chunks.append(out.to_ndarray().reshape(-1))
    for out in resampler.resample(None):
        chunks.append(out.to_ndarray().reshape(-1))
    container.close()
    if not chunks:
        return np.zeros(0, dtype=np.int16)
    return np.concatenate(chunks).astype(np.int16)


def speak_with_levels(pcm: np.ndarray, bus: Bus, emotion: str, intensity: float,
                      rate: int = 24000, gain: float = 7.0):
    import sounddevice as sd

    block = int(rate * 0.05)
    bus.emotion(emotion, intensity, speaking=False)
    time.sleep(0.05)
    with sd.OutputStream(samplerate=rate, channels=1, dtype="int16") as stream:
        for i in range(0, len(pcm), block):
            chunk = pcm[i:i + block]
            rms = float(np.sqrt(np.mean((chunk.astype(np.float32) / 32768.0) ** 2)))
            level = min(1.0, rms * gain)
            bus.level(level, emotion, intensity)
            stream.write(chunk.reshape(-1, 1))
    bus.stop_speaking(emotion, intensity)
    log("播放结束，已发 speaking=false")


# ---------------------------------------------------------------- main
def read_wav(path: str) -> np.ndarray:
    """读 16-bit PCM wav，多声道取平均，非 16k 线性重采样。"""
    with wave.open(path, "rb") as fh:
        ch, sw, sr = fh.getnchannels(), fh.getsampwidth(), fh.getframerate()
        raw = fh.readframes(fh.getnframes())
    if sw != 2:
        raise ValueError("只支持 16-bit PCM wav: " + path)
    pcm = np.frombuffer(raw, dtype=np.int16)
    if ch > 1:
        pcm = pcm.reshape(-1, ch).mean(axis=1).astype(np.int16)
    if sr != SAMPLE_RATE and pcm.size:
        n = int(round(pcm.size * SAMPLE_RATE / sr))
        pcm = np.interp(np.linspace(0, pcm.size - 1, n),
                        np.arange(pcm.size), pcm).astype(np.int16)
    return pcm


def one_round(args, bus: Bus):
    if args.text:
        user_text = args.text
        log("输入(文本):", user_text)
    elif getattr(args, "wav", ""):
        pcm = read_wav(args.wav)
        log("输入(WAV):", args.wav, "%.2f 秒" % (pcm.size / SAMPLE_RATE))
        user_text = transcribe(pcm)
    else:
        pcm = record_utterance()
        if pcm.size < SAMPLE_RATE * 0.3:
            log("没录到有效语音，跳过")
            return False
        user_text = transcribe(pcm)
    if not user_text:
        log("ASR 为空，跳过")
        return False

    reply, emotion, intensity = ask_llm(user_text)
    log("回复:", reply, "| emotion:", emotion, "| intensity:", intensity)
    mp3 = synth(reply)
    pcm = decode_mp3(mp3)
    log("音频 %.2f 秒" % (len(pcm) / 24000.0))
    speak_with_levels(pcm, bus, emotion, intensity)
    return True


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--text", default="", help="跳过麦克风，直接用这句文本")
    ap.add_argument("--wav", default="", help="跳过麦克风，直接用这个 wav 文件跑一轮")
    ap.add_argument("--listen", action="store_true", help="从麦克风录一轮")
    ap.add_argument("--loop", action="store_true", help="连续对话")
    ap.add_argument("--voice", default="", help="覆盖 edge-tts 音色")
    ap.add_argument("--model", default="", help="直接指定本地 GGUF 绝对路径，不经过 Ollama")
    args = ap.parse_args()
    global TTS_VOICE, LLM_MODEL
    if args.voice:
        TTS_VOICE = args.voice
    if args.model:
        LLM_MODEL = os.path.abspath(args.model)

    bus = Bus()
    if not args.text and not args.wav and not args.listen:
        args.listen = True
    # LLM 与 ASR 并行预热：用户还在说话时，模型已经加载好。
    threading.Thread(target=warm_llm, name="warm-llm", daemon=True).start()
    if args.listen or args.wav:
        warm_asr()

    while True:
        try:
            one_round(args, bus)
        except KeyboardInterrupt:
            break
        except Exception as exc:  # noqa: BLE001
            log("本轮失败:", repr(exc))
        if not args.loop:
            break
        time.sleep(0.3)


if __name__ == "__main__":
    main()
