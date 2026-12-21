# -*- coding: utf-8 -*-
"""ASR backend: 16 kHz mic capture + faster-whisper transcription (CPU int8).

Why this file exists
--------------------
``voice_cmd.py`` is the old Windows SAPI path: zero extra model, but it needs
PowerShell, has a command-word grammar that does not work on every Chinese
recognizer, and is weak on free-form chat.  v3.2.1 keeps SAPI as a fallback but
makes Whisper the default when its dependencies are present.

Design constraints (same as the 3D route)
-----------------------------------------
- ASR stays in the Python side.  It never enters ``whale3d.exe``.
- One utterance per hotkey, same ``arm_once`` -> ``listen`` lifecycle as SAPI.
- The model is loaded once per process; first use pays the load cost after the
  user has finished speaking, not before the mic opens.
- If Whisper, sounddevice, the model or the decoder fails, the recorded WAV is
  handed to SAPI so the existing voice path still works.
- No audio is uploaded.  Model download uses Hugging Face / hf-mirror only once.

Tuning knobs (environment variables)
------------------------------------
``WHALE_ASR_BACKEND=sapi``       force old path
``WHALE_ASR_MODEL=auto``         tiny/base/small/medium; auto = 默认 base（small 需显式）
``WHALE_ASR_DEVICE=cpu``         cpu or cuda
``WHALE_ASR_COMPUTE=int8``       int8 / int8_float16 / float16 / float32
``WHALE_ASR_MODEL_DIR=...``      model cache directory
``WHALE_ASR_PROMPT=...``         initial prompt; defaults to wake words
``WHALE_ASR_DEVICE_INDEX=1``     sounddevice input index; default system input
``WHALE_ASR_INPUT_NAME=USB``     input name substring (used when index is unset)
``WHALE_ASR_HOSTAPI=WDM-KS``     host API substring, e.g. WDM-KS / WASAPI / MME
``WHALE_ASR_GAIN``               optional linear gain for the mic stream
``WHALE_ASR_RAW_FALLBACK=1``     opt-in: transcribe the raw window if VAD misses
"""
from __future__ import annotations

import math
import os
import queue
import re
import threading
import time
import unicodedata
import wave
from typing import Optional

import numpy as np
from PySide6.QtCore import QThread, Signal

try:  # SAPI fallback must never prevent the module from importing
    import voice_cmd
except Exception:  # noqa: BLE001
    voice_cmd = None

SAMPLE_RATE = 16000
BLOCK_SECONDS = 0.05
MIN_SPEECH_SECONDS = 0.28
END_SILENCE_SECONDS = 0.80
DEFAULT_PROMPT = "大肥鱼，鲸鱼娘。"

_MODEL_LOCK = threading.Lock()
_MODEL_CACHE: dict[tuple, object] = {}
_MODEL_ERROR = ""
_INPUT_LOGGED = False


def _env(name: str, default: str = "") -> str:
    return (os.environ.get(name) or default).strip()


def _model_dir() -> str:
    """Prefer an explicit dir, then runtime/models/asr, then per-user data."""
    explicit = _env("WHALE_ASR_MODEL_DIR")
    if explicit:
        return explicit
    try:
        import paths
        runtime = os.path.join(paths.runtime_dir(), "models", "asr")
        # In a source checkout runtime/ is writable.  In an installed app it
        # usually is too; if not, fall back to the roaming account dir.
        try:
            os.makedirs(runtime, exist_ok=True)
            probe = os.path.join(runtime, ".write_probe")
            with open(probe, "w", encoding="utf-8") as fh:
                fh.write("1")
            os.remove(probe)
            return runtime
        except OSError:
            pass
        return os.path.join(paths.account_dir(), "asr_models")
    except Exception:  # noqa: BLE001
        return os.path.join(os.path.expanduser("~"), ".whalegirl", "asr_models")


def _asr_scratch_dir() -> str:
    d = os.path.join(_model_dir(), "..", "scratch")
    try:
        os.makedirs(d, exist_ok=True)
    except OSError:
        d = os.environ.get("TEMP") or os.path.expanduser("~")
    return os.path.abspath(d)


def available() -> bool:
    """Cheap dependency probe; does not load a model or open the mic."""
    try:
        import sounddevice  # noqa: F401
        import faster_whisper  # noqa: F401
    except Exception:  # noqa: BLE001
        return False
    return True


def backend_label() -> str:
    if _env("WHALE_ASR_BACKEND").lower() == "sapi":
        return "sapi"
    return "faster-whisper" if available() else "sapi"


def has_microphone() -> bool:
    try:
        import sounddevice as sd
        for dev in sd.query_devices():
            if int(dev.get("max_input_channels", 0)) > 0:
                return True
    except Exception:  # noqa: BLE001
        pass
    return bool(voice_cmd and voice_cmd.has_microphone())


def _local_model_path(root: str, size: str, use_explicit: bool = True) -> str:
    """Find an already downloaded CTranslate2 snapshot, if any.

    Passing a local directory to WhisperModel avoids a Hugging Face metadata
    check on every process start; on a blocked network that check otherwise
    burns 40+ seconds even though the model is already on disk.
    """
    explicit = _env("WHALE_ASR_MODEL_PATH") if use_explicit else ""
    if explicit and os.path.isdir(explicit):
        return explicit
    repo = f"models--Systran--faster-whisper-{size}"
    snap = os.path.join(root, repo, "snapshots")
    if not os.path.isdir(snap):
        return ""
    candidates = []
    for name in os.listdir(snap):
        d = os.path.join(snap, name)
        if (os.path.isfile(os.path.join(d, "model.bin"))
                and os.path.isfile(os.path.join(d, "config.json"))):
            candidates.append((os.path.getmtime(d), d))
    return sorted(candidates)[-1][1] if candidates else ""


