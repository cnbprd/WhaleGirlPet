#!/usr/bin/env python3
"""Headless check that the public app really consumes DynamicsBody.

Runs the same cooked whale four times:
  * WHALE3D_DYNAMICS=0                  -> baseline
  * WHALE3D_TEST_DYNAMICS=1             -> impulse two frames before the end
  * WHALE3D_TEST_BOUNDS=1               -> target outside setBounds(), 180 frames
  * WHALE3D_TEST_DRAG=1                 -> 6 px/frame accumulated drag, 180 frames

The test requires a measurable PPM difference, a recovered squash below 1.0,
a body that stops at the configured edge while the target keeps pulling past
it, and an accumulated window drag that actually reaches the edge.
It deliberately avoids PIL: PPM P6 is trivial to parse with the standard library.
"""

from __future__ import annotations

import argparse
import os
import re
import subprocess
import sys
from pathlib import Path


def read_ppm(path: Path) -> tuple[int, int, bytes]:
    data = path.read_bytes()
    if not data.startswith(b"P6"):
        raise ValueError(f"not a P6 PPM: {path}")
    fields: list[bytes] = []
    i = 2
    while len(fields) < 3:
        while i < len(data) and data[i] in b" \t\r\n":
            i += 1
        if i < len(data) and data[i:i + 1] == b"#":
            while i < len(data) and data[i] not in b"\r\n":
                i += 1
            continue
        start = i
        while i < len(data) and data[i] not in b" \t\r\n":
            i += 1
        fields.append(data[start:i])
    i += 1
    width, height, maxval = (int(v) for v in fields)
    if maxval != 255:
        raise ValueError(f"unsupported maxval={maxval}")
    pixels = data[i:i + width * height * 3]
    if len(pixels) != width * height * 3:
        raise ValueError("truncated PPM")
    return width, height, pixels


def run(exe: Path, out_dir: Path, frames: int, env_extra: dict[str, str],
        tag: str) -> tuple[Path, str]:
    log = out_dir / f"dynamics-{tag}.log"
    ppm = out_dir / f"dynamics-{tag}.ppm"
    log.unlink(missing_ok=True)
    ppm.unlink(missing_ok=True)
    env = os.environ.copy()
    env.update(env_extra)
    env["WHALE3D_LOG"] = str(log)
    cmd = [str(exe), "--headless", f"--frames={frames}", f"--shot={ppm}"]
    proc = subprocess.run(cmd, cwd=str(exe.parent), env=env,
                          capture_output=True, text=True, timeout=120)
    text = log.read_text(encoding="utf-8", errors="replace") if log.exists() else ""
    if proc.returncode != 0:
        print(text[-4000:])
        raise SystemExit(f"FAIL: {tag} exit={proc.returncode}")
    if not ppm.is_file():
        raise SystemExit(f"FAIL: {tag} did not write {ppm}")
    return ppm, text


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--exe", default=str(Path("3d/whale3d.exe")))
    parser.add_argument("--frames", type=int, default=60)
    parser.add_argument("--min-changed", type=int, default=1000)
    parser.add_argument("--out-dir", default=str(Path("build/dynamics-consumer")))
    args = parser.parse_args()

    exe = Path(args.exe).resolve()
    if not exe.is_file():
        raise SystemExit(f"FAIL: missing exe: {exe}")
    out = Path(args.out_dir).resolve()
    out.mkdir(parents=True, exist_ok=True)

    base_ppm, base_log = run(exe, out, args.frames,
                             {"WHALE3D_DYNAMICS": "0"}, "baseline")
    dyn_ppm, dyn_log = run(exe, out, args.frames,
                           {"WHALE3D_TEST_DYNAMICS": "1"}, "impulse")
    bounds_frames = max(args.frames, 180)
    bounds_ppm, bounds_log = run(exe, out, bounds_frames,
                                 {"WHALE3D_TEST_BOUNDS": "1"}, "bounds")
    drag_ppm, drag_log = run(exe, out, 180,
                             {"WHALE3D_TEST_DRAG": "1"}, "drag")

    bw, bh, bp = read_ppm(base_ppm)
    dw, dh, dp = read_ppm(dyn_ppm)
    if (bw, bh) != (dw, dh):
        raise SystemExit(f"FAIL: size changed {bw}x{bh} -> {dw}x{dh}")

    changed = 0
    for i in range(0, len(bp), 3):
        if (abs(bp[i] - dp[i]) > 8 or abs(bp[i + 1] - dp[i + 1]) > 8 or
                abs(bp[i + 2] - dp[i + 2]) > 8):
            changed += 1
    if changed < args.min_changed:
        raise SystemExit(f"FAIL: only {changed} changed pixels "
                         f"(need {args.min_changed})")

    def squash(log: str) -> float:
        m = re.search(r"Dynamics state:.*squash=([0-9.]+)", log)
        if not m:
            raise SystemExit("FAIL: no 'Dynamics state' line")
        return float(m.group(1))

    base_squash = squash(base_log)
    dyn_squash = squash(dyn_log)
    if abs(base_squash - 1.0) > 1e-4:
        raise SystemExit(f"FAIL: baseline squash={base_squash}")
    if dyn_squash >= 0.999:
        raise SystemExit(f"FAIL: impulse squash={dyn_squash}")

    def state(log: str) -> tuple[float, float, float, float]:
        m = re.search(
            r"Dynamics state:.*target=\(([-0-9.]+),([-0-9.]+)\) "
            r"x=([-0-9.]+) y=([-0-9.]+)", log)
        if not m:
            raise SystemExit("FAIL: no target/x/y in 'Dynamics state' line")
        return tuple(float(v) for v in m.groups())

    _, _, bp2 = read_ppm(base_ppm)
    _, _, bdp = read_ppm(bounds_ppm)
    bounds_changed = 0
    for i in range(0, len(bp2), 3):
        if (abs(bp2[i] - bdp[i]) > 8 or abs(bp2[i + 1] - bdp[i + 1]) > 8 or
                abs(bp2[i + 2] - bdp[i + 2]) > 8):
            bounds_changed += 1
    tx, ty, bx, by = state(bounds_log)
    if not (abs(tx + 0.34) < 1e-3 and abs(ty - 0.26) < 1e-3):
        raise SystemExit(f"FAIL: bounds target=({tx},{ty})")
    if abs(bx + 0.22) > 5e-3 or not (0.16 <= by <= 0.181):
        raise SystemExit(f"FAIL: bounds body=({bx},{by}) not at edge")
    if bounds_changed < args.min_changed:
        raise SystemExit(f"FAIL: bounds only {bounds_changed} changed pixels")

    dtx, dty, dx, dy = state(drag_log)
    if dtx < 0.20 or dx < 0.18:
        raise SystemExit(f"FAIL: drag target={dtx} body_x={dx}")

    print(f"PASS: {bw}x{bh} changed={changed} "
          f"base_squash={base_squash:.4f} impulse_squash={dyn_squash:.4f} "
          f"bounds_target=({tx:.3f},{ty:.3f}) bounds_body=({bx:.4f},{by:.4f}) "
          f"bounds_changed={bounds_changed} drag_target={dtx:.3f} "
          f"drag_body=({dx:.4f},{dy:.4f})")
    print(f"baseline={base_ppm}")
    print(f"impulse={dyn_ppm}")
    print(f"bounds={bounds_ppm}")
    print(f"drag={drag_ppm}")


if __name__ == "__main__":
    main()
