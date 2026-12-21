#!/usr/bin/env python3
"""Validate a VRM/GLB against the dedicated whale-girl face contract.

The contract is intentionally data, not prose: 52 ARKit blendshape names,
project preset weights, a joint ceiling and the brow-visibility policy. This
tool answers the first hard question before a dedicated mesh is accepted:

    does the exported asset actually carry every required blendshape?

It is read-only. It does not open OpenGL, does not modify the asset, and does
not try to judge art quality from JSON. Brow visibility still needs the 0/±30
render matrix.
"""
from __future__ import annotations

import argparse
import json
from pathlib import Path

from inspect_face_rig import audit

ROOT = Path(__file__).resolve().parents[2]
DEFAULT_CONTRACT = ROOT / "docs" / "route-b-face-contract.json"
DEFAULT_OUT = ROOT / "docs" / "route-b-face-contract-check.json"


def load_contract(path: Path) -> dict:
    data = json.loads(path.read_text(encoding="utf-8"))
    required = [str(x) for x in data.get("required_targets") or []]
    if len(required) != 52:
        raise ValueError(f"contract must contain exactly 52 targets, got {len(required)}")
    if len(set(required)) != 52:
        raise ValueError("contract target names must be unique")
    return data


def check(model: Path, contract: dict) -> dict:
    found = audit(model)
    names = sorted({str(x) for x in found.get("target_names") or []})
    required = [str(x) for x in contract["required_targets"]]
    present = [x for x in required if x in names]
    missing = [x for x in required if x not in names]
    extra = [x for x in names if x not in required]
    presets = contract.get("project_presets") or {}
    preset_missing = {}
    for preset, weights in presets.items():
        need = [name for name in weights if name in required and name not in names]
        if need:
            preset_missing[preset] = need
    max_skin_joints = 0
    # inspect_face_rig keeps only aggregate skin_joints; read the raw doc for
    # the per-skin ceiling without duplicating the whole parser.
    from inspect_face_rig import read_glb_json
    doc = read_glb_json(model)
    max_skin_joints = max(
        [len(s.get("joints") or []) for s in (doc.get("skins") or [])] or [0]
    )
    pass_targets = not missing
    pass_joints = max_skin_joints <= int((contract.get("budget") or {}).get("joints_max", 64))
    result = {
        "model": str(model),
        "contract": str(DEFAULT_CONTRACT.relative_to(ROOT)),
        "targets_found": len(names),
        "targets_required": len(required),
        "present": present,
        "missing": missing,
        "extra": extra,
        "preset_missing": preset_missing,
        "max_skin_joints": max_skin_joints,
        "morph_targets": int(found.get("morph_targets") or 0),
        "pass_targets": pass_targets,
        "pass_joints": pass_joints,
        "pass": pass_targets and pass_joints and not preset_missing,
        "brow_policy": contract.get("brow_policy"),
        "note": "pass_targets/pass_joints only; brow occlusion and expression readability require the 0/±30 render matrix",
    }
    return result


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("model", type=Path)
    parser.add_argument("--contract", type=Path, default=DEFAULT_CONTRACT)
    parser.add_argument("--out", type=Path, default=DEFAULT_OUT)
    args = parser.parse_args()
    contract = load_contract(args.contract)
    result = check(args.model, contract)
    args.out.parent.mkdir(parents=True, exist_ok=True)
    args.out.write_text(json.dumps(result, ensure_ascii=False, indent=2) + "\n",
                        encoding="utf-8")
    print(json.dumps(result, ensure_ascii=False, indent=2))
    print(f"json={args.out}")
    return 0 if result["pass"] else 1


if __name__ == "__main__":
    raise SystemExit(main())
