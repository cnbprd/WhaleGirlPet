# -*- coding: utf-8 -*-
"""v3.3 step 1: own the 3D renderer's lifetime from the Python app.

Before this module the two halves were independent processes with no owner:
the Qt app never started ``whale3d.exe``, and the renderer registered its own
tray icon, its own menu and its own settings page. Running both therefore
showed two pets and two tray icons, and killing one left the other behind.

The rule now is: *one entrance*. The Python app owns the tray, the settings
page, chat, ASR/TTS and the lifetime of the renderer. The renderer is a child
process that is started with ``WHALE3D_HOSTED=1`` (so it skips its tray) and
is bound to a ``KILL_ON_JOB_CLOSE`` Job Object (so a hard kill of the parent
takes it down too, no orphan).

Hosted mode is opt-in for now (``WHALE3D_PET=hosted``); the default keeps the
standalone 2D pet and lets the renderer be launched by hand, which is what the
current public build does. Flipping the default needs a visual acceptance run
first, not just this module.
"""
from __future__ import annotations

import hashlib
import json
import os
import subprocess
import sys
import threading
import time
from typing import Callable, Optional

import proc_guard

DEFAULT_PORT = 47832
CREATE_NO_WINDOW = 0x08000000
WGM_RELATIVE = ("assets", "models", "whale_girl.wgm")
CHIBI_RELATIVE = ("assets", "models", "whale_girl_chibi.wgm")
# v47 28bb is shipped beside the renderer so an installed package does not
# depend on the developer build tree.
CHIBI_V47_RELATIVE = ("assets", "models", "whale_girl_chibi_v47.wgm")
WGM_MAGIC = b"WGM1"
WGM_MIN_BYTES = 1024 * 1024
# v47 28bb is authored at adult scale; 0.95 makes the Q form slightly shorter
# than the adult. The legacy Q asset was authored at ~1.1 m and needs 1.30.
FORM2_SCALE = 0.95
FORM2_Y = 0.0
LEGACY_FORM2_SCALE = 1.30
LEGACY_FORM2_Y = -0.02

# Inno Setup writes this key for the 3D package (installer/whale3d.iss:24).
UNINSTALL_KEY = r"Software\Microsoft\Windows\CurrentVersion\Uninstall\WhaleGirlPet3D_is1"


def want_hosted() -> bool:
    """True when the user asked this app to own the 3D renderer."""
    raw = os.environ.get("WHALE3D_PET", "off").strip().lower()
    return raw in ("hosted", "on", "1", "true", "yes")


def _repo_root() -> str:
    return os.path.dirname(os.path.dirname(os.path.abspath(__file__)))


def _registry_install_dir() -> str:
    if os.name != "nt":
        return ""
    try:
        import winreg

        with winreg.OpenKey(winreg.HKEY_CURRENT_USER, UNINSTALL_KEY) as key:
            value, _ = winreg.QueryValueEx(key, "InstallLocation")
        return str(value or "")
    except Exception:  # noqa: BLE001
        return ""


def _expected_wgm_sha256(exe_dir: str) -> str:
    """Read an optional expected hash from the adjacent package manifest."""
    manifest = os.path.join(exe_dir, "content.json")
    try:
        with open(manifest, "r", encoding="utf-8") as stream:
            data = json.load(stream)
    except (OSError, ValueError):
        return ""
    if not isinstance(data, dict):
        return ""
    runtime = data.get("runtime_model")
    if isinstance(runtime, dict) and runtime.get("sha256"):
        return str(runtime["sha256"]).strip().upper()
    files = data.get("files")
    if isinstance(files, list):
        target = "/".join(WGM_RELATIVE)
        for item in files:
            if isinstance(item, dict) and item.get("path") == target:
                return str(item.get("sha256", "")).strip().upper()
    return ""


def find_form2(exe_path: str) -> str:
    """Locate the optional chibi body without making it a hard dependency.

    Search order: explicit env, the package beside the renderer, then the
    local build tree. A missing/invalid Q body simply leaves the renderer in
    single-body mode; it never blocks the adult form.
    """
    exe_dir = os.path.dirname(os.path.abspath(exe_path))
    candidates = []
    raw = os.environ.get("WHALE3D_FORM2", "").strip()
    if raw:
        candidates.append(raw)
    candidates.append(os.path.join(exe_dir, *CHIBI_V47_RELATIVE))
    candidates.append(os.path.join(exe_dir, *CHIBI_RELATIVE))
    root = _repo_root()
    # v47 28bb is the new Q-form candidate; it is authored at adult scale.
    candidates.append(os.path.join(root, "build", "v47",
                                   "v47_eyeline28bb_fullbody.wgm"))
    candidates.append(os.path.join(root, "build", "qform", "whale_girl_chibi.wgm"))
    candidates.append(os.path.join(root, "3d", "assets", "models",
                                   "whale_girl_chibi.wgm"))
    for path in candidates:
        try:
            if not path or not os.path.isfile(path):
                continue
            if os.path.getsize(path) < WGM_MIN_BYTES:
                continue
            with open(path, "rb") as stream:
                if stream.read(len(WGM_MAGIC)) != WGM_MAGIC:
                    continue
            return os.path.abspath(path)
        except OSError:
            continue
    return ""


