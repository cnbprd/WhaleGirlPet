#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Wrap the chibi GLB into a minimal VRM 1.0 container.

The Blender export owns mesh/skin/armature.  This script only adds the VRM
humanoid map and spring chains that the WhaleGirl3DEngine cook step reads.
"""
from __future__ import annotations

import json
import os
import struct
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
SRC = Path(os.environ.get("CHIBI_GLB", str(ROOT / "build" / "qform" / "whale_girl_chibi.glb")))
DST = Path(os.environ.get("CHIBI_VRM", str(ROOT / "build" / "qform" / "whale_girl_chibi.vrm")))

JSON_CHUNK = 0x4E4F534A
BIN_CHUNK = 0x004E4942

HUMAN = {
    "hips": "hips",
    "spine": "spine",
    "chest": "chest",
    "neck": "neck",
    "head": "head",
    "leftShoulder": "leftShoulder",
    "leftUpperArm": "leftUpperArm",
    "leftLowerArm": "leftLowerArm",
    "leftHand": "leftHand",
    "rightShoulder": "rightShoulder",
    "rightUpperArm": "rightUpperArm",
    "rightLowerArm": "rightLowerArm",
    "rightHand": "rightHand",
    "leftUpperLeg": "leftUpperLeg",
    "leftLowerLeg": "leftLowerLeg",
    "leftFoot": "leftFoot",
    "rightUpperLeg": "rightUpperLeg",
    "rightLowerLeg": "rightLowerLeg",
    "rightFoot": "rightFoot",
}

SPRINGS = [
    ("tail", ["tail1", "tail2", "tail3"], 0.80, 0.42, 0.03),
    ("hair.L", ["hair.L1", "hair.L2"], 0.90, 0.35, 0.02),
    ("hair.R", ["hair.R1", "hair.R2"], 0.90, 0.35, 0.02),
]


def read_glb(path: Path):
    data = path.read_bytes()
    magic, version, length = struct.unpack_from("<III", data, 0)
    if magic != 0x46546C67 or version != 2 or length != len(data):
        raise ValueError("not a GLB 2.0 file")
    chunks = []
    off = 12
    while off < length:
        clen, ctype = struct.unpack_from("<II", data, off)
        payload = data[off + 8:off + 8 + clen]
        chunks.append((ctype, payload))
        off += 8 + clen
    json_chunk = next(p for ctype, p in chunks if ctype == JSON_CHUNK)
    bin_chunks = [p for ctype, p in chunks if ctype == BIN_CHUNK]
    return json.loads(json_chunk.decode("utf-8")), (bin_chunks[0] if bin_chunks else b"")


def write_glb(gltf: dict, bin_data: bytes) -> bytes:
    json_bytes = json.dumps(gltf, ensure_ascii=False, separators=(",", ":")).encode("utf-8")
    json_bytes += b" " * ((-len(json_bytes)) % 4)
    bin_bytes = bin_data + b"\x00" * ((-len(bin_data)) % 4)
    chunks = [(JSON_CHUNK, json_bytes)]
    if bin_data:
        chunks.append((BIN_CHUNK, bin_bytes))
    total = 12 + sum(8 + len(p) for _, p in chunks)
    out = bytearray(struct.pack("<III", 0x46546C67, 2, total))
    for ctype, payload in chunks:
        out += struct.pack("<II", len(payload), ctype)
        out += payload
    return bytes(out)


def main() -> int:
    gltf, bin_data = read_glb(SRC)
    nodes = gltf.get("nodes", [])
    by_name = {n.get("name"): i for i, n in enumerate(nodes)}
    missing = [name for name in HUMAN.values() if name not in by_name]
    if missing:
        raise SystemExit(f"missing humanoid nodes: {missing}")

    gltf.setdefault("extensionsUsed", [])
    for ext in ("VRMC_vrm", "VRMC_springBone"):
        if ext not in gltf["extensionsUsed"]:
            gltf["extensionsUsed"].append(ext)

    exts = gltf.setdefault("extensions", {})
    exts["VRMC_vrm"] = {
        "specVersion": "1.0",
        "meta": {
            "name": "WhaleGirl Chibi",
            "version": "0.1",
            "authors": ["cnbprd"],
            "licenseUrl": "https://github.com/cnbprd/WhaleGirlPet/blob/main/LICENSE-SCOPE.md",
            "avatarPermission": "onlyAuthor",
            "commercialUsage": "personalNonProfit",
        },
        "humanoid": {
            "humanBones": {
                bone: {"node": by_name[name]}
                for bone, name in HUMAN.items()
            }
        },
    }
    exts["VRMC_springBone"] = {
        "specVersion": "1.0",
        "colliders": [],
        "springs": [
            {
                "name": name,
                "joints": [by_name[j] for j in joints],
                "stiffness": stiffness,
                "gravityPower": gravity,
                "gravityDir": {"x": 0.0, "y": -1.0, "z": 0.0},
                "dragForce": drag,
                "hitRadius": 0.02,
            }
            for name, joints, stiffness, drag, gravity in SPRINGS
        ],
    }

    DST.write_bytes(write_glb(gltf, bin_data))
    print(f"WROTE {DST} ({DST.stat().st_size} bytes), nodes={len(nodes)}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
