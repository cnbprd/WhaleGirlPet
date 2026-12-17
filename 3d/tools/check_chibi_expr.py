#!/usr/bin/env python3
"""Sanity-check the Q-form expression GLB before cooking.

Catches the two failures we already hit:
  * a morph target that moves vertices far outside the part (world/local mixup);
  * primitives carrying a different number of targets than the 11 ARKit names.

This reads the GLB directly; it does not need Blender.
"""
from __future__ import annotations

import argparse
import hashlib
import json
import math
import struct
from pathlib import Path

EXPECTED = (
    "EyeBlinkLeft", "EyeBlinkRight", "EyeSquintLeft", "EyeSquintRight",
    "CheekSquintLeft", "CheekSquintRight",
    "MouthSmileLeft", "MouthSmileRight", "MouthFrownLeft", "MouthFrownRight",
    "MouthClose",
)
JSON_CHUNK = 0x4E4F534A
BIN_CHUNK = 0x004E4942


def load_glb(path: Path):
    blob = path.read_bytes()
    magic, version, total = struct.unpack_from("<III", blob, 0)
    if magic != 0x46546C67 or version != 2 or total != len(blob):
        raise ValueError(f"not a complete GLB2: {path}")
    offset = 12
    doc = None
    bin_chunk = None
    while offset < total:
        length, kind = struct.unpack_from("<II", blob, offset)
        data = blob[offset + 8:offset + 8 + length]
        if kind == JSON_CHUNK:
            doc = json.loads(data.decode("utf-8"))
        elif kind == BIN_CHUNK:
            bin_chunk = data
        offset += 8 + length
    if doc is None or bin_chunk is None:
        raise ValueError("GLB is missing JSON or BIN chunk")
    return doc, bin_chunk


def read_vec3(doc, blob: bytes, index: int):
    acc = doc["accessors"][index]
    if acc.get("componentType") != 5126 or acc.get("type") != "VEC3":
        raise ValueError(f"accessor {index} is not float VEC3")
    count = acc["count"]
    out = [[0.0, 0.0, 0.0] for _ in range(count)]
    if "bufferView" in acc:
        view = doc["bufferViews"][acc["bufferView"]]
        start = view.get("byteOffset", 0) + acc.get("byteOffset", 0)
        stride = view.get("byteStride", 12)
        for i in range(count):
            out[i] = list(struct.unpack_from("<fff", blob, start + i * stride))
    sparse = acc.get("sparse")
    if sparse:
        idx = sparse["indices"]
        idx_view = doc["bufferViews"][idx["bufferView"]]
        idx_start = idx_view.get("byteOffset", 0) + idx.get("byteOffset", 0)
        idx_fmt = {5121: "<B", 5123: "<H", 5125: "<I"}[idx["componentType"]]
        idx_size = struct.calcsize(idx_fmt)
        val = sparse["values"]
        val_view = doc["bufferViews"][val["bufferView"]]
        val_start = val_view.get("byteOffset", 0) + val.get("byteOffset", 0)
        for n in range(sparse["count"]):
            target = struct.unpack_from(idx_fmt, blob, idx_start + n * idx_size)[0]
            if target >= count:
                raise ValueError(f"accessor {index}: sparse index {target} out of range")
            out[target] = list(struct.unpack_from("<fff", blob, val_start + n * 12))
    return out


def read_indices(doc, blob: bytes, index: int):
    acc = doc["accessors"][index]
    fmt = {5121: "<B", 5123: "<H", 5125: "<I"}.get(acc.get("componentType"))
    if fmt is None:
        raise ValueError(f"accessor {index} is not an unsigned index type")
    view = doc["bufferViews"][acc["bufferView"]]
    start = view.get("byteOffset", 0) + acc.get("byteOffset", 0)
    size = struct.calcsize(fmt)
    stride = view.get("byteStride", size)
    return [struct.unpack_from(fmt, blob, start + i * stride)[0]
            for i in range(acc["count"])]


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("glb", type=Path)
    parser.add_argument("--max-delta", type=float, default=0.25,
                        help="reject any morph displacement larger than this (model units)")
    parser.add_argument("--json-out", type=Path, default=None)
    args = parser.parse_args()

    doc, blob = load_glb(args.glb)
    meshes = doc.get("meshes", [])
    if len(meshes) != 1:
        raise SystemExit(f"expected exactly one mesh, got {len(meshes)}")
    mesh = meshes[0]
    names = tuple(mesh.get("extras", {}).get("targetNames", []))
    prims = mesh.get("primitives", [])
    errors = []
    if names != EXPECTED:
        errors.append(f"targetNames mismatch: {names}")
    if not prims:
        errors.append("mesh has no primitives")

    per_target = {name: 0.0 for name in EXPECTED}
    rows = []
    for pi, prim in enumerate(prims):
        targets = prim.get("targets", [])
        if len(targets) != len(EXPECTED):
            errors.append(f"primitive {pi}: {len(targets)} targets, expected {len(EXPECTED)}")
            continue
        base = read_vec3(doc, blob, prim["attributes"]["POSITION"])
        used = sorted(set(read_indices(doc, blob, prim["indices"]))) if "indices" in prim else list(range(len(base)))
        max_delta = 0.0
        finite = True
        for ti, target in enumerate(targets):
            if "POSITION" not in target:
                errors.append(f"primitive {pi} target {ti}: no POSITION")
                continue
            moved = read_vec3(doc, blob, target["POSITION"])
            if len(moved) != len(base):
                errors.append(f"primitive {pi} target {ti}: vertex count mismatch")
                continue
            local_max = 0.0
            for vi in used:
                # glTF morph target POSITION is already a displacement, not an
                # absolute position. Do not subtract the base accessor here.
                dx, dy, dz = moved[vi]
                if not all(math.isfinite(v) for v in (dx, dy, dz)):
                    finite = False
                    continue
                d = math.sqrt(dx * dx + dy * dy + dz * dz)
                if d > local_max:
                    local_max = d
            name = EXPECTED[ti]
            per_target[name] = max(per_target[name], local_max)
            max_delta = max(max_delta, local_max)
        if not finite:
            errors.append(f"primitive {pi}: non-finite morph displacement")
        if max_delta > args.max_delta:
            errors.append(f"primitive {pi}: max delta {max_delta:.4f} > {args.max_delta:.4f}")
        rows.append({
            "primitive": pi,
            "material": prim.get("material"),
            "vertices": len(base),
            "used_vertices": len(used),
            "unused_vertices": len(base) - len(used),
            "targets": len(targets),
            "max_delta": round(max_delta, 6),
        })

    report = {
        "glb": str(args.glb),
        "glb_sha256": hashlib.sha256(args.glb.read_bytes()).hexdigest().upper(),
        "target_names": list(names),
        "primitive_count": len(prims),
        "per_target_max_delta": {k: round(v, 6) for k, v in per_target.items()},
        "max_delta_observed": round(max(per_target.values()), 6),
        "primitives": rows,
        "max_delta_limit": args.max_delta,
        "ok": not errors,
        "errors": errors,
    }
    if args.json_out:
        args.json_out.parent.mkdir(parents=True, exist_ok=True)
        args.json_out.write_text(json.dumps(report, ensure_ascii=False, indent=2) + "\n",
                                 encoding="utf-8")
    print(json.dumps(report, ensure_ascii=False, indent=2))
    return 0 if not errors else 1


if __name__ == "__main__":
    raise SystemExit(main())