def _form2_layout(path: str) -> tuple[float, float]:
    """Pick the authored scale for the Q asset we actually found.

    v47 28bb and any future ``v47`` chibi are authored at adult scale; the
    legacy ``whale_girl_chibi.wgm`` is ~1.1 m and needs the old 1.30 lift.
    """
    low = os.path.basename(path).lower()
    layout = os.environ.get("WHALE3D_FORM2_LAYOUT", "").strip().lower()
    if layout in ("28bb", "v47", "adult"):
        return FORM2_SCALE, FORM2_Y
    if layout in ("legacy", "old", "q"):
        return LEGACY_FORM2_SCALE, LEGACY_FORM2_Y
    if "28bb" in low or "v47" in low:
        return FORM2_SCALE, FORM2_Y
    return LEGACY_FORM2_SCALE, LEGACY_FORM2_Y


def verify_wgm(exe_path: str) -> tuple[bool, str]:
    """Check the cooked model next to the renderer before spawning it.

    The C++ runtime still has no WGM hash check, so this is the host-layer
    guard: missing/truncated/wrong-magic models fail here instead of spawning
    a renderer that exits with "Cooked load failed". When the package manifest
    carries a WGM hash (or a ``runtime_model`` block), the full SHA-256 is
    checked too; older packages without that metadata still get magic + size.
    """
    exe_dir = os.path.dirname(os.path.abspath(exe_path))
    path = os.path.join(exe_dir, *WGM_RELATIVE)
    if not os.path.isfile(path):
        return False, "3D 模型不存在：assets/models/whale_girl.wgm"
    try:
        size = os.path.getsize(path)
        with open(path, "rb") as stream:
            magic = stream.read(len(WGM_MAGIC))
    except OSError as exc:
        return False, f"3D 模型读取失败：{exc}"
    if size < WGM_MIN_BYTES:
        return False, f"3D 模型过小：{size} B"
    if magic != WGM_MAGIC:
        return False, f"3D 模型魔数错误：{magic!r}，应为 WGM1"
    expected = _expected_wgm_sha256(exe_dir)
    if expected:
        digest = hashlib.sha256()
        try:
            with open(path, "rb") as stream:
                for chunk in iter(lambda: stream.read(1024 * 1024), b""):
                    digest.update(chunk)
        except OSError as exc:
            return False, f"3D 模型哈希读取失败：{exc}"
        actual = digest.hexdigest().upper()
        if actual != expected:
            return False, f"3D 模型哈希不符：{actual[:12]}… != {expected[:12]}…"
        return True, f"3D 模型校验通过（WGM1，{size} B，SHA256 {actual[:12]}…）"
    return True, f"3D 模型校验通过（WGM1，{size} B；包清单无 WGM 哈希）"


def find_exe(explicit: Optional[str] = None) -> str:
    """Locate whale3d.exe. Empty string when it is not installed anywhere."""
    candidates = []
    if explicit:
        candidates.append(explicit)
    env_exe = os.environ.get("WHALE3D_EXE")
    if env_exe:
        candidates.append(env_exe)
    env_dir = os.environ.get("WHALE3D_DIR")
    if env_dir:
        candidates.append(os.path.join(env_dir, "whale3d.exe"))

    candidates.append(os.path.join(_repo_root(), "3d", "whale3d.exe"))
    # The 3D Inno package installs next to the 2D app in the same folder
    # (F:\...\whale3d.exe on this machine), so the root is a candidate too.
    candidates.append(os.path.join(_repo_root(), "whale3d.exe"))

    here = os.path.dirname(os.path.abspath(sys.executable))
    candidates.append(os.path.join(here, "3d", "whale3d.exe"))
    candidates.append(os.path.join(here, "whale3d.exe"))

    local = os.environ.get("LOCALAPPDATA") or ""
    if local:
        candidates.append(os.path.join(local, "WhaleGirlPet3D", "whale3d.exe"))

    reg_dir = _registry_install_dir()
    if reg_dir:
        candidates.append(os.path.join(reg_dir, "whale3d.exe"))

    for path in candidates:
        try:
            if path and os.path.isfile(path):
                return os.path.abspath(path)
        except OSError:
            continue
    return ""