def _default_main_size() -> str:
    """默认 base；现场对照里 base 比 small 快约 3 倍且短句更稳。

    2026-12-11 同一段 8 秒现场录音：base 1.15 秒、small 3.43 秒，识别文本
    一致；1.3 秒短句 base 输出「大肥鱼。」，small 幻觉成「看前期怎么样。」。
    想强制 small 可设 ``WHALE_ASR_MODEL=small``；设 ``WHALE_ASR_PREFER_SMALL=1``
    且本地有 small 时也会优先 small。
    """
    explicit = _env("WHALE_ASR_MODEL")
    if explicit and explicit.lower() != "auto":
        return explicit.lower()
    root = _model_dir()
    prefer_small = (_env("WHALE_ASR_PREFER_SMALL", "0") or "").strip().lower()
    if prefer_small in ("1", "true", "yes", "on"):
        if _local_model_path(root, "small", use_explicit=False):
            return "small"
    return "base"


def _load_model(size_override=None):
    """Return a cached WhisperModel.  Concurrent callers share one load."""
    global _MODEL_ERROR
    size = (size_override or _default_main_size()).lower()
    device = _env("WHALE_ASR_DEVICE", "cpu").lower() or "cpu"
    compute = _env("WHALE_ASR_COMPUTE", "int8").lower() or "int8"
    root = _model_dir()
    key = (size, device, compute, root)
    with _MODEL_LOCK:
        if key in _MODEL_CACHE:
            return _MODEL_CACHE[key]
        try:
            from faster_whisper import WhisperModel
            os.environ.setdefault("HF_HUB_DISABLE_SYMLINKS_WARNING", "1")
            # An explicit path only applies to the configured main model; a
            # different wake-word size must use its own downloaded snapshot.
            explicit = _env("WHALE_ASR_MODEL_PATH")
            local = (explicit if (not size_override and explicit
                                  and os.path.isdir(explicit))
                     else _local_model_path(root, size,
                                            use_explicit=not bool(size_override)))
            t0 = time.monotonic()
            try:
                cpu_threads = max(0, int(_env("WHALE_ASR_CPU_THREADS", "0") or "0"))
            except ValueError:
                cpu_threads = 0
            if local:
                model = WhisperModel(local, device=device, compute_type=compute,
                                     cpu_threads=cpu_threads)
            else:
                # First run only: download to the explicit root.  A mainland
                # mirror avoids a long hang when huggingface.co is blocked;
                # users can override with HF_ENDPOINT.
                os.environ.setdefault("HF_ENDPOINT", "https://hf-mirror.com")
                model = WhisperModel(size, device=device, compute_type=compute,
                                     download_root=root, cpu_threads=cpu_threads)
            _MODEL_ERROR = ""
            _MODEL_CACHE[key] = model
            print(f"[asr] whisper {size} {device}/{compute} loaded from "
                  f"{'local' if local else 'download'} in "
                  f"{time.monotonic() - t0:.1f}s", flush=True)
            return model
        except Exception as e:  # noqa: BLE001
            _MODEL_ERROR = f"{type(e).__name__}: {str(e)[:160]}"
            raise


def _load_wake_model():
    """Load a smaller, faster model for barge-in windows.

    The full ASR model can take several seconds to decode a short window.
    Base is enough for the four-character wake word and keeps the barge
    latency below the TTS line; if base is not present, reuse the main model.
    """
    size = (_env("WHALE_ASR_WAKE_MODEL", "base") or "base").lower()
    main_size = _default_main_size()
    if size == main_size:
        return _load_model()
    root = _model_dir()
    if not _local_model_path(root, size, use_explicit=False):
        return _load_model()
    return _load_model(size_override=size)


def preload() -> bool:
    """Load the model in the current thread; caller may put this in a daemon."""
    try:
        _load_model()
        return True
    except Exception:  # noqa: BLE001
        return False


def preload_async() -> None:
    """Warm the model without blocking the Qt event loop."""

    def _run():
        preload()

    try:
        t = threading.Thread(target=_run, name="whisper-preload", daemon=True)
        t.start()
    except Exception:  # noqa: BLE001
        pass


def preload_wake_async() -> None:
    """Warm the dedicated wake-word model before the first TTS line."""
    def _run():
        try:
            _load_wake_model()
        except Exception:  # noqa: BLE001
            pass

    try:
        t = threading.Thread(target=_run, name="whisper-wake-preload", daemon=True)
        t.start()
    except Exception:  # noqa: BLE001
        pass


def _write_wav(path: str, samples: np.ndarray):
    data = np.clip(np.asarray(samples, dtype=np.float32).reshape(-1), -1.0, 1.0)
    pcm = (data * 32767.0).astype(np.int16)
    with wave.open(path, "wb") as wf:
        wf.setnchannels(1)
        wf.setsampwidth(2)
        wf.setframerate(SAMPLE_RATE)
        wf.writeframes(pcm.tobytes())


