# -*- coding: utf-8 -*-
"""v102: gold trim band on the navy skirt hem. Built by clipping the original pleated hem triangles at y=0.764,
offsetting along the interpolated surface normal by 6mm, appended to prim0 (material6, gold cell2)."""
import json, struct
import numpy as np

SRC = r"F:\WhaleGirlPet\3d\assets\models\whale_girl_b1_maid_v101_cuff_frill.vrm"
DST = r"F:\WhaleGirlPet\3d\assets\models\whale_girl_b1_maid_v102_skirt_gold.vrm"
b = open(SRC, "rb").read(); off = 12
jl, jt = struct.unpack_from("<I4s", b, off); j = json.loads(b[off + 8: off + 8 + jl]); bo = off + 8 + jl
bl, bt = struct.unpack_from("<I4s", b, bo); bn = bytearray(b[bo + 8: bo + 8 + bl])
CT = {5126: "<f4", 5123: "<u2", 5121: "u1", 5125: "<u4"}; NC = {"VEC3": 3, "VEC2": 2, "SCALAR": 1, "VEC4": 4}

def acc(ai):
    a = j["accessors"][ai]; bv = j["bufferViews"][a["bufferView"]]; n = NC[a["type"]]; o = bv.get("byteOffset", 0) + a.get("byteOffset", 0)
    return np.frombuffer(bytes(bn), dtype=CT[a["componentType"]], count=a["count"] * n, offset=o).reshape(a["count"], n).copy()

def add_acc(arr, ctype, atype, minmax=False):
    while len(bn) % 4:
        bn.append(0)
    o = len(bn); raw = arr.tobytes(); bn.extend(raw)
    j["bufferViews"].append({"buffer": 0, "byteOffset": o, "byteLength": len(raw)})
    a = {"bufferView": len(j["bufferViews"]) - 1, "componentType": ctype, "count": int(len(arr)), "type": atype}
    if minmax:
        a["min"] = arr.min(0).tolist(); a["max"] = arr.max(0).tolist()
    j["accessors"].append(a); return len(j["accessors"]) - 1

mi = 6
node = [n for n in j["nodes"] if n.get("mesh") == mi][0]
tr = np.array(node.get("translation", [0, 0, 0]), float)
pr = j["meshes"][mi]["primitives"][0]
P = acc(pr["attributes"]["POSITION"]).astype(float) + tr
U = acc(pr["attributes"]["TEXCOORD_0"])
I = acc(pr["indices"]).ravel().reshape(-1, 3)
Jt = acc(pr["attributes"]["JOINTS_0"]); Wt = acc(pr["attributes"]["WEIGHTS_0"])
Nall = acc(pr["attributes"]["NORMAL"]).astype(float)
assert j["accessors"][pr["attributes"]["JOINTS_0"]]["componentType"] == 5121
assert j["accessors"][pr["indices"]]["componentType"] == 5123

hem = np.where((P[:, 1] > 0.68) & (P[:, 1] < 0.75))[0]
top = np.where((P[:, 1] > 0.88) & (P[:, 1] < 0.92))[0]
tri = I[np.isin(I, hem.tolist()).any(1) & np.isin(I, top.tolist()).any(1)]
print("hem tris", len(tri), "y range", P[hem, 1].min().round(3), P[hem, 1].max().round(3), "top", P[top, 1].min().round(3), P[top, 1].max().round(3))

Y_LO = 0.742
Y_HI = 0.788
OFFS = 0.006

def full_w(ji, wi):
    w = np.zeros(112, float)
    for k in range(4): w[int(ji[k])] += float(wi[k])
    return w

def w_to4(w):
    idx = np.argsort(-w)[:4]; idx = idx[w[idx] > 1e-6]
    ww = w[idx] / w[idx].sum()
    J4 = np.zeros(4, np.uint8); J4[:len(idx)] = idx
    W4 = np.zeros(4, "<f4"); W4[:len(idx)] = ww
    return J4, W4

def interp(v1, v2, t):
    p = v1[0] * (1 - t) + v2[0] * t
    n = v1[1] * (1 - t) + v2[1] * t
    w = v1[2] * (1 - t) + v2[2] * t
    return (p, n, w)

