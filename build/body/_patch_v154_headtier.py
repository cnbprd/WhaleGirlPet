# -*- coding: utf-8 -*-
"""v154 headtier — add an inner white pleated ruffle tier in front of the cream lace headdress.

v153 head close-up: HeaddressMesh (mesh7 prim0, 4998v/9168tri, all joint 9 Head) is a single-tier cream
lace halo (normalised ellipse AX=0.20, YC=1.70, BY=0.16; covered phi -60..240 deg; inner edge nr 0.68-0.9,
outer 0.95-1.26; z 0.016..0.091) with hair top at nr<=0.36 -> reads as one flat sheet from 3/4.
Add a second, inner pleated ruffle tier (white cell3): attach nr_in(phi) from hair clearance table,
hem nr_out = nr_in + 0.30 + 0.035*cos(15*phi), hem z = 0.070 + 0.008*cos(15*phi+0.6), 64 cols x 5 rows,
320v/504tri, appended to mesh7 prim0 (material 6). Base = v153 VRM.
"""
import json, struct
import numpy as np

SRC = r"F:\WhaleGirlPet\3d\assets\models\whale_girl_b1_maid_v153_cuffruffle.vrm"
DST = r"F:\WhaleGirlPet\3d\assets\models\whale_girl_b1_maid_v154_headtier.vrm"
UV_CELL = lambda c: ((c + 0.5) / 16.0, 0.5)

b = open(SRC, "rb").read(); off = 12
jl = struct.unpack_from("<I", b, off)[0]; j = json.loads(b[off + 8: off + 8 + jl]); bo = off + 8 + jl
bl = struct.unpack_from("<I", b, bo)[0]; bn = bytearray(b[bo + 8: bo + 8 + bl])
CT = {5126: "<f4", 5123: "<u2", 5121: "u1", 5125: "<u4"}; NCc = {"VEC3": 3, "VEC2": 2, "SCALAR": 1, "VEC4": 4}


def acc(ai):
    a = j["accessors"][ai]; bv = j["bufferViews"][a["bufferView"]]; n = NCc[a["type"]]; o = bv.get("byteOffset", 0) + a.get("byteOffset", 0)
    return np.frombuffer(bytes(bn), dtype=CT[a["componentType"]], count=a["count"] * n, offset=o).reshape(a["count"], n).copy()


def add_acc(arr, ctype, atype, minmax=False):
    while len(bn) % 4: bn.append(0)
    o = len(bn); raw = arr.tobytes(); bn.extend(raw)
    j["bufferViews"].append({"buffer": 0, "byteOffset": o, "byteLength": len(raw)})
    a = {"bufferView": len(j["bufferViews"]) - 1, "componentType": ctype, "count": int(len(arr)), "type": atype}
    if minmax: a["min"] = arr.min(0).tolist(); a["max"] = arr.max(0).tolist()
    j["accessors"].append(a); return len(j["accessors"]) - 1


AX, YC, BY = 0.20, 1.70, 0.16
# hair clearance (nr max) sampled by phi(deg) -> attach ring stays 0.02 outside hair
HP = np.array([-60, -45, -30, 0, 30, 60, 90, 120, 150, 180, 210, 236], float)
HR = np.array([0.86, 0.72, 0.63, 0.50, 0.41, 0.39, 0.39, 0.41, 0.50, 0.50, 0.62, 0.84], float)

p = j["meshes"][7]["primitives"][0]; at = p["attributes"]
P = acc(at["POSITION"]).astype(float); N = acc(at["NORMAL"]).astype(float); U = acc(at["TEXCOORD_0"]).astype(float)
J = acc(at["JOINTS_0"]).astype(np.uint8); W = acc(at["WEIGHTS_0"]).astype("<f4"); I = acc(p["indices"]).ravel().reshape(-1, 3).astype(int)

nu, nv = 64, 5
K = 15.0
V = []
for i in range(nu):
    phi_d = -56.0 + (236.0 + 56.0) * i / (nu - 1)
    ph = np.radians(phi_d)
    nr_in = np.interp(phi_d, HP, HR)
    nr_out = nr_in + 0.22 + 0.030 * np.cos(K * ph)
    z_in = 0.020
    z_out = 0.062 + 0.007 * np.cos(K * ph + 0.6)
    for q in range(nv):
        s = q / (nv - 1.0)
        nr = nr_in + (nr_out - nr_in) * s
        z = z_in + (z_out - z_in) * (s ** 0.8)
        V.append([AX * nr * np.cos(ph), YC + BY * nr * np.sin(ph), z])
V = np.array(V)
F = []
for i in range(nu - 1):
    for q in range(nv - 1):
        a0 = i * nv + q; a1 = i * nv + q + 1; b0 = (i + 1) * nv + q; b1 = (i + 1) * nv + q + 1
        F.append([a0, b0, b1]); F.append([a0, b1, a1])
F = np.array(F)
# orient winding so face normals point +z (towards viewer)
nrm = np.zeros_like(V)
for t in F:
    fn = np.cross(V[t[1]] - V[t[0]], V[t[2]] - V[t[0]])
    for q in t: nrm[q] += fn
if nrm[:, 2].mean() < 0:
    F = F[:, ::-1]; nrm = -nrm
nrm /= np.linalg.norm(nrm, axis=1, keepdims=True)
print("tier verts", len(V), "tris", len(F), "bbox", V.min(0).round(3), V.max(0).round(3), "n.z mean", nrm[:, 2].mean().round(2))

V0 = len(P)
Pv = np.vstack([P, V]); Nv = np.vstack([N, nrm]); Uv = np.vstack([U, np.tile(np.array([UV_CELL(3)]), (len(V), 1))])
Jv = np.vstack([J, np.tile(np.array([[9, 0, 0, 0]], np.uint8), (len(V), 1))]); Wv = np.vstack([W, np.tile(np.array([[1.0, 0, 0, 0]], "<f4"), (len(V), 1))])
Iv = np.vstack([I, F + V0]).astype("<u2")
assert len(Pv) < 65536
print("prim0 verts %d -> %d, tris %d -> %d" % (len(P), len(Pv), len(I), len(Iv)))
at["POSITION"] = add_acc(Pv.astype("<f4"), 5126, "VEC3", True)
at["NORMAL"] = add_acc(Nv.astype("<f4"), 5126, "VEC3")
at["TEXCOORD_0"] = add_acc(Uv.astype("<f4"), 5126, "VEC2")
at["JOINTS_0"] = add_acc(Jv.astype("<u1"), 5121, "VEC4")
at["WEIGHTS_0"] = add_acc(Wv.astype("<f4"), 5126, "VEC4")
p["indices"] = add_acc(Iv.ravel().astype("<u2"), 5123, "SCALAR")
j["buffers"][0]["byteLength"] = len(bn)
js = json.dumps(j, separators=(",", ":"), ensure_ascii=False).encode("utf-8"); js += b" " * ((4 - len(js) % 4) % 4)
tot = 12 + 8 + len(js) + 8 + len(bn)
open(DST, "wb").write(struct.pack("<4sII", b"glTF", 2, tot) + struct.pack("<I4s", len(js), b"JSON") + js + struct.pack("<I4s", len(bn), b"BIN\x00") + bytes(bn))
print("wrote", DST)