def record_window(path: str, seconds: float = 1.3,
                  device: Optional[int] = None, stop_event=None) -> dict:
    """Capture a fixed short window without VAD.

    This is the barge-in ear: while TTS is audible, the main ASR worker is
    paused, but a short mic window is still sampled at a ducked playback
    volume.  It deliberately does not use the energy VAD, because the TTS
    tail is continuous energy and would look like a very long utterance.
    """
    import sounddevice as sd

    if device is None:
        idx = _env("WHALE_ASR_DEVICE_INDEX")
        try:
            device = int(idx) if idx else None
        except ValueError:
            device = None
    try:
        gain = max(0.1, min(16.0, float(_env("WHALE_ASR_GAIN", "1.0"))))
    except ValueError:
        gain = 1.0
    block = max(1, int(SAMPLE_RATE * BLOCK_SECONDS))
    q: "queue.Queue[np.ndarray]" = queue.Queue()
    status = {"overflow": 0}

    def _callback(indata, frames, _time_info, status_info):  # noqa: ANN001
        if status_info:
            status["overflow"] += 1
        y = np.clip(indata[:, 0].astype(np.float32) * gain, -0.98, 0.98)
        q.put(y.copy())

    chunks: list[np.ndarray] = []
    stream = None
    try:
        stream = sd.InputStream(samplerate=SAMPLE_RATE, channels=1,
                                dtype="float32", blocksize=block,
                                callback=_callback, device=device)
        stream.start()
        deadline = time.monotonic() + max(0.35, float(seconds))
        while time.monotonic() < deadline:
            if stop_event is not None and stop_event.is_set():
                return {"ok": False, "wav": "", "reason": "stopped",
                        "rms": 0.0, "seconds": 0.0}
            try:
                chunks.append(q.get(timeout=0.10))
            except queue.Empty:
                continue
    except Exception as e:  # noqa: BLE001
        return {"ok": False, "wav": "", "reason": f"mic:{type(e).__name__}:{str(e)[:80]}",
                "rms": 0.0, "seconds": 0.0}
    finally:
        try:
            if stream is not None:
                stream.stop()
                stream.close()
        except Exception:  # noqa: BLE001
            pass
    if not chunks:
        return {"ok": False, "wav": "", "reason": "no_speech",
                "rms": 0.0, "seconds": 0.0}
    data = np.concatenate(chunks).astype(np.float32)
    rms = float(np.sqrt(np.mean(np.square(data, dtype=np.float64))))
    try:
        _write_wav(path, data)
    except Exception as e:  # noqa: BLE001
        return {"ok": False, "wav": "", "reason": f"write:{str(e)[:80]}",
                "rms": rms, "seconds": len(data) / SAMPLE_RATE}
    return {"ok": True, "wav": path, "reason": "", "rms": rms,
            "seconds": len(data) / SAMPLE_RATE, "overflow": status["overflow"]}


def _resolve_input_device(device=None):
    """Resolve a microphone by index, name substring, or host API.

    Index wins; otherwise ``WHALE_ASR_INPUT_NAME`` / ``WHALE_ASR_HOSTAPI``
    are matched.  Returning ``None`` lets PortAudio use the system default.
    """
    global _INPUT_LOGGED
    import sounddevice as sd

    chosen = device
    if chosen is None:
        idx = _env("WHALE_ASR_DEVICE_INDEX")
        if idx:
            try:
                chosen = int(idx)
            except ValueError:
                chosen = None
        else:
            name = _env("WHALE_ASR_INPUT_NAME").strip().lower()
            host = _env("WHALE_ASR_HOSTAPI").strip().lower()
            if name or host:
                try:
                    devs = sd.query_devices()
                    apis = sd.query_hostapis()
                    for i, d in enumerate(devs):
                        if d["max_input_channels"] <= 0:
                            continue
                        if name and name not in str(d["name"]).lower():
                            continue
                        if host and host not in str(apis[d["hostapi"]]["name"]).lower():
                            continue
                        chosen = i
                        break
                except Exception:  # noqa: BLE001
                    chosen = None
    if not _INPUT_LOGGED:
        _INPUT_LOGGED = True
        try:
            info = (sd.query_devices(chosen) if chosen is not None
                    else sd.query_devices(kind="input"))
            print(f"[asr] input: {info['name']} (index={chosen if chosen is not None else 'default'})")
        except Exception:  # noqa: BLE001
            pass
    return chosen


