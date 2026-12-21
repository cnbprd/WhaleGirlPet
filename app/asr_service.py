# -*- coding: utf-8 -*-
"""ASR 输入层（v3.2.1）

默认关闭：构造后不录音；只有显式 `arm_once()` / `set_enabled(True)` 后
`listen()` 才会创建后台识别 worker。单句模式一次识别结束自动回到关闭态；
`listen_continuous()` 是显式开启的 VAD 按轮连续听，每句识别成功后仍保持
开启，直到 `stop_continuous()` 或被关闭，不做常驻离线监听。

后端选择：
- 默认 `faster-whisper`：16 kHz 麦克风录音 + CPU int8 识别（见 asr_whisper.py）
- `voice_cmd.py` 的 Windows 离线 SAPI 作为回退：Whisper 依赖缺失、模型下载
  失败、解码失败时自动用同一段录音再试 SAPI
- 环境变量 `WHALE_ASR_BACKEND=sapi` 可强制回到旧路径

识别结果只作为文本事件交给 `main._on_voice()`，不直接碰 3D 渲染。
"""
from __future__ import annotations

import os
import threading
from typing import Any, Optional

from PySide6.QtCore import QObject, Signal

import voice_cmd


def _pick_backend() -> tuple[Any, str, str]:
    forced = (os.environ.get("WHALE_ASR_BACKEND") or "").strip().lower()
    if forced == "sapi":
        return voice_cmd, "sapi", ""
    try:
        import asr_whisper
        if asr_whisper.available():
            return asr_whisper, "faster-whisper", ""
        return voice_cmd, "sapi", "faster-whisper/sounddevice 未安装"
    except Exception as e:  # noqa: BLE001
        return voice_cmd, "sapi", f"asr_whisper 导入失败: {type(e).__name__}: {e}"


