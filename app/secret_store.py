# -*- coding: utf-8 -*-
"""API Key 静态加密：Windows 用 DPAPI，其他平台明确降级为明文。

只处理配置里的 ``ai.api_key`` 与 ``ai_profiles[*].api_key``。
内存中的 config 始终是明文，避免改动所有调用点；落盘前统一加密。
"""
from __future__ import annotations

import base64
import copy
import ctypes
import json
import os
import sys

PREFIX = "dpapi:v1:"
_WARNED = False


class _DataBlob(ctypes.Structure):
    _fields_ = [
        ("cbData", ctypes.c_uint32),
        ("pbData", ctypes.POINTER(ctypes.c_char)),
    ]


def _blob(data: bytes) -> _DataBlob:
    buf = ctypes.create_string_buffer(data, len(data))
    return _DataBlob(len(data), ctypes.cast(buf, ctypes.POINTER(ctypes.c_char)))


def _dpapi_protect(data: bytes) -> bytes:
    if sys.platform != "win32":
        raise OSError("DPAPI only on Windows")
    crypt32 = ctypes.windll.crypt32
    kernel32 = ctypes.windll.kernel32
    inp = _blob(data)
    out = _DataBlob()
    ok = crypt32.CryptProtectData(
        ctypes.byref(inp), "WhaleGirlPet API key", None, None, None,
        0x01,  # CRYPTPROTECT_UI_FORBIDDEN
        ctypes.byref(out),
    )
    if not ok:
        raise ctypes.WinError()
    try:
        return ctypes.string_at(out.pbData, out.cbData)
    finally:
        kernel32.LocalFree(out.pbData)


def _dpapi_unprotect(data: bytes) -> bytes:
    if sys.platform != "win32":
        raise OSError("DPAPI only on Windows")
    crypt32 = ctypes.windll.crypt32
    kernel32 = ctypes.windll.kernel32
    inp = _blob(data)
    out = _DataBlob()
    ok = crypt32.CryptUnprotectData(
        ctypes.byref(inp), None, None, None, None,
        0x01,  # CRYPTPROTECT_UI_FORBIDDEN
        ctypes.byref(out),
    )
    if not ok:
        raise ctypes.WinError()
    try:
        return ctypes.string_at(out.pbData, out.cbData)
    finally:
        kernel32.LocalFree(out.pbData)


def is_protected(value) -> bool:
    return isinstance(value, str) and value.startswith(PREFIX)


def protect(value: str) -> str:
    """空值/已加密值原样返回；DPAPI 不可用时保留明文并只警告一次。"""
    global _WARNED
    if not isinstance(value, str) or not value.strip():
        return value
    if is_protected(value):
        return value
    try:
        raw = _dpapi_protect(value.encode("utf-8"))
    except (OSError, AttributeError):
        if not _WARNED:
            print("[secret_store] DPAPI unavailable; API key stays plaintext")
            _WARNED = True
        return value
    return PREFIX + base64.b64encode(raw).decode("ascii")


def unprotect(value: str) -> str:
    """解密失败返回空串，让界面提示重新填写，而不是拿密文去请求。"""
    if not is_protected(value):
        return value
    try:
        raw = base64.b64decode(value[len(PREFIX):].encode("ascii"))
        return _dpapi_unprotect(raw).decode("utf-8")
    except (OSError, ValueError, UnicodeError):
        return ""


def _walk(cfg: dict, fn) -> dict:
    out = copy.deepcopy(cfg)
    ai = out.get("ai")
    if isinstance(ai, dict) and "api_key" in ai:
        ai["api_key"] = fn(ai.get("api_key", ""))
    for prof in out.get("ai_profiles") or []:
        if isinstance(prof, dict) and "api_key" in prof:
            prof["api_key"] = fn(prof.get("api_key", ""))
    return out


def protect_config(cfg: dict) -> dict:
    return _walk(cfg, protect)


def unprotect_config(cfg: dict) -> dict:
    return _walk(cfg, unprotect)


def has_plaintext_key(cfg: dict) -> bool:
    for prof in cfg.get("ai_profiles") or []:
        k = prof.get("api_key") if isinstance(prof, dict) else ""
        if isinstance(k, str) and k.strip() and not is_protected(k):
            return True
    ai = cfg.get("ai")
    if isinstance(ai, dict):
        k = ai.get("api_key", "")
        if isinstance(k, str) and k.strip() and not is_protected(k):
            return True
    return False


def migrate_file(path: str) -> bool:
    """把旧明文配置一次性改为密文；返回是否真的写了文件。"""
    if not path or not os.path.exists(path):
        return False
    try:
        with open(path, "r", encoding="utf-8") as f:
            cfg = json.load(f)
        if not isinstance(cfg, dict) or not has_plaintext_key(cfg):
            return False
        safe = protect_config(cfg)
        if safe == cfg:
            return False
        try:
            # 备份也写密文，避免 .bak 成为明文旁路。
            with open(path + ".bak", "w", encoding="utf-8") as bf:
                json.dump(safe, bf, ensure_ascii=False, indent=2)
        except OSError:
            pass
        tmp = path + ".tmp"
        with open(tmp, "w", encoding="utf-8") as f:
            json.dump(safe, f, ensure_ascii=False, indent=2)
            f.flush()
            os.fsync(f.fileno())
        os.replace(tmp, path)
        return True
    except (OSError, TypeError, ValueError):
        return False