Pw = []; Nw = []; Jw = []; Ww = []
tris_out = []
for T in tri:
    verts = []
    for vid in T:
        verts.append((P[vid].copy(), Nall[vid].copy(), full_w(Jt[vid], Wt[vid])))
    # clip polygon to Y_LO <= y <= Y_HI
    def clip(poly, bound, keep_le):
        out = []
        n = len(poly)
        for k in range(n):
            a = poly[k]; b_ = poly[(k + 1) % n]
            ya = a[0][1]; yb = b_[0][1]
            ina = (ya <= bound) if keep_le else (ya >= bound)
            inb = (yb <= bound) if keep_le else (yb >= bound)
            if ina: out.append(a)
            if ina != inb:
                t = (bound - ya) / (yb - ya)
                out.append(interp(a, b_, t))
        return out
    out = clip(verts, Y_HI, True)
    if len(out) >= 3: out = clip(out, Y_LO, False)
    if len(out) < 3:
        continue
    base = len(Pw)
    for (p, n, w) in out:
        ln = np.linalg.norm(n)
        nn = n / ln if ln > 1e-9 else np.array([0.0, 0.0, 1.0])
        Pw.append(p + nn * OFFS); Nw.append(nn)
        j4, w4 = w_to4(w); Jw.append(j4); Ww.append(w4)
    for k in range(1, len(out) - 1):
        tris_out += [base, base + k, base + k + 1]

Pv_world = np.array(Pw); Nv = np.array(Nw, "<f4"); Iw = np.array(tris_out, "<u2")
Jv = np.array(Jw, np.uint8); Wv = np.array(Ww, "<f4")
Uv = np.tile(np.array([[0.15625, 0.5]], "<f4"), (len(Pv_world), 1))
print("gold band verts", len(Pv_world), "tris", len(Iw) // 3, "y", Pv_world[:, 1].min().round(3), Pv_world[:, 1].max().round(3), "x±", np.abs(Pv_world[:, 0]).max().round(3))

# append to prim0
base_n = len(P)
P_old = acc(pr["attributes"]["POSITION"]).astype("<f4")
N_old = acc(pr["attributes"]["NORMAL"]).astype("<f4")
U_old = acc(pr["attributes"]["TEXCOORD_0"]).astype("<f4")
J_old = acc(pr["attributes"]["JOINTS_0"]).astype("<u1")
W_old = acc(pr["attributes"]["WEIGHTS_0"]).astype("<f4")
I_old = acc(pr["indices"]).reshape(-1).astype("<u2")
Pv = (Pv_world - tr).astype("<f4")
pr["attributes"]["POSITION"] = add_acc(np.concatenate([P_old, Pv]), 5126, "VEC3", True)
pr["attributes"]["NORMAL"] = add_acc(np.concatenate([N_old, Nv]), 5126, "VEC3")
pr["attributes"]["TEXCOORD_0"] = add_acc(np.concatenate([U_old, Uv]), 5126, "VEC2")
pr["attributes"]["JOINTS_0"] = add_acc(np.concatenate([J_old, Jv]), 5121, "VEC4")
pr["attributes"]["WEIGHTS_0"] = add_acc(np.concatenate([W_old, Wv]), 5126, "VEC4")
pr["indices"] = add_acc(np.concatenate([I_old, Iw + base_n]).astype("<u2"), 5123, "SCALAR")
print("prim0:", base_n, "+", len(Pv), "verts; prims", len(j["meshes"][mi]["primitives"]))

j["buffers"][0]["byteLength"] = len(bn)
js = json.dumps(j, separators=(",", ":"), ensure_ascii=False).encode("utf-8"); js += b" " * ((4 - len(js) % 4) % 4)
tot = 12 + 8 + len(js) + 8 + len(bn)
out = struct.pack("<4sII", b"glTF", 2, tot) + struct.pack("<I4s", len(js), b"JSON") + js + struct.pack("<I4s", len(bn), b"BIN\x00") + bytes(bn)
open(DST, "wb").write(out)
print("wrote", DST, len(out))