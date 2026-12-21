# -*- coding: utf-8 -*-
"""v110: add a lower white scalloped lace tier (under-ruffle) beneath the maid headdress rim (mesh7 prim0)."""
import json, struct
import numpy as np

SRC = r"F:\WhaleGirlPet\3d\assets\models\whale_girl_b1_maid_v109_underscallop.vrm"
DST = r"F:\WhaleGirlPet\3d\assets\models\whale_girl_b1_maid_v110_headdress_tier.vrm"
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

mi = 7; node = [n for n in j["nodes"] if n.get("mesh") == mi][0]; tr = np.array(node.get("translation", [0, 0, 0]), float)
pr = j["meshes"][mi]["primitives"][0]; at = pr["attributes"]
P = acc(at["POSITION"]).astype(float) + tr; N = acc(at["NORMAL"]); U = acc(at["TEXCOORD_0"]); Jt = acc(at["JOINTS_0"]); W = acc(at["WEIGHTS_0"]); I = acc(pr["indices"]).ravel().reshape(-1, 3).astype(int)
jd = j["accessors"][at["JOINTS_0"]]["componentType"]; idd = j["accessors"][pr["indices"]]["componentType"]
print("prim0:", len(P), "v", len(I), "tri; J dtype", jd, "idx dtype", idd, "J0", Jt[0], "W0", W[0].round(3))

# rim ellipse: x semi-axis 0.143, z semi-axis 0.047, centre z=-0.012 (fitted from existing rim verts)
AX, BZ, CZ = 0.1430, 0.0470, -0.0120
NSEG = 48; LOBES = 16
# (y, scale_k, wave_scale, y_wave)
RINGS = [(1.6670, 1.000, 0.000, 0.000), (1.6560, 1.028, 0.016, 0.003),
         (1.6435, 1.052, 0.038, 0.006), (1.6320, 1.076, 0.058, 0.009)]
R = len(RINGS)
G = np.zeros((R, NSEG, 3)); Nn = np.zeros((R, NSEG, 3))
for ri, (y, k, rw, yw) in enumerate(RINGS):
    for si in range(NSEG):
        th = 2 * np.pi * si / NSEG; w = np.cos(LOBES * th)
        sc = k + rw * w; yv = y + yw * w
        G[ri, si] = np.array([AX * sc * np.sin(th), yv, CZ + BZ * sc * np.cos(th)])
for ri in range(R):
    for si in range(NSEG):
        dl = G[min(ri + 1, R - 1), si] - G[max(ri - 1, 0), si]
        dt = G[ri, (si + 1) % NSEG] - G[ri, (si - 1) % NSEG]
        n = np.cross(dt, dl); ln = np.linalg.norm(n); n = n / ln if ln >= 1e-12 else np.array([0, 0, 1.0])
        radial = np.array([(G[ri, si, 0]) / AX**2, 0.0, (G[ri, si, 2] - CZ) / BZ**2])
        if np.dot(n, radial) < 0: n = -n
        Nn[ri, si] = n
tris = []
for ri in range(R - 1):
    for si in range(NSEG):
        a = ri * NSEG + si; b_ = ri * NSEG + (si + 1) % NSEG; c = (ri + 1) * NSEG + (si + 1) % NSEG; d = (ri + 1) * NSEG + si
        tris += [a, b_, c, a, c, d]
Pn = G.reshape(-1, 3) + tr  # back to world
Nw = Nn.reshape(-1, 3)
Un = np.tile(np.array([[0.09375, 0.5]], "<f4"), (len(Pn), 1))
Jn = np.zeros((len(Pn), 4), "<u2"); Jn[:, 0] = 9
Wn = np.tile(np.array([[1, 0, 0, 0]], "<f4"), (len(Pn), 1))
In = np.array(tris, dtype=np.uint32 if idd == 5125 else np.uint16)
print("tier:", len(Pn), "v", len(In) // 3, "tri x %.3f..%.3f y %.3f..%.3f z %.3f..%.3f" % (Pn[:, 0].min(), Pn[:, 0].max(), Pn[:, 1].min(), Pn[:, 1].max(), Pn[:, 2].min(), Pn[:, 2].max()))

base = len(P)
Pv = np.concatenate([P, Pn]).astype("<f4"); Nv = np.concatenate([N, Nw.astype("<f4")]).astype("<f4"); Uv = np.concatenate([U, Un]).astype("<f4")
Jv = np.concatenate([Jt, Jn]).astype("<u2" if jd == 5123 else "<u1"); Wv = np.concatenate([W.astype("<f4"), Wn]).astype("<f4")
Iv = np.concatenate([I.ravel().astype(In.dtype), In.astype(In.dtype) + base])
at["POSITION"] = add_acc((Pv - tr).astype("<f4"), 5126, "VEC3", True)
at["NORMAL"] = add_acc(Nv, 5126, "VEC3")
at["TEXCOORD_0"] = add_acc(Uv, 5126, "VEC2")
at["JOINTS_0"] = add_acc(Jv, jd, "VEC4")
at["WEIGHTS_0"] = add_acc(Wv, 5126, "VEC4")
pr["indices"] = add_acc(Iv.ravel(), idd, "SCALAR")
print("prim0 after:", len(Pv), "v", len(Iv) // 3, "tri")

j["buffers"][0]["byteLength"] = len(bn)
js = json.dumps(j, separators=(",", ":"), ensure_ascii=False).encode("utf-8"); js += b" " * ((4 - len(js) % 4) % 4)
tot = 12 + 8 + len(js) + 8 + len(bn)
open(DST, "wb").write(struct.pack("<4sII", b"glTF", 2, tot) + struct.pack("<I4s", len(js), b"JSON") + js + struct.pack("<I4s", len(bn), b"BIN\x00") + bytes(bn))
print("wrote", DST)