def record_utterance(path: str, wait_s: float = 4.0,
                     timeout_s: float = 14.0,
                     device: Optional[int] = None,
                     pause_event=None, stop_event=None) -> dict:
    """Record one utterance with a small energy VAD.

    ``wait_s`` is the maximum initial silence, ``timeout_s`` the hard cap.
    Recording starts immediately (so the first syllable is not lost), then
    leading silence is trimmed to 0.25 s before the detected speech onset.
    """
    import sounddevice as sd

    device = _resolve_input_device(device)

    q: "queue.Queue[np.ndarray]" = queue.Queue()
    capture_rate = SAMPLE_RATE
    block = max(1, int(SAMPLE_RATE * BLOCK_SECONDS))
    status = {"overflow": 0}
    try:
        threshold = max(0.006, float(_env("WHALE_ASR_RMS", "0.006")))
    except ValueError:
        threshold = 0.006
    try:
        vad_mult = max(1.0, min(4.0, float(_env("WHALE_ASR_VAD_MULT", "2.0"))))
    except ValueError:
        vad_mult = 2.0
    try:
        vad_margin = max(0.005, min(0.10, float(_env("WHALE_ASR_VAD_MARGIN", "0.03"))))
    except ValueError:
        vad_margin = 0.03
    try:
        gain = max(0.1, min(16.0, float(_env("WHALE_ASR_GAIN", "1.0"))))
    except ValueError:
        gain = 1.0

    def _callback(indata, frames, _time_info, status_info):  # noqa: ANN001
        if status_info:
            status["overflow"] += 1
        # A fixed high gain can hit full scale on a hot Realtek mic; keep a
        # small guard band so the word attack is not turned into square waves.
        x = indata[:, 0].astype(np.float32)
        x -= float(np.mean(x))  # drop DC bias; USB dongles often carry one
        if capture_rate != SAMPLE_RATE:
            # WDM-KS devices usually reject 16 kHz; resample each block so the
            # VAD and Whisper still see 16 kHz without reopening the device.
            n = max(1, int(round(len(x) * SAMPLE_RATE / float(capture_rate))))
            x = np.interp(np.linspace(0, len(x) - 1, n),
                          np.arange(len(x)), x).astype(np.float32)
        y = np.clip(x * gain, -0.98, 0.98)
        q.put(y.copy())

    chunks: list[np.ndarray] = []
    speech_start = -1
    last_voice = 0.0
    speech_peak = 0.0
    try:
        end_silence = max(0.40, min(2.50, float(_env("WHALE_ASR_END_SILENCE", "0.80"))))
    except ValueError:
        end_silence = END_SILENCE_SECONDS
    noise_samples: list[float] = []
    base_threshold = threshold
    reason = "ok"
    started = time.monotonic()

    stream = None
    rates = [SAMPLE_RATE]
    if device is not None:
        try:
            native = int(round(float(sd.query_devices(device)["default_samplerate"])))
            if native > 0 and native not in rates:
                rates.append(native)
        except Exception:  # noqa: BLE001
            pass
    last_error: Exception | None = None
    try:
        for rate in rates:
            try:
                capture_rate = rate
                block = max(1, int(capture_rate * BLOCK_SECONDS))
                stream = sd.InputStream(samplerate=capture_rate, channels=1,
                                        dtype="float32", blocksize=block,
                                        callback=_callback, device=device)
                stream.start()
                break
            except Exception as e:  # noqa: BLE001
                last_error = e
                try:
                    if stream is not None:
                        stream.close()
                except Exception:  # noqa: BLE001
                    pass
                stream = None
        if stream is None:
            raise last_error or RuntimeError("no input stream")
        while True:
            # Continuous ASR passes a pause event; abort the current capture
            # as soon as TTS starts instead of transcribing the pet's voice.
            if pause_event is not None and pause_event.is_set():
                reason = "paused"
                break
            if stop_event is not None and stop_event.is_set():
                reason = "stopped"
                break
            elapsed = time.monotonic() - started
            if elapsed > float(timeout_s):
                reason = "timeout" if speech_start >= 0 else "no_speech"
                break
            try:
                chunk = q.get(timeout=0.10)
            except queue.Empty:
                continue
            chunks.append(chunk)
            rms = float(np.sqrt(np.mean(np.square(chunk, dtype=np.float64))))
            now = time.monotonic() - started
            if speech_start < 0:
                # calibrate on the first 0.35 s; the mic may be quiet/noisy
                if now < 0.35:
                    noise_samples.append(rms)
                    if len(noise_samples) >= 4:
                        floor = float(np.median(noise_samples))
                        # A fixed multiplier alone fails on a hot Realtek mic:
                        # 0.083 noise -> 0.27 gate, above real speech RMS.
                        # Use a multiplier with a small absolute margin cap.
                        threshold = max(base_threshold,
                                        min(floor * vad_mult, floor + vad_margin))
                    continue
                if rms > threshold:
                    speech_start = max(0, len(chunks) - 1)
                    last_voice = now
                    speech_peak = max(speech_peak, rms)
                elif now >= float(wait_s):
                    reason = "no_speech"
                    break
            else:
                if rms > threshold:
                    speech_peak = max(speech_peak, rms)
                # End on a relative drop, not an absolute fixed gate: a hot
                # Realtek noise floor can otherwise sit above threshold*0.65
                # and keep the capture open until the hard timeout.
                quiet_gate = max(0.006, speech_peak * 0.28, threshold * 0.50)
                if rms > quiet_gate:
                    last_voice = now
                elif now - last_voice >= end_silence:
                    break
    except Exception as e:  # noqa: BLE001
        try:
            if stream is not None:
                stream.stop()
                stream.close()
        except Exception:  # noqa: BLE001
            pass
        return {"ok": False, "wav": "", "reason": f"mic:{type(e).__name__}:{str(e)[:80]}",
                "rms": 0.0, "seconds": 0.0}
    finally:
        try:
            if stream is not None:
                stream.stop()
                stream.close()
        except Exception:  # noqa: BLE001
            pass

    if reason in ("paused", "stopped"):
        return {"ok": False, "wav": "", "reason": reason,
                "rms": 0.0, "seconds": 0.0}
    if speech_start < 0 or not chunks:
        # A quiet laptop mic can miss the energy gate even when Whisper would
        # still understand the utterance.  Keep the raw window and let the
        # caller try Whisper once before declaring no_speech.  This is also
        # useful for diagnostics: the file shows whether the mic heard anything.
        full_wav = ""
        full_rms = 0.0
        full_seconds = 0.0
        if chunks:
            full = np.concatenate(chunks).astype(np.float32, copy=False)
            full_rms = float(np.sqrt(np.mean(np.square(full, dtype=np.float64))))
            full_seconds = len(full) / SAMPLE_RATE
            try:
                full_wav = path + ".full.wav"
                _write_wav(full_wav, full)
            except Exception:
                full_wav = ""
        return {"ok": False, "wav": "", "reason": reason or "no_speech",
                "rms": full_rms, "seconds": full_seconds,
                "full_wav": full_wav, "overflow": status["overflow"]}

    # 0.25 s pre-roll before detected onset, and the trailing silence kept
    # for Whisper context; trim only if it is very long.
    pre = max(0, speech_start - int(0.25 / BLOCK_SECONDS))
    data = np.concatenate(chunks[pre:]).astype(np.float32, copy=False)
    # Second guard after VAD trimming: a loud syllable can still leave the
    # tail near full scale even with the per-block clip.
    peak = float(np.max(np.abs(data))) if data.size else 0.0
    if peak > 0.95:
        data = data * (0.95 / peak)
    if len(data) < int(MIN_SPEECH_SECONDS * SAMPLE_RATE):
        full_wav = ""
        try:
            full_wav = path + ".full.wav"
            _write_wav(full_wav, np.concatenate(chunks))
        except Exception:
            full_wav = ""
        return {"ok": False, "wav": "", "reason": "too_short",
                "rms": 0.0, "seconds": len(data) / SAMPLE_RATE,
                "full_wav": full_wav, "overflow": status["overflow"]}
    rms = float(np.sqrt(np.mean(np.square(data, dtype=np.float64))))
    try:
        _write_wav(path, data)
    except Exception as e:  # noqa: BLE001
        return {"ok": False, "wav": "", "reason": f"write:{str(e)[:80]}",
                "rms": rms, "seconds": len(data) / SAMPLE_RATE}
    return {"ok": True, "wav": path, "reason": "", "rms": rms,
            "seconds": len(data) / SAMPLE_RATE,
            "overflow": status["overflow"]}


