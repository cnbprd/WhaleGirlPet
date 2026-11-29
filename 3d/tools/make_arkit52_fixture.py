#!/usr/bin/env python3
"""Create a minimal GLB carrying the 52 ARKit target names.

This is a wiring fixture, not art: one quad, one primitive, 52 morph targets
with zero deltas (one vertex nudged so the buffer is not all-zero). It answers
the narrow question "does the dedicated rebuild's naming contract survive the
loader before a mesh exists?" without pretending to be a face.
"""
from __future__ import annotations

import json
import struct
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
OUT = ROOT / "build" / "route_b" / "arkit52_fixture.glb"
TARGETS = [
    "BrowDownLeft", "BrowDownRight", "BrowInnerUp", "BrowOuterUpLeft",
    "BrowOuterUpRight", "CheekPuff", "CheekSquintLeft", "CheekSquintRight",
    "EyeBlinkLeft", "EyeBlinkRight", "EyeLookDownLeft", "EyeLookDownRight",
    "EyeLookInLeft", "EyeLookInRight", "EyeLookOutLeft", "EyeLookOutRight",
    "EyeLookUpLeft", "EyeLookUpRight", "EyeSquintLeft", "EyeSquintRight",
    "EyeWideLeft", "EyeWideRight", "JawForward", "JawLeft", "JawRight",
    "JawOpen", "MouthClose", "MouthFunnel", "MouthPucker", "MouthLeft",
    "MouthRight", "MouthSmileLeft", "MouthSmileRight", "MouthFrownLeft",
    "MouthFrownRight", "MouthDimpleLeft", "MouthDimpleRight",
    "MouthStretchLeft", "MouthStretchRight", "MouthRollLower",
    "MouthRollUpper", "MouthShrugLower", "MouthShrugUpper",
    "MouthPressLeft", "MouthPressRight", "MouthLowerDownLeft",
    "MouthLowerDownRight", "MouthUpperUpLeft", "MouthUpperUpRight",
    "NoseSneerLeft", "NoseSneerRight", "TongueOut",
]


def align4(b: bytearray) -> None:
    while len(b) % 4:
        b.append(0)


def main() -> int:
    if len(TARGETS) != 52 or len(set(TARGETS)) != 52:
        raise SystemExit("target list is not 52 unique names")
    buf = bytearray()
    views = []
    accessors = []

    def view(data: bytes) -> int:
        align4(buf)
        offset = len(buf)
        buf.extend(data)
        views.append({"buffer": 0, "byteOffset": offset, "byteLength": len(data)})
        return len(views) - 1

    def accessor(component, count, ctype, view_idx, minv=None, maxv=None) -> int:
        a = {"bufferView": view_idx, "componentType": component,
             "count": count, "type": ctype}
        if minv is not None:
            a["min"] = minv
            a["max"] = maxv
        accessors.append(a)
        return len(accessors) - 1

    # Quad positions.
    pos = [(0, 0, 0), (1, 0, 0), (1, 1, 0), (0, 1, 0)]
    pos_data = b"".join(struct.pack("<3f", *p) for p in pos)
    pos_view = view(pos_data)
    pos_acc = accessor(5126, 4, "VEC3", pos_view, [0, 0, 0], [1, 1, 0])
    # Indices.
    idx_data = struct.pack("<6H", 0, 1, 2, 0, 2, 3)
    idx_view = view(idx_data)
    idx_acc = accessor(5123, 6, "SCALAR", idx_view)
    # UVs.
    uv_data = struct.pack("<8f", 0, 0, 1, 0, 1, 1, 0, 1)
    uv_view = view(uv_data)
    uv_acc = accessor(5126, 4, "VEC2", uv_view)
    # 52 zero target accessors; one vertex has a 1 mm nudge on target 0.
    target_accs = []
    for ti in range(52):
        values = [(0.0, 0.0, 0.0)] * 4
        if ti == 0:
            values[1] = (0.001, 0.0, 0.0)
        data = b"".join(struct.pack("<3f", *v) for v in values)
        vi = view(data)
        target_accs.append(accessor(5126, 4, "VEC3", vi))

    doc = {
        "asset": {"version": "2.0", "generator": "whale3d arkit52 fixture"},
        "scene": 0,
        "scenes": [{"nodes": [0]}],
        "nodes": [{"mesh": 0, "name": "fixture_face"}],
        "meshes": [{
            "name": "fixture_face",
            "extras": {"targetNames": TARGETS},
            "primitives": [{
                "attributes": {"POSITION": pos_acc, "TEXCOORD_0": uv_acc},
                "indices": idx_acc,
                "targets": [{"POSITION": a} for a in target_accs],
            }],
        }],
        "bufferViews": views,
        "accessors": accessors,
        "buffers": [{"byteLength": len(buf)}],
    }
    # targets must point to a view whose target=0; fix target marker in GLB's
    # bufferView as well (done above via view(target=0)).
    json_bytes = json.dumps(doc, separators=(",", ":")).encode("utf-8")
    json_pad = json_bytes + b" " * ((4 - len(json_bytes) % 4) % 4)
    bin_pad = bytes(buf) + b"\0" * ((4 - len(buf) % 4) % 4)
    total = 12 + 8 + len(json_pad) + 8 + len(bin_pad)
    header = struct.pack("<4sII", b"glTF", 2, total)
    chunk_json = struct.pack("<II", len(json_pad), 0x4E4F534A) + json_pad
    chunk_bin = struct.pack("<II", len(bin_pad), 0x004E4942) + bin_pad
    OUT.parent.mkdir(parents=True, exist_ok=True)
    OUT.write_bytes(header + chunk_json + chunk_bin)
    print(OUT, OUT.stat().st_size, "targets", len(TARGETS))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
