# -*- coding: utf-8 -*-
"""vrm_lint.py — structural sanity check for GLB/VRM assets (accessor bounds, attribute counts, weights, joint indices, index range).
Usage: python 3d/tools/vrm_lint.py <model.vrm|glb> [...]
Exit code 0 if all clean; 1 otherwise."""
import json, struct, sys
import numpy as np

CT = {5120: ("<i1", 1), 5121: ("u1", 1), 5122: ("<i2", 2), 5123: ("<u2", 2), 5125: ("<u4", 4), 5126: ("<f4", 4)}
NC = {"SCALAR": 1, "VEC2": 2, "VEC3": 3, "VEC4": 4, "MAT2": 4, "MAT3": 9, "MAT4": 16}

def load(path):
    b = open(path, "rb").read()
    magic, ver, total = struct.unpack_from("<4sII", b, 0)
    if magic != b"glTF": raise ValueError("not glb")
    off = 12; js = None; bin_ = None
    while off < total:
        ln, typ = struct.unpack_from("<I4s", b, off); data = b[off + 8: off + 8 + ln]; off += 8 + ln
        if typ == b"JSON": js = json.loads(data)
        elif typ == b"BIN\x00": bin_ = data
    return js, bin_

def arr(j, bin_, ai):
    a = j["accessors"][ai]; bv = j["bufferViews"][a["bufferView"]]
    dt, sz = CT[a["componentType"]]; n = NC[a["type"]]
    stride = bv.get("byteStride") or n * sz
    base = bv.get("byteOffset", 0) + a.get("byteOffset", 0)
    if stride == n * sz:
        need = a["count"] * n * sz
        if base + need > len(bin_): raise ValueError("accessor %d overruns BIN" % ai)
        return np.frombuffer(bin_, dtype=dt, count=a["count"] * n, offset=base).reshape(a["count"], n)
    out = np.zeros((a["count"], n), dtype=dt)
    for i in range(a["count"]):
        out[i] = np.frombuffer(bin_, dtype=dt, count=n, offset=base + i * stride)
    return out

def lint(path):
    j, bin_ = load(path); errs = []; nprim = 0; ntri = 0
    nodes = j.get("nodes", []); joints = j.get("skins", [{}])[0].get("joints", [])
    for mi, m in enumerate(j.get("meshes", [])):
        for pi, pr in enumerate(m.get("primitives", [])):
            nprim += 1; at = pr["attributes"]; tag = "mesh%d prim%d" % (mi, pi)
            try:
                P = arr(j, bin_, at["POSITION"]); nv = len(P)
                if not np.isfinite(P).all(): errs.append(tag + ": non-finite POSITION")
                cnt = {k: j["accessors"][v]["count"] for k, v in at.items()}
                for k, c in cnt.items():
                    if c != nv: errs.append(tag + ": %s count %d != POSITION %d" % (k, c, nv))
                for k in ("NORMAL", "TEXCOORD_0", "JOINTS_0", "WEIGHTS_0"):
                    if k in at:
                        v = arr(j, bin_, at[k]).astype(float)
                        if not np.isfinite(v).all(): errs.append(tag + ": non-finite " + k)
                if "JOINTS_0" in at:
                    A = j["accessors"][at["JOINTS_0"]]
                    if A["type"] != "VEC4": errs.append(tag + ": JOINTS_0 type %s != VEC4" % A["type"])
                    J = arr(j, bin_, at["JOINTS_0"]).astype(int)
                    if J.max() >= len(joints): errs.append(tag + ": joint index %d >= %d" % (J.max(), len(joints)))
                if "WEIGHTS_0" in at:
                    W = arr(j, bin_, at["WEIGHTS_0"]).astype(float)
                    rs = W.sum(1)
                    if not np.allclose(rs, 1.0, atol=3e-3): errs.append(tag + ": weight rowsum %.4f..%.4f" % (rs.min(), rs.max()))
                A = j["accessors"][pr["indices"]]; nl = A["count"]
                if nl % 3: errs.append(tag + ": index count %d not multiple of 3" % nl)
                idx = arr(j, bin_, pr["indices"]).ravel()
                if idx.max() >= nv: errs.append(tag + ": index max %d >= verts %d" % (idx.max(), nv))
                ntri += nl // 3
                for ai in set(at.values()) | {pr["indices"]}:
                    A2 = j["accessors"][ai]; bv = j["bufferViews"][A2["bufferView"]]
                    dt, sz = CT[A2["componentType"]]; need = A2["count"] * NC[A2["type"]] * sz
                    if bv.get("byteOffset", 0) + bv["byteLength"] > len(bin_): errs.append(tag + ": bufferView overrun acc %d" % ai)
                    if "byteStride" not in bv and need != bv["byteLength"]: errs.append(tag + ": acc %d needs %d bytes but bufferView has %d" % (ai, need, bv["byteLength"]))
            except Exception as e:
                errs.append(tag + ": " + repr(e))
    print("%s | meshes=%d prims=%d tris=%d joints=%d morphs=%d | %s" % (
        path, len(j.get("meshes", [])), nprim, ntri, len(joints),
        sum(len(m.get("extras", {}).get("targetNames", [])) for m in j.get("meshes", [])),
        "OK" if not errs else "FAIL(%d)" % len(errs)))
    for e in errs: print("   ", e)
    return not errs

if __name__ == "__main__":
    ok = True
    for p in sys.argv[1:]: ok = lint(p) and ok
    sys.exit(0 if ok else 1)