def _looks_hallucinated(text: str) -> bool:
    """Reject Whisper's non-speech loops before they become chat turns.

    A quiet Realtek capture can make base Whisper repeat a single character or
    emit its Chinese preamble ("以下是普通话句子").  Those strings have very
    high average logprob, so the normal confidence gate does not catch them.
    """
    t = (text or "").strip()
    if not t:
        return True
    for junk in ("以下是普通话", "字幕由", "请不吝点赞", "谢谢观看", "用户在跟桌宠说话"):
        if t.startswith(junk):
            return True
    compact = re.sub(r"[\s，,。.!！?？、0-9０-９]", "", t)
    if len(compact) >= 6 and len(compact) % 2 == 0:
        half = len(compact) // 2
        if compact == compact[:half] * 2:
            return True
    if len(t) >= 8 and len(set(t)) / len(t) < 0.20:
        return True
    if re.search(r"(.{1,4})\1{3,}", t):
        return True
    return False


def _clean_text(text: str) -> str:
    t = (text or "").strip()
    for junk in ("[BLANK_AUDIO]", "(blank audio)", "字幕由", "请不吝点赞"):
        if t.lower().startswith(junk.lower()):
            return ""
    if _looks_hallucinated(t):
        return ""
    return t


_T2S = None
_T2S_READY = False


def _simplify_and_fix_wake(text: str) -> str:
    """繁转简，并纠正 small 偶尔把唤醒词听成的近音。

    只动「那肥鱼 / 大飞鱼 / 打肥鱼」这几个固定词，不改用户正文。
    """
    global _T2S, _T2S_READY
    t = (text or "").strip()
    if not t:
        return t
    if not _T2S_READY:
        _T2S_READY = True
        try:
            from opencc import OpenCC
            _T2S = OpenCC("t2s")
        except Exception:  # noqa: BLE001
            _T2S = None
    if _T2S is not None:
        try:
            t = _T2S.convert(t)
        except Exception:  # noqa: BLE001
            pass
    for wrong in ("那肥鱼", "大飞鱼", "大飞魚", "打肥鱼"):
        t = t.replace(wrong, "大肥鱼")
    return t