class Pet3DHost:
    """Starts, watches and reaps the 3D renderer process."""

    def __init__(self, exe: Optional[str] = None, port: Optional[int] = None,
                 restart_limit: int = 3, poll_seconds: float = 2.0,
                 on_event: Optional[Callable[[str, str], None]] = None):
        self._explicit_exe = exe
        self.port = int(port or os.environ.get("WHALE3D_EMOTION_PORT", DEFAULT_PORT))
        self.restart_limit = max(0, int(restart_limit))
        self.poll_seconds = max(0.2, float(poll_seconds))
        self.on_event = on_event

        self.exe = ""
        self.form2 = ""
        self.proc: Optional[subprocess.Popen] = None
        self.state = "off"          # off|starting|running|external|degraded|stopped
        self.restarts = 0
        self.last_exit: Optional[int] = None
        self.last_error = ""
        self._stop = threading.Event()
        self._thread: Optional[threading.Thread] = None
        self._started_at = 0.0
        self._job_bound = False

    # ---- lifecycle -------------------------------------------------------
    def start(self) -> bool:
        if not want_hosted():
            self.state = "off"
            return False
        if self.proc is not None and self.proc.poll() is None:
            return True
        self.exe = find_exe(self._explicit_exe)
        if not self.exe:
            self._degrade("找不到 whale3d.exe，先用 2D 形象")
            return False
        self.form2 = find_form2(self.exe)
        ok, message = verify_wgm(self.exe)
        if not ok:
            self._degrade(message)
            return False
        if not self._spawn():
            return False
        self._stop.clear()
        if self._thread is None or not self._thread.is_alive():
            self._thread = threading.Thread(target=self._watch, name="pet3d-watch",
                                            daemon=True)
            self._thread.start()
        return True

    def stop(self, timeout: float = 4.0) -> None:
        self._stop.set()
        proc = self.proc
        if proc is not None and proc.poll() is None:
            try:
                proc.terminate()
            except Exception:  # noqa: BLE001
                pass
            try:
                proc.wait(timeout=timeout)
            except Exception:  # noqa: BLE001
                try:
                    proc.kill()
                except Exception:  # noqa: BLE001
                    pass
        thread = self._thread
        if thread is not None and thread.is_alive() and thread is not threading.current_thread():
            thread.join(timeout=timeout)
        self.proc = None
        if self.state != "degraded":
            self.state = "stopped"

    def status(self) -> dict:
        proc = self.proc
        return {
            "state": self.state,
            "pid": proc.pid if proc is not None and proc.poll() is None else 0,
            "restarts": self.restarts,
            "exe": self.exe,
            "form2": self.form2,
            "last_exit": self.last_exit,
            "job": self._job_bound,
            "error": self.last_error,
        }

    # ---- internals -------------------------------------------------------
    def _emit(self, kind: str, message: str) -> None:
        self.last_error = message if kind == "degraded" else self.last_error
        if self.on_event is not None:
            try:
                self.on_event(kind, message)
            except Exception:  # noqa: BLE001
                pass

    def _degrade(self, message: str) -> None:
        self.state = "degraded"
        self._emit("degraded", message)

    def _spawn(self) -> bool:
        env = os.environ.copy()
        env["WHALE3D_HOSTED"] = "1"
        env["WHALE3D_EMOTION_PORT"] = str(self.port)
        # 引擎的 idle base 是编译期硬编码的（3d/engine/src/model.cpp），会把 v4 资产
        # 里已经调好的 20° 垂臂再往里收一次，引擎里就变成双手贴腹。置 0 让引擎直接用
        # glb 自带的姿态作 idle 基准；实测 v4 + 这个开关 = 双臂自然下垂。
        # 用户系统里显式设了同名的就不覆盖。
        env.setdefault("WHALE3D_IDLE_BASE", "0")
        flags = CREATE_NO_WINDOW if os.name == "nt" else 0
        args = [self.exe]
        if self.form2:
            scale, y = _form2_layout(self.form2)
            args.extend([
                f"--form2={self.form2}",
                f"--form2-scale={scale:.2f}",
                f"--form2-y={y:.2f}",
            ])
        try:
            self.proc = subprocess.Popen(
                args, cwd=os.path.dirname(self.exe), env=env,
                stdin=subprocess.DEVNULL, stdout=subprocess.DEVNULL,
                stderr=subprocess.DEVNULL, creationflags=flags,
            )
        except Exception as exc:  # noqa: BLE001
            self.proc = None
            self._degrade(f"3D 启动失败：{exc}")
            return False
        self._started_at = time.monotonic()
        self.state = "starting"
        self._job_bound = proc_guard.attach(self.proc)
        self._emit("started", f"3D 已拉起 pid={self.proc.pid} job={self._job_bound}")
        return True

    def _watch(self) -> None:
        while not self._stop.wait(self.poll_seconds):
            proc = self.proc
            if proc is None:
                return
            code = proc.poll()
            if code is None:
                if self.state == "starting":
                    self.state = "running"
                continue
            uptime = time.monotonic() - self._started_at
            self.last_exit = code
            if code == 0 and uptime < 3.0:
                # PetShell::claimInstance() found an existing window and exited
                # quietly. Adopt it instead of fighting over the bus.
                self.state = "external"
                self._emit("external", "已有一个 3D 实例在运行，沿用它的窗口")
                return
            self.restarts += 1
            if self.restarts > self.restart_limit:
                self._degrade(f"3D 连续退出（最后一次 code={code}），先用 2D 形象")
                return
            backoff = min(8.0, float(2 ** (self.restarts - 1)))
            self._emit("restart", f"3D 退出 code={code}，{backoff:.1f}s 后第 {self.restarts} 次重启")
            if self._stop.wait(backoff):
                return
            if not self._spawn():
                return
