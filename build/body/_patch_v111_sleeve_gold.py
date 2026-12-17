# -*- coding: utf-8 -*-
"""v111: add a gold trim band overlaid on the navy sleeve near each wrist (prim0, joints 50/69), 2.8mm outside the cloth."""
import json, struct
import numpy as np

SRC = r"F:\WhaleGirlPet\3d\assets\models\whale_girl_b1_maid_v110_headdress_tier.vrm"
DST = r"F:\WhaleGirlPet\3d\assets\models\whale_girl_b1_maid_v111_sleeve_gold.vrm"
b = open(SRC, "rb").read(); off = 12
jl = struct.unpack_from("<I", b, off)[0]; j = json.loads(b[off + 8: off + 8 + jl]); bo = off + 8 + jl
bl = struct.unpack_from("<I", b, bo)[0]; bn = bytearray(b[bo + 8: bo + 8 + bl])
CT = {5126: "<f4", 5123: "<u2", 5121: "u1", 5125: "<u4"}; NC = {"VEC3": 3, "VEC2": 2, "SCALAR": 1, "VEC4": 4}

def acc(ai):
    a = j["accessors"][ai]; bv = j["bufferViews"][a["bufferView"]]; n = NC[a["type"]]; o = bv.get("byteOffset", 0) + a.get("byteOffset", 0)
    return np.frombuffer(bytes(bn), dtype=CT[a["componentType"]], count=a["count"] * n, offset=o).reshape(a["count"], n).copy()

def add_acc(arr, ctype, atype, minmax=False):
    while len(bn) % 4: bn.append(0)
    o = len(bn); raw = arr.tobytes(); bn.extend(raw)
    j["bufferViews"].append({"buffer": 0, "byteOffset": o, "byteLength": len(raw)})
    a = {"bufferView": len(j["bufferViews"]) - 1, "componentType": ctype, "count": int(len(arr)), "type": atype}
    if minmax: a["min"] = arr.min(0).tolist(); a["max"] = arr.max(0).tolist()
    j["accessors"].append(a); return len(j["accessors"]) - 1

mi = 6; node = [n for n in j["nodes"] if n.get("mesh") == mi][0]; tr = np.array(node.get("translation", [0, 0, 0]), float)
pr = j["meshes"][mi]["primitives"][0]; at = pr["attributes"]
P = acc(at["POSITION"]).astype(float) + tr; N = acc(at["NORMAL"]).astype(float); U = acc(at["TEXCOORD_0"]); Jt = acc(at["JOINTS_0"]); W = acc(at["WEIGHTS_0"]).astype("<f4")
I = acc(pr["indices"]).ravel().reshape(-1, 3).astype(int)
jd = j["accessors"][at["JOINTS_0"]]["componentType"]; idd = j["accessors"][pr["indices"]]["componentType"]
print("prim0:", len(P), "v", len(I), "tri Jdtype", jd, "idx dtype", idd)
assert jd == 5121 and idd == 5123

C0 = np.array([0.458, 1.2735, 0.102]); d = np.array([0.958, 0.159, -0.240]); d /= np.linalg.norm(d)
LMIN, LMAX = -0.050, -0.014
OFF = 0.0028
sels = []
for jid, Cc, dd in [(50, C0, d), (69, C0 * np.array([-1, 1, 1]), d * np.array([-1, 1, 1]))]:
    is_sel = (Jt[:, 0] == jid) & (np.abs(U[:, 0] - 0.03125) < 0.01)
    tri = is_sel[I].all(1); T = I[tri]; cen = P[T].mean(1); l = (cen - Cc) @ dd
    sel = T[(l >= LMIN) & (l <= LMAX)]
    # also require all three verts inside the same axis range to avoid straddling big tris
    lv = (P[sel] - Cc) @ dd; ok = (lv.min(1) >= LMIN - 0.015) & (lv.max(1) <= LMAX + 0.015)
    sel = sel[ok]
    print("joint", jid, "overlay tris", len(sel), "l span %.3f..%.3f" % (lv[ok].min(), lv[ok].max()))
    sels.append(sel)

allT = np.concatenate(sels, 0)
nv = len(allT) * 3
Pn = np.zeros((nv, 3)); Nn = np.zeros((nv, 3)); Jn = np.zeros((nv, 4), "<u1"); Wn = np.zeros((nv, 4), "<f4")
for k, t in enumerate(allT):
    for m_ in range(3):
        vi = t[m_]; Pn[3 * k + m_] = P[vi] + N[vi] * OFF; Nn[3 * k + m_] = N[vi]; Jn[3 * k + m_] = Jt[vi]; Wn[3 * k + m_] = W[vi]
Un = np.tile(np.array([[0.15625, 0.5]], "<f4"), (nv, 1))
In = (np.arange(nv) + len(P)).astype("<u2")
print("overlay verts", nv, "tris", len(allT), "bbox x %.3f..%.3f y %.3f..%.3f z %.3f..%.3f" % (Pn[:, 0].min(), Pn[:, 0].max(), Pn[:, 1].min(), Pn[:, 1].max(), Pn[:, 2].min(), Pn[:, 2].max()))

Pv = np.concatenate([P, Pn]).astype("<f4"); Nv = np.concatenate([N, Nn]).astype("<f4"); Uv = np.concatenate([U, Un]).astype("<f4")
Jv = np.concatenate([Jt, Jn]).astype("<u1"); Wv = np.concatenate([W, Wn]).astype("<f4")
Iv = np.concatenate([I.ravel().astype("<u2"), In])
at["POSITION"] = add_acc((Pv - tr).astype("<f4"), 5126, "VEC3", True)
at["NORMAL"] = add_acc(Nv, 5126, "VEC3")
at["TEXCOORD_0"] = add_acc(Uv, 5126, "VEC2")
at["JOINTS_0"] = add_acc(Jv, 5121, "VEC4")
at["WEIGHTS_0"] = add_acc(Wv, 5126, "VEC4")
pr["indices"] = add_acc(Iv.ravel(), 5123, "SCALAR")
print("prim0 after:", len(Pv), "v", len(Iv) // 3, "tri")

j["buffers"][0]["byteLength"] = len(bn)
js = json.dumps(j, separators=(",", ":"), ensure_ascii=False).encode("utf-8"); js += b" " * ((4 - len(js) % 4) % 4)
tot = 12 + 8 + len(js) + 8 + len(bn)
open(DST, "wb").write(struct.pack("<4sII", b"glTF", 2, tot) + struct.pack("<I4s", len(js), b"JSON") + js + struct.pack("<I4s", len(bn), b"BIN\x00") + bytes(bn))
print("wrote", DST)