# -*- coding: utf-8 -*-
"""Windows SAPI local TTS fallback.

Produces a normal WAV file so the existing QMediaPlayer path can play it
without a second audio backend. This module is intentionally small and
dependency-light: it is only imported when Edge TTS is disabled or fails.
"""
from __future__ import annotations

import os

SSFM_CREATE_FOR_WRITE = 3

def available() -> bool:
    try:
        import win32com.client  # noqa: F401
        import pythoncom  # noqa: F401
        return True
    except Exception:  # noqa: BLE001
        return False


def _pick_chinese_voice(voice):
    try:
        tokens = voice.GetVoices()
        for i in range(tokens.Count):
            tok = tokens.Item(i)
            desc = str(tok.GetDescription() or "")
            lang = ""
            try:
                lang = str(tok.GetAttribute("Language") or "")
            except Exception:  # noqa: BLE001
                pass
            # 804 = zh-CN, 404 = zh-TW, 409 = en-US. Prefer any Chinese token.
            if ("Chinese" in desc or "中文" in desc or "chinese" in desc.lower()
                    or lang.lower().endswith("804") or lang.lower().endswith("404")):
                voice.Voice = tok
                return desc
    except Exception:  # noqa: BLE001
        pass
    return ""


def synthesize(text: str, dst: str, rate: int = 0) -> str:
    """Synthesize text to dst (WAV). Raises on failure.

    SAPI Rate is -10..10; map the app's percentage roughly to that range.
    Pitch is intentionally ignored: SAPI's SSML pitch support is voice
    dependent and a wrong pitch is worse than a neutral one.
    """
    import pythoncom
    import win32com.client

    os.makedirs(os.path.dirname(os.path.abspath(dst)), exist_ok=True)
    tmp = dst + ".part.wav"
    if os.path.exists(tmp):
        try:
            os.remove(tmp)
        except OSError:
            pass

    pythoncom.CoInitialize()
    try:
        voice = win32com.client.Dispatch("SAPI.SpVoice")
        _pick_chinese_voice(voice)
        stream = win32com.client.Dispatch("SAPI.SpFileStream")
        stream.Open(tmp, SSFM_CREATE_FOR_WRITE, False)
        # SpFileStream defaults to 22 kHz 16-bit mono on Windows; setting
        # .Format explicitly raises a COM type error on some SAPI 5.4 builds,
        # so keep the default and let the Wave reader verify it.
        voice.AudioOutputStream = stream
        voice.Rate = max(-10, min(10, int(round(float(rate) / 10.0))))
        voice.Speak(text)
        stream.Close()
    finally:
        try:
            pythoncom.CoUninitialize()
        except Exception:  # noqa: BLE001
            pass

    if not os.path.exists(tmp) or os.path.getsize(tmp) < 1000:
        raise RuntimeError("SAPI produced no audio")
    os.replace(tmp, dst)
    return dst
