#!/usr/bin/env python3
"""Audit a GLB/VRM for route-B facial rig prerequisites.

Route B is a real facial rig (morph targets or face bones), not an atlas
overlay. This read-only tool answers the only question that matters before
art work starts: does the candidate file actually carry the data the renderer
would need?

It never opens a window, loads OpenGL, or writes to the model.
"""
from __future__ import annotations

import argparse
import json
import re
import struct
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
DEFAULT_OUT = ROOT / "docs/route-b-model-audit.json"
JSON_CHUNK = 0x4E4F534A
BIN_CHUNK = 0x004E4942
FACE_NODE_RE = re.compile(
    r"(face|jaw|eye|brow|mouth|cheek|tongue|lip|look|head)", re.I
)


def read_glb_json(path: Path) -> dict:
    raw = path.read_bytes()
    if len(raw) < 20:
        raise ValueError("file is too small for a GLB header")
    magic, version, length = struct.unpack_from("<4sII", raw, 0)
    if magic != b"glTF" or version != 2:
        raise ValueError(f"not a GLB 2.0 file: magic={magic!r} version={version}")
    offset = 12
    while offset < min(len(raw), length):
        chunk_len, chunk_type = struct.unpack_from("<II", raw, offset)
        data = raw[offset + 8: offset + 8 + chunk_len]
        if chunk_type == JSON_CHUNK:
            return json.loads(data.decode("utf-8"))
        offset += 8 + chunk_len
    raise ValueError("JSON chunk not found")


def target_names(mesh: dict) -> list[str]:
    names: list[str] = []
    extras = mesh.get("extras") or {}
    names.extend(str(x) for x in (extras.get("targetNames") or []))
    for prim in mesh.get("primitives") or []:
        pextras = prim.get("extras") or {}
        for name in pextras.get("targetNames") or []:
            if name not in names:
                names.append(str(name))
    return names


def audit(path: Path) -> dict:
    doc = read_glb_json(path)
    meshes = doc.get("meshes") or []
    nodes = doc.get("nodes") or []
    skins = doc.get("skins") or []
    vrm = (doc.get("extensions") or {}).get("VRM") or {}
    morph_primitives = 0
    morph_targets = 0
    all_target_names: list[str] = []
    for mesh in meshes:
        all_target_names.extend(target_names(mesh))
        for prim in mesh.get("primitives") or []:
            count = len(prim.get("targets") or [])
            if count:
                morph_primitives += 1
                morph_targets += count
    face_nodes = [n.get("name", "") for n in nodes
                  if FACE_NODE_RE.search(str(n.get("name", "")))]
    face_joints: list[str] = []
    for skin in skins:
        for index in skin.get("joints") or []:
            if index >= len(nodes):
                continue
            name = str(nodes[index].get("name", ""))
            if name and FACE_NODE_RE.search(name) and name not in face_joints:
                face_joints.append(name)
    groups = ((vrm.get("blendShapeMaster") or {}).get("blendShapeGroups") or [])
    presets = sorted({str(g.get("presetName", "")) for g in groups
                      if g.get("presetName")})
    custom = sorted({str(g.get("name", "")) for g in groups
                     if not g.get("presetName") and g.get("name")})
    result = {
        "path": str(path),
        "bytes": path.stat().st_size,
        "asset_version": (doc.get("asset") or {}).get("version"),
        "generator": (doc.get("asset") or {}).get("generator"),
        "meshes": len(meshes),
        "primitives": sum(len(m.get("primitives") or []) for m in meshes),
        "nodes": len(nodes),
        "skins": len(skins),
        "skin_joints": sum(len(s.get("joints") or []) for s in skins),
        "morph_primitives": morph_primitives,
        "morph_targets": morph_targets,
        "target_names": all_target_names,
        "face_nodes": face_nodes,
        "face_joints": face_joints,
        "vrm_version": vrm.get("meta", {}).get("version") or vrm.get("version"),
        "vrm_blend_shape_groups": len(groups),
        "vrm_presets": presets,
        "vrm_custom_shapes": custom,
        "route_b_ready": bool(morph_targets >= 4 and (face_joints or morph_targets >= 8)),
        "checks": {
            "has_morph_targets": morph_targets >= 4,
            "has_face_bones": bool(face_joints),
            "has_eye_or_jaw_bones": bool([n for n in face_nodes
                                          if re.search(r"eye|jaw|brow|mouth", n, re.I)]),
            "has_vrm_expressions": len(groups) >= 4,
        },
    }
    return result


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("model", type=Path)
    parser.add_argument("--json-out", type=Path, default=DEFAULT_OUT)
    args = parser.parse_args()
    result = audit(args.model)
    args.json_out.parent.mkdir(parents=True, exist_ok=True)
    args.json_out.write_text(json.dumps(result, ensure_ascii=False, indent=2) + "\n",
                             encoding="utf-8")
    print(json.dumps(result, ensure_ascii=False, indent=2))
    print(f"json={args.json_out}")
    return 0 if result["route_b_ready"] else 1


if __name__ == "__main__":
    raise SystemExit(main())
