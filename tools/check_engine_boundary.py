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
LIB = VENDOR / "lib" / "libwg3d.a"
HEADERS = VENDOR / "include"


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
    if not LIB.is_file():
        errors.append("missing vendor/wg3d/lib/libwg3d.a")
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

    if LIB.is_file():
        expected = str(manifest.get("library", {}).get("sha256", "")).upper()
        actual = sha256(LIB)
        if expected and actual != expected:
            errors.append(f"libwg3d.a SHA256 mismatch: {actual} != {expected}")
        expected_bytes = manifest.get("library", {}).get("bytes")
        if expected_bytes is not None and LIB.stat().st_size != expected_bytes:
            errors.append(
                f"libwg3d.a size mismatch: {LIB.stat().st_size} != {expected_bytes}"
            )
        if LIB.relative_to(ROOT).as_posix() not in tracked:
            warnings.append("vendor/wg3d/lib/libwg3d.a is not tracked yet")

    for rel in tracked:
        if rel == "3d/engine" or rel.startswith("3d/engine/"):
            errors.append(f"tracked engine path in public tree: {rel}")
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
        if "vendor\\wg3d\\lib\\libwg3d.a" not in text:
            errors.append("3d/build.ps1 does not link vendor/wg3d/lib/libwg3d.a")
        if "engine\\src" in text:
            errors.append("3d/build.ps1 still compiles engine/src")

    report = {
        "ok": not errors,
        "errors": errors,
        "warnings": warnings,
        "tracked_engine_paths": [
            rel for rel in tracked if rel == "3d/engine" or rel.startswith("3d/engine/")
        ],
        "library_sha256": sha256(LIB) if LIB.is_file() else None,
        "library_bytes": LIB.stat().st_size if LIB.is_file() else None,
        "manifest_commit": manifest.get("source_commit"),
    }
    print(json.dumps(report, ensure_ascii=False, indent=2))

    out = ROOT / "build" / "engine-boundary.json"
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(json.dumps(report, ensure_ascii=False, indent=2), encoding="utf-8")
    return 0 if not errors else 1


if __name__ == "__main__":
    sys.exit(main())