def transcribe_wav(wav_path: str, model=None, language: str = "zh",
                   prompt: Optional[str] = None,
                   beam_size: Optional[int] = None,
                   vad_filter: Optional[bool] = None) -> dict:
    """Synchronous Whisper transcription of a 16 kHz mono WAV/MP3."""
    if model is None:
        model = _load_model()
    prompt = prompt if prompt is not None else (
        _env("WHALE_ASR_PROMPT") or DEFAULT_PROMPT)
    hotwords = _env("WHALE_ASR_HOTWORDS", "")
    if beam_size is None:
        try:
            beam_size = max(1, min(5, int(_env("WHALE_ASR_BEAM", "5"))))
        except ValueError:
            beam_size = 5
    beam_size = max(1, min(5, int(beam_size)))
    use_vad = True if vad_filter is None else bool(vad_filter)
    t0 = time.monotonic()
    segments, info = model.transcribe(
        wav_path,
        language=language or "zh",
        beam_size=beam_size,
        best_of=beam_size,
        temperature=0.0,
        vad_filter=use_vad,
        vad_parameters={"min_silence_duration_ms": 500},
        condition_on_previous_text=False,
        without_timestamps=True,
        initial_prompt=prompt,
        hotwords=hotwords or None,
        no_speech_threshold=0.60,
        log_prob_threshold=-1.0,
    )
    segs = list(segments)
    text = _simplify_and_fix_wake(
        _clean_text("".join(getattr(s, "text", "") for s in segs)))
    if not segs:
        return {"ok": False, "text": "", "conf": 0.0, "reason": "no_speech",
                "elapsed_ms": int((time.monotonic() - t0) * 1000),
                "language": getattr(info, "language", ""),
                "language_prob": float(getattr(info, "language_probability", 0.0))}
    if not text:
        return {"ok": False, "text": "", "conf": 0.0, "reason": "empty_text",
                "elapsed_ms": int((time.monotonic() - t0) * 1000),
                "language": getattr(info, "language", ""),
                "language_prob": float(getattr(info, "language_probability", 0.0))}
    avg_logprob = sum(float(getattr(s, "avg_logprob", -1.0)) for s in segs) / len(segs)
    # exp(avg_logprob) is not a calibrated probability, but it is a useful
    # relative gate: Whisper Chinese chat usually lands around 0.6-0.9.
    conf = max(0.0, min(1.0, math.exp(avg_logprob)))
    no_speech = max(float(getattr(s, "no_speech_prob", 0.0)) for s in segs)
    # A real utterance can still have a high no_speech_prob on short clips;
    # only reject when the text itself is short and the model is unsure.
    if no_speech > 0.75 and len(text) <= 4:
        return {"ok": False, "text": "", "conf": conf, "reason": "no_speech",
                "elapsed_ms": int((time.monotonic() - t0) * 1000),
                "language": getattr(info, "language", ""),
                "language_prob": float(getattr(info, "language_probability", 0.0))}
    return {"ok": True, "text": text, "conf": round(conf, 3), "reason": "",
            "avg_logprob": round(avg_logprob, 3), "no_speech_prob": round(no_speech, 3),
            "elapsed_ms": int((time.monotonic() - t0) * 1000),
            "language": getattr(info, "language", ""),
            "language_prob": round(float(getattr(info, "language_probability", 0.0)), 3)}


def _sapi_fallback(wav_path: str, wait_s: float, timeout_s: float,
                   min_conf: float = 0.30) -> dict:
    if not voice_cmd:
        return {"ok": False, "text": "", "conf": 0.0, "reason": "sapi_unavailable"}
    try:
        res = voice_cmd.recognize(wav_path=wav_path, wait_s=wait_s,
                                  timeout_s=timeout_s, min_conf=min_conf)
        res = dict(res or {})
        res["backend"] = "sapi-fallback"
        res.setdefault("fallback_from", "faster-whisper")
        return res
    except Exception as e:  # noqa: BLE001
        return {"ok": False, "text": "", "conf": 0.0,
                "reason": f"sapi:{type(e).__name__}:{str(e)[:80]}",
                "backend": "sapi-fallback"}


