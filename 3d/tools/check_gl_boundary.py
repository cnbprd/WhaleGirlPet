#!/usr/bin/env python3
"""GL boundary gate (v3.3 decouple step 4b).

Every OpenGL entry point must go through RenderDevice. This script fails when
a translation unit outside render_device.cpp calls gl* directly, which is the
exit criterion for the render-device step.

Allowed: render_device.cpp (the implementation), plus header typedefs.
Skipped: files that are not part of build.ps1 (legacy snapshots kept on disk).

Usage:
    python 3d/tools/check_gl_boundary.py
Exit code 0 = clean or skipped (public checkout, no source tree), 1 = violations,
2 = build list present but unreadable.
"""

from __future__ import annotations

import re
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
SRC = HERE.parent
BUILD = SRC / "build.ps1"

# glFoo( but not m.glFoo(, dev.api().glFoo(, "glFoo"( inside a string, or a
# PFNGL... typedef.
CALL = re.compile(r"(?<![\w.>\"])gl[A-Z]\w*\s*\(")
ALLOWED = {"render_device.cpp"}


def sources_from_build() -> list[Path]:
    if not BUILD.exists():
        print(f"cannot read {BUILD}", file=sys.stderr)
        raise SystemExit(2)
    text = BUILD.read_text(encoding="utf-8", errors="replace")
    out = []
    for m in re.finditer(r"Join-Path \$PSScriptRoot '([^']+\.cpp)'", text):
        out.append(SRC / m.group(1))
    return out


def main() -> int:
    if not BUILD.exists():
        print("SKIP: requires private engine source tree (3d/build.ps1 not in public checkout)")
        return 0
    files = sources_from_build()
    if not files:
        print("build.ps1 lists no .cpp sources", file=sys.stderr)
        return 2

    violations = 0
    for path in files:
        if not path.exists():
            print(f"missing source: {path}", file=sys.stderr)
            violations += 1
            continue
        for lineno, line in enumerate(
            path.read_text(encoding="utf-8", errors="replace").splitlines(), 1
        ):
            if CALL.search(line):
                where = "allowed" if path.name in ALLOWED else "VIOLATION"
                if where == "VIOLATION":
                    violations += 1
                print(f"{where:9s} {path.name}:{lineno}: {line.strip()}")
    print(f"\nchecked={len(files)} violations={violations}")
    return 0 if violations == 0 else 1


if __name__ == "__main__":
    sys.exit(main())
