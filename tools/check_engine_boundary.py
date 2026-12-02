#!/usr/bin/env python3
"""Fail if engine implementation source leaks back into the public main tree.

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
VENDOR = ROOT / "vendor" / "wg3d-main"
MANIFEST = VENDOR / "engine-manifest.json"
LIBRARY = VENDOR / "lib" / "libwg3d_main.a"
VENDOR_LICENSE = VENDOR / "LICENSE"
ROOT_NOTICE = ROOT / "NOTICE"

# Paths that must never be tracked in the public tree. The backup files are
# old copies of Model/glTF implementation kept in 3d/; they were public once,
# but keeping them in the current tree would continue to ship engine source.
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
        errors.append("missing vendor/wg3d-main/engine-manifest.json")
    if not LIBRARY.is_file():
        errors.append("missing vendor/wg3d-main/lib/libwg3d_main.a")
    if not VENDOR_LICENSE.is_file():
        errors.append("missing vendor/wg3d-main/LICENSE")
    if not ROOT_NOTICE.is_file():
        errors.append("missing NOTICE (engine binary license carve-out)")

    manifest = {}
    if MANIFEST.is_file():
        try:
            manifest = json.loads(MANIFEST.read_text(encoding="utf-8"))
        except json.JSONDecodeError as exc:
            errors.append(f"manifest is not valid JSON: {exc}")

    if manifest.get("source_visibility") != "private":
        errors.append("manifest.source_visibility must be 'private'")

    if LIBRARY.is_file():
        section = manifest.get("library", {})
        expected = str(section.get("sha256", "")).upper()
        actual = sha256(LIBRARY)
        if expected and actual != expected:
            errors.append(f"libwg3d_main.a SHA256 mismatch: {actual} != {expected}")
        expected_bytes = section.get("bytes")
        if expected_bytes is not None and LIBRARY.stat().st_size != expected_bytes:
            errors.append(
                f"libwg3d_main.a size mismatch: {LIBRARY.stat().st_size} != {expected_bytes}"
            )
        if LIBRARY.relative_to(ROOT).as_posix() not in tracked:
            warnings.append(
                f"{LIBRARY.relative_to(ROOT).as_posix()} is not tracked yet"
            )

    for rel in tracked:
        if rel == "3d/engine" or rel.startswith("3d/engine/"):
            errors.append(f"tracked engine path in public tree: {rel}")
        if rel in BANNED_ENGINE_PATHS:
            errors.append(f"tracked engine implementation source: {rel}")
        if rel.startswith("vendor/wg3d-main/") and rel.endswith((".cpp", ".cc", ".cxx")):
            errors.append(f"implementation source in public SDK: {rel}")

    gitmodules = ROOT / ".gitmodules"
    if gitmodules.exists():
        text = gitmodules.read_text(encoding="utf-8", errors="replace")
        if "3d/engine" in text or "WhaleGirl3DEngine" in text:
            errors.append(".gitmodules still references the private engine repository")

    build_script = ROOT / "3d" / "build.ps1"
    if build_script.is_file():
        text = build_script.read_text(encoding="utf-8", errors="replace")
        if "vendor\\wg3d-main\\lib\\libwg3d_main.a" not in text:
            errors.append(
                "3d/build.ps1 does not link vendor/wg3d-main/lib/libwg3d_main.a"
            )
        if "model.cpp" in text:
            errors.append("3d/build.ps1 still compiles model.cpp")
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
        "library_sha256": sha256(LIBRARY) if LIBRARY.is_file() else None,
        "library_bytes": LIBRARY.stat().st_size if LIBRARY.is_file() else None,
        "manifest_commit": manifest.get("source_commit"),
    }
    print(json.dumps(report, ensure_ascii=False, indent=2))

    out = ROOT / "build" / "engine-boundary.json"
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(json.dumps(report, ensure_ascii=False, indent=2), encoding="utf-8")
    return 0 if not errors else 1


if __name__ == "__main__":
    sys.exit(main())