def recognize(wav_path: str = "", wait_s: float = 5, timeout_s: float = 15,
              phrases=None, min_conf: float = 0.30,
              pause_event=None, stop_event=None) -> dict:
    """Same return contract as ``voice_cmd.recognize``.

    ``wav_path`` is used by tests and by the SAPI fallback; without it the
    default microphone is recorded for one utterance.
    """
    if pause_event is not None and pause_event.is_set():
        return {"ok": False, "text": "", "conf": 0.0, "reason": "paused",
                "backend": "faster-whisper", "elapsed_ms": 0}
    if _env("WHALE_ASR_BACKEND").lower() == "sapi" or not available():
        if wav_path:
            return _sapi_fallback(str(wav_path), wait_s, timeout_s, min_conf)
        return (voice_cmd.recognize(wav_path="", wait_s=wait_s, timeout_s=timeout_s,
                                    phrases=phrases, min_conf=min_conf)
                if voice_cmd else {"ok": False, "text": "", "conf": 0.0,
                                   "reason": "sapi_unavailable"})

    t0 = time.monotonic()
    wav = str(wav_path or "")
    rec = {"ok": True, "wav": wav, "reason": "", "rms": 0.0, "seconds": 0.0}
    if not wav:
        wav = os.path.join(_asr_scratch_dir(), "last_utterance.wav")
        # Load the model while the user is speaking instead of after the
        # recording ends; the first turn then pays one latency, not two.
        preload_async()
        rec = record_utterance(wav, wait_s=wait_s, timeout_s=timeout_s,
                               pause_event=pause_event, stop_event=stop_event)
        if rec.get("ok"):
            try:
                min_rms = max(0.0, float(_env("WHALE_ASR_MIN_RMS", "0.0")))
            except ValueError:
                min_rms = 0.0
            if min_rms and float(rec.get("rms") or 0.0) < min_rms:
                return {"ok": False, "text": "", "conf": 0.0,
                        "reason": "no_speech", "backend": "faster-whisper",
                        "record": rec,
                        "elapsed_ms": int((time.monotonic() - t0) * 1000)}
        if rec.get("reason") in ("paused", "stopped"):
            return {"ok": False, "text": "", "conf": 0.0,
                    "reason": rec.get("reason"), "backend": "faster-whisper",
                    "record": rec, "elapsed_ms": int((time.monotonic() - t0) * 1000)}
        if not rec.get("ok"):
            # Energy VAD is deliberately conservative.  A quiet Realtek array
            # can sit below it while still containing intelligible speech, so
            # give the raw window one Whisper pass before giving up.
            full_wav = str(rec.get("full_wav") or "")
            if (full_wav and os.path.isfile(full_wav)
                    and _env("WHALE_ASR_RAW_FALLBACK", "1").lower()
                    not in ("0", "false", "no")):
                # Default on: a hot/noisy mic can defeat the energy gate even
                # when the raw window contains intelligible speech.  The byte
                # is still kept for diagnosis, and Whisper's no_speech_prob /
                # confidence checks reject obvious noise.
                try:
                    raw = transcribe_wav(full_wav)
                    raw = dict(raw or {})
                    raw["record"] = rec
                    raw["raw_fallback"] = True
                    raw["backend"] = "faster-whisper"
                    raw["elapsed_ms"] = int((time.monotonic() - t0) * 1000)
                    if raw.get("ok") and float(raw.get("conf") or 0.0) >= float(min_conf):
                        return raw
                    if raw.get("reason") == "low_conf":
                        raw["ok"] = False
                        return raw
                except Exception:  # noqa: BLE001
                    pass
            return {"ok": False, "text": "", "conf": 0.0,
                    "reason": rec.get("reason", "no_speech"),
                    "backend": "faster-whisper", "record": rec,
                    "elapsed_ms": int((time.monotonic() - t0) * 1000)}
    try:
        res = transcribe_wav(wav)
    except Exception as e:  # noqa: BLE001
        # Model missing/unloadable, av/ctranslate2 mismatch, bad WAV: keep the
        # user's voice path alive through SAPI on the same recorded file.
        res = {"ok": False, "text": "", "conf": 0.0,
               "reason": f"whisper:{type(e).__name__}:{str(e)[:100]}"}
        fb = _sapi_fallback(wav, wait_s, timeout_s, min_conf)
        fb["whisper_reason"] = res["reason"]
        fb["backend"] = "sapi-fallback"
        fb["record"] = rec
        fb["elapsed_ms"] = int((time.monotonic() - t0) * 1000)
        return fb
    res = dict(res or {})
    res["backend"] = "faster-whisper"
    res["record"] = rec
    res["elapsed_ms"] = int((time.monotonic() - t0) * 1000)
    if res.get("ok") and float(res.get("conf") or 0.0) < float(min_conf):
        res["ok"] = False
        res["reason"] = "low_conf"
    if not res.get("ok") and res.get("reason") not in ("no_speech", "empty_text", "too_short"):
        # A decode error on a real recording should not silently lose the turn.
        fb = _sapi_fallback(wav, wait_s, timeout_s, min_conf)
        fb["whisper_reason"] = res.get("reason", "")
        fb["record"] = rec
        fb["elapsed_ms"] = int((time.monotonic() - t0) * 1000)
        if fb.get("ok"):
            return fb
    return res


class VoiceWorker(QThread):
    """Background one-shot listen; same signal as voice_cmd.VoiceWorker."""
    done = Signal(dict)

    def __init__(self, wav_path: str = "", wait_s: float = 5,
                 timeout_s: float = 15, phrases=None):
        super().__init__()
        self.wav_path = wav_path
        self.wait_s = wait_s
        self.timeout_s = timeout_s
        self.phrases = phrases

    def run(self):
        try:
            self.done.emit(recognize(self.wav_path, self.wait_s, self.timeout_s,
                                     self.phrases))
        except Exception as e:  # noqa: BLE001
            self.done.emit({"ok": False, "text": "", "conf": 0.0,
                            "reason": f"worker:{type(e).__name__}:{str(e)[:80]}"})


class ContinuousVoiceWorker(QThread):
    """VAD turn-taking loop: one mic open/transcribe cycle per utterance.

    This is continuous *turn* recognition, not streaming word-by-word ASR.
    The microphone is re-opened for each utterance, which keeps the proven
    one-shot ``recognize`` path and its SAPI fallback unchanged. ``wav_paths``
    exists for offline acceptance; production leaves it empty and listens to
    the default microphone.

    ``pause_event`` is set by the audio layer while TTS is playing, so the
    worker does not transcribe the pet's own voice into a feedback loop.
    """
    text = Signal(dict)
    failed = Signal(dict)
    ended = Signal()

    def __init__(self, wait_s: float = 3.0, timeout_s: float = 12.0,
                 phrases=None, wav_paths=None, pause_event=None,
                 gap_s: float = 0.25):
        super().__init__()
        self.wait_s = wait_s
        self.timeout_s = timeout_s
        self.phrases = phrases
        self.wav_paths = list(wav_paths or [])
        self.pause_event = pause_event
        self.gap_s = max(0.05, float(gap_s))
        self._stop = threading.Event()

    def stop(self):
        self._stop.set()

    def _stopped(self) -> bool:
        return self._stop.is_set()

    def run(self):
        idx = 0
        try:
            while not self._stopped():
                if self.pause_event is not None and self.pause_event.is_set():
                    time.sleep(0.10)
                    continue
                if self.wav_paths:
                    if idx >= len(self.wav_paths):
                        break
                    path = self.wav_paths[idx]
                else:
                    path = ""
                idx += 1
                try:
                    res = recognize(path, self.wait_s, self.timeout_s, self.phrases,
                                    pause_event=self.pause_event,
                                    stop_event=self._stop)
                except Exception as e:  # noqa: BLE001
                    res = {"ok": False, "text": "", "conf": 0.0,
                           "reason": f"worker:{type(e).__name__}:{str(e)[:80]}"}
                if res.get("ok") and str(res.get("text") or "").strip():
                    self.text.emit(res)
                else:
                    reason = str(res.get("reason") or "")
                    if reason in ("paused", "stopped"):
                        if reason == "stopped":
                            break
                        # TTS starts while this capture is open: drop the
                        # partial audio and wait for the pause event to clear.
                        continue
                    if reason not in ("no_speech", "timeout"):
                        self.failed.emit(res)
                    # A missing mic or a broken decoder will not heal by
                    # looping forever; end the session and let the UI say why.
                    if reason == "no_mic" or reason.startswith(
                            ("mic:", "sapi_unavailable", "model_")):
                        break
                if self._stopped():
                    break
                time.sleep(self.gap_s)
        finally:
            self.ended.emit()


