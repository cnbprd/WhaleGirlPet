#!/usr/bin/env python3
"""Fail fast when the host expects a newer wg3d API than vendor/wg3d carries.

The host is deliberately allowed to call only the private engine's public C++
surface. When a new API is adopted, bump 3d/engine-api-requirements.json and
sync vendor/wg3d in the same change. This check catches the ordering mistake
(host first, vendor second) before the expensive Windows build starts.
"""
from __future__ import annotations

import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
VENDOR = ROOT / "vendor" / "wg3d"
MANIFEST = VENDOR / "engine-manifest.json"
REQUIREMENTS = ROOT / "3d" / "engine-api-requirements.json"
HEADERS = VENDOR / "include"


def load_json(path: Path) -> dict:
    return json.loads(path.read_text(encoding="utf-8"))


def main() -> int:
    errors: list[str] = []
    if not MANIFEST.is_file():
        print("missing vendor/wg3d/engine-manifest.json", file=sys.stderr)
        return 1
    if not REQUIREMENTS.is_file():
        print("missing 3d/engine-api-requirements.json", file=sys.stderr)
        return 1

    manifest = load_json(MANIFEST)
    requirements = load_json(REQUIREMENTS)

    minimum_api = int(requirements.get("minimum_api_version_int", 0))
    actual_api = int(manifest.get("api_version_int", 0))
    if actual_api < minimum_api:
        errors.append(
            "vendor/wg3d API is {} ({}), host requires at least {} ({}); "
            "sync vendor/wg3d in this change".format(
                manifest.get("api_version", actual_api),
                actual_api,
                requirements.get("minimum_api_version", minimum_api),
                minimum_api,
            )
        )

    minimum_abi = int(requirements.get("minimum_c_abi_version", 0))
    actual_abi = int(manifest.get("c_abi_version", 0))
    if actual_abi < minimum_abi:
        errors.append(
            "vendor/wg3d C ABI is {}, host requires at least {}".format(
                actual_abi, minimum_abi
            )
        )

    header_text = ""
    if HEADERS.is_dir():
        for header in sorted(HEADERS.rglob("*.h")):
            header_text += header.read_text(encoding="utf-8", errors="replace")
    else:
        errors.append("missing vendor/wg3d/include")

    for symbol in requirements.get("required_model_symbols", []):
        if symbol not in header_text:
            errors.append(
                "vendor/wg3d headers do not declare required symbol: {}".format(symbol)
            )

    report = {
        "ok": not errors,
        "errors": errors,
        "vendor_api_version": manifest.get("api_version"),
        "vendor_api_version_int": actual_api,
        "vendor_c_abi_version": actual_abi,
        "required_api_version": requirements.get("minimum_api_version"),
        "required_symbols": requirements.get("required_model_symbols", []),
    }
    print(json.dumps(report, ensure_ascii=False, indent=2))
    out = ROOT / "build" / "engine-api-report.json"
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(json.dumps(report, ensure_ascii=False, indent=2), encoding="utf-8")
    return 0 if not errors else 1


if __name__ == "__main__":
    sys.exit(main())
