#!/usr/bin/env python3
"""Fail the build if engine implementation source leaks back into the public tree.

This is a boundary check, not a history rewrite. It intentionally does not
inspect old Git objects: old public commits, forks and caches are acknowledged
in docs/engine-boundary.md and cannot be revoked by filter-repo.
"""
from __future__ import annotations

import hashlib
import json
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
VENDOR = ROOT / "vendor" / "wg3d"
MANIFEST = VENDOR / "engine-manifest.json"
DLL = VENDOR / "bin" / "wg3d.dll"
IMPLIB = VENDOR / "lib" / "libwg3d.dll.a"
HEADERS = VENDOR / "include"

# Engine implementation that must never be tracked in the public tree. The
# *_backup files were once public copies of Model/glTF code; removing them from
# the current tree stops further distribution, but does not revoke old commits.
BANNED_ENGINE_PATHS = {
    "3d/model.cpp",
    "3d/loader_gltf.cpp",
    "3d/render_device.cpp",
    "3d/platform.cpp",
    "3d/model_impl.h",
    "3d/gpu_model.h",
    "3d/pass.h",
    "3d/core/skeleton.h",
    "3d/build_self_backup.ps1",
    "3d/model_self_backup.cpp",
    "3d/model_self_backup.h",
    "3d/model_pre_inplace.cpp",
    "3d/model_pre_inplace.h",
    "3d/model_pre_tray_backup.cpp",
    "3d/model_pre_tray_backup.h",
    # GLSL pass sources are engine implementation too: vendor/wg3d/README.md says
    # the public repo gets "not ... shader pass code". The built-in passes are
    # compiled into wg3d.dll (a smoke run renders with no assets dir on disk), and
    # assets/passes.json is an optional extra-pass config, so neither belongs here.
    "assets/passes.json",
    "assets/shaders/model.vert",
    "assets/shaders/model.frag",
    "assets/shaders/outline.frag",
    "3d/assets/shaders/model.vert",
    "3d/assets/shaders/model.frag",
    "3d/assets/shaders/outline.frag",
}


def git_ls_files() -> list[str]:
    out = subprocess.check_output(
        ["git", "-C", str(ROOT), "ls-files"], text=True, encoding="utf-8"
    )
    return [line.strip() for line in out.splitlines() if line.strip()]


def sha256(path: Path) -> str:
    h = hashlib.sha256()
    with path.open("rb") as f:
        for chunk in iter(lambda: f.read(1024 * 1024), b""):
            h.update(chunk)
    return h.hexdigest().upper()


def main() -> int:
    errors: list[str] = []
    warnings: list[str] = []
    tracked = git_ls_files()

    if not MANIFEST.is_file():
        errors.append("missing vendor/wg3d/engine-manifest.json")
    if not DLL.is_file():
        errors.append("missing vendor/wg3d/bin/wg3d.dll")
    if not IMPLIB.is_file():
        errors.append("missing vendor/wg3d/lib/libwg3d.dll.a")
    if not HEADERS.is_dir():
        errors.append("missing vendor/wg3d/include")

    manifest = {}
    if MANIFEST.is_file():
        try:
            manifest = json.loads(MANIFEST.read_text(encoding="utf-8"))
        except json.JSONDecodeError as exc:
            errors.append(f"manifest is not valid JSON: {exc}")

    if manifest.get("source_visibility") != "private":
        errors.append("manifest.source_visibility must be 'private'")

    for artifact, key in ((DLL, "runtime"), (IMPLIB, "import_library")):
        if not artifact.is_file():
            continue
        section = manifest.get(key, {})
        expected = str(section.get("sha256", "")).upper()
        actual = sha256(artifact)
        if expected and actual != expected:
            errors.append(f"{artifact.name} SHA256 mismatch: {actual} != {expected}")
        expected_bytes = section.get("bytes")
        if expected_bytes is not None and artifact.stat().st_size != expected_bytes:
            errors.append(
                f"{artifact.name} size mismatch: {artifact.stat().st_size} != {expected_bytes}"
            )
        if artifact.relative_to(ROOT).as_posix() not in tracked:
            warnings.append(f"{artifact.relative_to(ROOT).as_posix()} is not tracked yet")

    for rel in tracked:
        if rel == "3d/engine" or rel.startswith("3d/engine/"):
            errors.append(f"tracked engine path in public tree: {rel}")
        if rel in BANNED_ENGINE_PATHS:
            errors.append(f"tracked engine implementation source: {rel}")
        if rel.startswith("vendor/wg3d/") and rel.endswith((".cpp", ".cc", ".cxx")):
            errors.append(f"implementation source in public SDK: {rel}")

    gitmodules = ROOT / ".gitmodules"
    if gitmodules.exists():
        text = gitmodules.read_text(encoding="utf-8", errors="replace")
        if "3d/engine" in text or "WhaleGirl3DEngine" in text:
            errors.append(".gitmodules still references the private engine repository")

    if HEADERS.is_dir():
        for header in HEADERS.rglob("*.h"):
            text = header.read_text(encoding="utf-8", errors="replace")
            if "../../src/" in text or "../../../src/" in text:
                errors.append(
                    f"public header aliases a private src path: {header.relative_to(ROOT)}"
                )

    build_script = ROOT / "3d" / "build.ps1"
    if build_script.is_file():
        text = build_script.read_text(encoding="utf-8", errors="replace")
        if "vendor\\wg3d\\lib\\libwg3d.dll.a" not in text:
            errors.append("3d/build.ps1 does not link vendor/wg3d/lib/libwg3d.dll.a")
        if "vendor\\wg3d\\bin\\wg3d.dll" not in text:
            errors.append("3d/build.ps1 does not deploy vendor/wg3d/bin/wg3d.dll")
        if "engine\\src" in text:
            errors.append("3d/build.ps1 still compiles engine/src")

    report = {
        "ok": not errors,
        "errors": errors,
        "warnings": warnings,
        "tracked_engine_paths": [
            rel
            for rel in tracked
            if rel == "3d/engine"
            or rel.startswith("3d/engine/")
            or rel in BANNED_ENGINE_PATHS
        ],
        "runtime_sha256": sha256(DLL) if DLL.is_file() else None,
        "runtime_bytes": DLL.stat().st_size if DLL.is_file() else None,
        "import_library_sha256": sha256(IMPLIB) if IMPLIB.is_file() else None,
        "import_library_bytes": IMPLIB.stat().st_size if IMPLIB.is_file() else None,
        "manifest_commit": manifest.get("source_commit"),
    }
    print(json.dumps(report, ensure_ascii=False, indent=2))

    out = ROOT / "build" / "engine-boundary.json"
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(json.dumps(report, ensure_ascii=False, indent=2), encoding="utf-8")
    return 0 if not errors else 1


if __name__ == "__main__":
    sys.exit(main())