class AsrService(QObject):
    result_ready = Signal(dict)   # 成功/失败都发；失败 text 为空，reason 有值
    text_ready = Signal(dict)     # 仅成功文本
    state_changed = Signal(bool)  # True=正在听 / False=关闭
    barge_detected = Signal(dict) # TTS 播放期间命中唤醒词，要求立即停 TTS
    barge_failed = Signal(dict)   # 唤醒窗口不可用；调用方应恢复音量

    def __init__(self, parent=None, backend: Any = None):
        super().__init__(parent)
        if backend is not None:
            self._backend = backend
            self.backend_name = getattr(backend, "__name__", "custom")
            self.backend_note = ""
        else:
            self._backend, self.backend_name, self.backend_note = _pick_backend()
        self._enabled = False
        self._worker = None
        self._continuous_worker = None
        self._barge_worker = None
        self._barge_retired = []
        self._pause_event = threading.Event()
        self.last_result = {}
        # Pay the Whisper load once at app start, not on the first human turn.
        # The actual model load is still a daemon inside asr_whisper; this only
        # asks the selected backend to warm its cache.
        if (os.environ.get("WHALE_ASR_PRELOAD", "1") or "").strip().lower() not in ("0", "false", "no"):
            try:
                preload = getattr(self._backend, "preload_async", None)
                if callable(preload):
                    preload()
            except Exception:  # noqa: BLE001
                pass
        if (os.environ.get("WHALE_ASR_BARGE_IN", "1") or "").strip().lower() not in ("0", "false", "no", "off"):
            try:
                warm_wake = getattr(self._backend, "preload_wake_async", None)
                if callable(warm_wake):
                    warm_wake()
            except Exception:  # noqa: BLE001
                pass

    @property
    def enabled(self) -> bool:
        return self._enabled

    @property
    def worker(self):
        return self._worker

    def is_listening(self) -> bool:
        return bool(
            (self._worker is not None and self._worker.isRunning()) or
            (self._continuous_worker is not None and self._continuous_worker.isRunning())
        )

    def is_continuous(self) -> bool:
        return bool(self._continuous_worker is not None and
                    self._continuous_worker.isRunning())

    def set_paused(self, paused: bool):
        """Audio layer calls this while TTS is audible to avoid self-hearing."""
        if paused:
            self._pause_event.set()
        else:
            self._pause_event.clear()

    # ---- TTS barge-in: wake word only -------------------------------------
    def start_wake_barge(self, wake_words, tts_text: str = "") -> bool:
        """Start a short-window wake listener; only valid during TTS.

        The continuous worker is paused at this point.  This worker should be
        stopped by the caller on speechFinished or on a wake hit.
        """
        self.stop_wake_barge()
        worker_cls = getattr(self._backend, "WakeBargeWorker", None)
        if worker_cls is None:
            return False
        try:
            self._barge_worker = worker_cls(wake_words, tts_text=tts_text)
            w = self._barge_worker
            w.wake.connect(lambda res, worker=w: self._on_barge_wake(worker, res))
            w.failed.connect(lambda res, worker=w: self._on_barge_failed(worker, res))
            w.start()
            return True
        except Exception:  # noqa: BLE001
            self._barge_worker = None
            return False

    def stop_wake_barge(self):
        w = self._barge_worker
        self._barge_worker = None
        if w is not None:
            try:
                w.stop()
                # Do not wait on the GUI thread: a window may already be in
                # Whisper decode.  Keep a strong reference until its `ended`
                # signal so the QThread object is not garbage-collected while
                # the native thread is still unwinding.
                self._barge_retired.append(w)
                w.ended.connect(lambda: self._retire_barge(w))
            except Exception:  # noqa: BLE001
                pass

    def _retire_barge(self, w):
        try:
            if w in self._barge_retired:
                self._barge_retired.remove(w)
        except Exception:  # noqa: BLE001
            pass

    def _on_barge_wake(self, w, res: dict):
        if self._barge_worker is not w:
            return
        self._barge_worker = None
        self._barge_retired.append(w)
        try:
            w.ended.connect(lambda: self._retire_barge(w))
        except Exception:  # noqa: BLE001
            pass
        self.barge_detected.emit(dict(res or {}))

    def _on_barge_failed(self, w, res: dict):
        if self._barge_worker is not w:
            return
        self._barge_worker = None
        self._barge_retired.append(w)
        try:
            w.ended.connect(lambda: self._retire_barge(w))
        except Exception:  # noqa: BLE001
            pass
        self.barge_failed.emit(dict(res or {}))

    def mic_available(self) -> bool:
        try:
            return bool(self._backend.has_microphone())
        except Exception:  # noqa: BLE001
            return bool(voice_cmd.has_microphone())

    def set_enabled(self, on: bool):
        """显式开关；关闭时停止连续监听，但不会伪造录音。"""
        self._enabled = bool(on)
        if not self._enabled:
            self.stop_wake_barge()
            self._stop_continuous_worker()
        self.state_changed.emit(self._enabled)

    def arm_once(self):
        """按钮/热键按下时调用：只给下一次 listen 开门。"""
        self.set_enabled(True)

    def listen(self, wait_s: int = 4, timeout_s: int = 14) -> dict:
        """启动后台一句识别；默认关闭时直接返回 disabled，不创建 worker。"""
        if not self._enabled:
            return {"started": False, "ok": False, "text": "", "conf": 0.0,
                    "reason": "disabled"}
        if self.is_listening():
            return {"started": False, "ok": False, "text": "", "conf": 0.0,
                    "reason": "busy"}
        try:
            self._worker = self._backend.VoiceWorker(
                wait_s=wait_s, timeout_s=timeout_s)
            self._worker.done.connect(self._on_done)
            self._worker.start()
        except Exception as e:  # noqa: BLE001
            self._worker = None
            self._enabled = False
            res = {"ok": False, "text": "", "conf": 0.0,
                   "reason": f"spawn:{str(e)[:80]}",
                   "backend": self.backend_name}
            self._emit(res)
            return {"started": False, **res}
        return {"started": True, "ok": True, "text": "", "conf": 0.0, "reason": ""}

    def listen_continuous(self, wait_s: float = 3.0, timeout_s: float = 12.0,
                          wav_paths=None) -> dict:
        """Start a VAD turn-taking loop; each recognized utterance keeps it open.

        Only the faster-whisper backend implements this. A one-shot SAPI worker
        has no continuous loop, so callers get ``unsupported`` instead of a
        pretend session.
        """
        if not self._enabled:
            return {"started": False, "ok": False, "text": "", "conf": 0.0,
                    "reason": "disabled"}
        if self.is_listening():
            return {"started": False, "ok": False, "text": "", "conf": 0.0,
                    "reason": "busy"}
        worker_cls = getattr(self._backend, "ContinuousVoiceWorker", None)
        if worker_cls is None:
            return {"started": False, "ok": False, "text": "", "conf": 0.0,
                    "reason": "unsupported"}
        try:
            self._continuous_worker = worker_cls(
                wait_s=wait_s, timeout_s=timeout_s, wav_paths=wav_paths,
                pause_event=self._pause_event)
            self._continuous_worker.text.connect(self._on_continuous_text)
            self._continuous_worker.failed.connect(self._on_continuous_failed)
            self._continuous_worker.ended.connect(self._on_continuous_ended)
            self._continuous_worker.start()
        except Exception as e:  # noqa: BLE001
            self._continuous_worker = None
            self._enabled = False
            res = {"ok": False, "text": "", "conf": 0.0,
                   "reason": f"continuous_spawn:{str(e)[:80]}",
                   "backend": self.backend_name}
            self._emit(res)
            return {"started": False, **res}
        return {"started": True, "ok": True, "text": "", "conf": 0.0, "reason": ""}

    def _stop_continuous_worker(self):
        w = self._continuous_worker
        if w is not None:
            try:
                w.stop()
                # `record_utterance` checks the stop event every ~100 ms, so
                # this join normally returns quickly. It makes Ctrl+Alt+C
                # stop/start reliable instead of racing the old QThread.
                w.wait(1000)
            except Exception:  # noqa: BLE001
                pass

    def stop_continuous(self):
        self.stop_wake_barge()
        self._stop_continuous_worker()
        self._enabled = False
        self.state_changed.emit(False)

    def recognize_file(self, wav_path: str, wait_s: int = 1,
                       timeout_s: int = 20) -> dict:
        """同步识别 WAV，供验收/自测；也必须先显式开启。"""
        if not self._enabled:
            return {"ok": False, "text": "", "conf": 0.0, "reason": "disabled"}
        try:
            res = self._backend.recognize(
                wav_path=wav_path, wait_s=wait_s, timeout_s=timeout_s)
        except Exception as e:  # noqa: BLE001
            res = {"ok": False, "text": "", "conf": 0.0, "reason": f"spawn:{e}"}
        self._emit(res, close=True)
        return res

    def _emit(self, res: dict, close: bool = True):
        self.last_result = dict(res or {})
        self.last_result.setdefault("backend", self.backend_name)
        if close:
            self._enabled = False
            self.state_changed.emit(False)
        self.result_ready.emit(self.last_result)
        if self.last_result.get("ok") and self.last_result.get("text"):
            self.text_ready.emit(self.last_result)

    def _on_done(self, res: dict):
        self._worker = None
        self._emit(res, close=True)

    def _on_continuous_text(self, res: dict):
        self.last_result = dict(res or {})
        self.last_result.setdefault("backend", self.backend_name)
        self.result_ready.emit(self.last_result)
        if self.last_result.get("ok") and self.last_result.get("text"):
            self.text_ready.emit(self.last_result)

    def _on_continuous_failed(self, res: dict):
        self.last_result = dict(res or {})
        self.last_result.setdefault("backend", self.backend_name)
        self.result_ready.emit(self.last_result)

    def _on_continuous_ended(self):
        self._continuous_worker = None
        self._enabled = False
        self.state_changed.emit(False)