class WakeBargeWorker(QThread):
    """Short-window wake-word listener used only while TTS is audible.

    It is not a second ASR loop: the main continuous worker is paused.  This
    worker records one fixed window at a time, transcribes it with a dedicated
    base Whisper model, and accepts only an exact/leading wake word.  The caller
    ducks TTS to roughly 30% so the pet's own voice does not dominate the mic;
    a mixed-file probe showed the wake word still wins at that level.
    """
    wake = Signal(dict)
    failed = Signal(dict)
    ended = Signal()

    def __init__(self, wake_words, tts_text: str = "", wav_paths=None,
                 window_s: float = 1.3, gap_s: float = 0.15,
                 device=None):
        super().__init__()
        self.wake_words = [str(w).strip() for w in (wake_words or []) if str(w).strip()]
        self.tts_text = str(tts_text or "")
        self.wav_paths = list(wav_paths or [])
        self.window_s = max(0.8, float(window_s))
        self.gap_s = max(0.05, float(gap_s))
        self.device = device
        try:
            self.beam_size = max(1, min(5, int(_env("WHALE_ASR_WAKE_BEAM", "3"))))
        except ValueError:
            self.beam_size = 3
        try:
            self.vad_filter = bool(int(_env("WHALE_ASR_WAKE_VAD", "1")))
        except ValueError:
            self.vad_filter = True
        self._stop = threading.Event()
        self.last_path = os.path.join(_asr_scratch_dir(), "last_barge.wav")

    def stop(self):
        self._stop.set()

    def _hit(self, text: str) -> str:
        compact = re.sub(r"[\s，,。.!！?？、]", "", unicodedata.normalize("NFKC", text or ""))
        for w in sorted(self.wake_words, key=len, reverse=True):
            nw = re.sub(r"[\s，,。.!！?？、]", "", unicodedata.normalize("NFKC", w))
            if nw and (compact == nw or compact.startswith(nw)):
                return w
        return ""

    def run(self):
        idx = 0
        try:
            wake_model = _load_wake_model()
            while not self._stop.is_set():
                if self.wav_paths:
                    if idx >= len(self.wav_paths):
                        break
                    path = self.wav_paths[idx]
                else:
                    path = self.last_path
                idx += 1
                if self.wav_paths:
                    rec = {"ok": True, "wav": path, "seconds": 0.0, "rms": 0.0}
                    record_start = record_end = time.monotonic()
                else:
                    record_start = time.monotonic()
                    rec = record_window(path, self.window_s,
                                        device=self.device,
                                        stop_event=self._stop)
                    record_end = time.monotonic()
                if self._stop.is_set():
                    break
                if not rec.get("ok"):
                    if rec.get("reason") in ("stopped",):
                        break
                    if rec.get("reason", "").startswith("mic:"):
                        self.failed.emit(rec)
                        break
                    time.sleep(self.gap_s)
                    continue
                decode_start = time.monotonic()
                try:
                    res = transcribe_wav(path, model=wake_model,
                                         beam_size=self.beam_size,
                                         vad_filter=self.vad_filter)
                except Exception as e:  # noqa: BLE001
                    self.failed.emit({"ok": False, "reason": f"wake:{type(e).__name__}:{e}"})
                    break
                decode_end = time.monotonic()
                if self._stop.is_set():
                    break
                text = str(res.get("text") or "").strip()
                conf = float(res.get("conf") or 0.0)
                hit = self._hit(text)
                # Never let the pet's own line trigger the wake path when that
                # line happens to contain the wake word.
                if hit and not self._hit(self.tts_text) and conf >= 0.45:
                    hit_at = time.monotonic()
                    res = dict(res)
                    res["ok"] = True
                    res["text"] = text
                    res["conf"] = conf
                    res["wake_word"] = hit
                    res["window"] = rec
                    # The actual speech onset is inside the fixed window; this
                    # is an upper bound from window start to the wake signal.
                    res["timing"] = {
                        "window_ms": round((record_end - record_start) * 1000),
                        "decode_ms": round((decode_end - decode_start) * 1000),
                        "wake_ms": round((hit_at - record_start) * 1000),
                    }
                    self.wake.emit(res)
                    break
                time.sleep(self.gap_s)
        finally:
            self.ended.emit()



if __name__ == "__main__":
    import sys
    p = sys.argv[1] if len(sys.argv) > 1 else ""
    print(recognize(wav_path=p))
