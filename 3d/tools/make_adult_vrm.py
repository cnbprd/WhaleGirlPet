#!/usr/bin/env python3
"""给成人版 GLB 套一层最小 VRM 1.0（含 VRMC_springBone 弹簧链），按骨骼名字解析节点索引。

和旧版 make_whale_girl_vrm.py 的差别：旧版把节点索引写死（22/23…），只对老资产有效；
这里从 glTF 的 nodes 数组里按名字找，适配任意重导出的 GLB。
引擎侧只认两骨链（root/tip），所以每条链取「第 1 节 → 第 2 节」。
"""
from __future__ import annotations

import argparse
import json
import struct
from pathlib import Path

CHAINS = [
    # name, root bone, tip bone, stiffness, gravityPower, dragForce
    ("hair_back", "HairBack1", "HairBack2", 0.75, 0.10, 0.50),
    ("hair_side.L", "PigL1", "PigL2", 0.85, 0.12, 0.45),
    ("hair_side.R", "PigR1", "PigR2", 0.85, 0.12, 0.45),
    ("skirt", "Skirt1", "Skirt2", 0.60, 0.08, 0.55),
]

HUMAN_MAP = [
    ("hips", ("Hips",)),
    ("spine", ("Spine",)),
    ("chest", ("Spine1", "Spine2")),
    ("neck", ("Neck",)),
    ("head", ("Head",)),
    ("leftShoulder", ("LeftShoulder",)),
    ("leftUpperArm", ("LeftArm",)),
    ("leftLowerArm", ("LeftForeArm",)),
    ("leftHand", ("LeftHand",)),
    ("rightShoulder", ("RightShoulder",)),
    ("rightUpperArm", ("RightArm",)),
    ("rightLowerArm", ("RightForeArm",)),
    ("rightHand", ("RightHand",)),
    ("leftUpperLeg", ("LeftUpLeg", "LeftUpperLeg")),
    ("leftLowerLeg", ("LeftLeg", "LeftLowerLeg")),
    ("leftFoot", ("LeftFoot",)),
    ("rightUpperLeg", ("RightUpLeg", "RightUpperLeg")),
    ("rightLowerLeg", ("RightLeg", "RightLowerLeg")),
    ("rightFoot", ("RightFoot",)),
]


def split_glb(data: bytes):
    magic, version, length = struct.unpack_from("<III", data, 0)
    if magic != 0x46546C67 or version != 2 or length != len(data):
        raise ValueError("not a GLB 2.0 file")
    chunks, off = [], 12
    while off < length:
        clen, ctype = struct.unpack_from("<II", data, off)
        chunks.append((ctype, data[off + 8: off + 8 + clen]))
        off += 8 + clen
    js = next(p for c, p in chunks if c == 0x4E4F534A)
    bin_data = next((p for c, p in chunks if c == 0x004E4942), b"")
    return json.loads(js.decode("utf-8")), bin_data


def norm(name: str) -> str:
    return name.split(":")[-1].lower()


def find_node(nodes, want):
    for i, n in enumerate(nodes):
        nm = n.get("name", "")
        if norm(nm) == want.lower():
            return i
    return None


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("src")
    ap.add_argument("dst")
    a = ap.parse_args()
    src, dst = Path(a.src), Path(a.dst)
    gltf, bin_data = split_glb(src.read_bytes())
    nodes = gltf.get("nodes", [])

    exts = gltf.setdefault("extensions", {})
    used = gltf.setdefault("extensionsUsed", [])
    for e in ("VRMC_vrm", "VRMC_springBone"):
        if e not in used:
            used.append(e)

    human = {}
    for vrm_name, cands in HUMAN_MAP:
        for c in cands:
            idx = find_node(nodes, c)
            if idx is not None:
                human[vrm_name] = {"node": idx}
                break
    exts["VRMC_vrm"] = {
        "specVersion": "1.0",
        "meta": {"name": "WhaleGirlAdult", "version": "1.0", "authors": ["cnbprd"]},
        "humanoid": {"humanBones": human},
    }

    springs = []
    for name, root, tip, stiff, grav, drag in CHAINS:
        r, t = find_node(nodes, root), find_node(nodes, tip)
        if r is None or t is None:
            print(f"skip {name}: root={r} tip={t}")
            continue
        springs.append({
            "name": name, "joints": [r, t],
            "stiffness": stiff, "gravityPower": grav,
            "gravityDir": {"x": 0.0, "y": -1.0, "z": 0.0},
            "dragForce": drag, "hitRadius": 0.02,
        })
    exts["VRMC_springBone"] = {"specVersion": "1.0", "colliders": [], "springs": springs}

    js = json.dumps(gltf, ensure_ascii=False, separators=(",", ":")).encode("utf-8")
    js += b" " * ((-len(js)) % 4)
    bin_data += b"\x00" * ((-len(bin_data)) % 4)
    chunks = [(0x4E4F534A, js)]
    if bin_data:
        chunks.append((0x004E4942, bin_data))
    total = 12 + sum(8 + len(p) for _, p in chunks)
    out = bytearray(struct.pack("<III", 0x46546C67, 2, total))
    for ctype, payload in chunks:
        out += struct.pack("<II", len(payload), ctype) + payload
    dst.write_bytes(out)
    print(f"wrote {dst} ({len(out)} bytes)")
    print("human bones:", len(human), "springs:", [s["name"] for s in springs])
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
