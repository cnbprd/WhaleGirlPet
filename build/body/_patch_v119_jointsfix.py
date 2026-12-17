# -*- coding: utf-8 -*-
"""v119: repair prim0 JOINTS_0 accessor (v112 wrote a malformed 65049-row VEC4 accessor)."""
import json, struct
import numpy as np

SRC = r"F:\WhaleGirlPet\3d\assets\models\whale_girl_b1_maid_v118_frillfine.vrm"
DST = r"F:\WhaleGirlPet\3d\assets\models\whale_girl_b1_maid_v119_jointsfix.vrm"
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

tr = np.array([0, -0.0014426539521596544, 0]); pr = j["meshes"][6]["primitives"][0]; at = pr["attributes"]
P = acc(at["POSITION"]).astype(float) + tr; U = acc(at["TEXCOORD_0"]); W = acc(at["WEIGHTS_0"]).astype("<f4")
assert len(P) == 16452 and len(W) == 16452
A = j["accessors"][at["JOINTS_0"]]; bv = j["bufferViews"][A["bufferView"]]
print("old JOINTS accessor:", A, "bvlen", bv["byteLength"])
raw = bytes(bn[bv.get("byteOffset", 0): bv.get("byteOffset", 0) + bv["byteLength"]])
assert len(raw) == 65049
J0 = np.frombuffer(raw[:64796], dtype="u1").reshape(16199, 4).copy()   # verts 0..16198
bead_extra = np.frombuffer(raw[64796:], dtype="u1")                     # 253 bytes = j0 only, one per bead vert
print("bead verts", len(bead_extra))
# rebuild bead joints+weights from nearest gold hem vertex among 0..16198
Jnew = np.zeros((16452, 4), "<u1"); Jnew[:16199] = J0
Wnew = W.copy()
gold = (np.abs(U[:16199, 0] - 0.15625) < 0.005) & (P[:16199, 1] > 0.735) & (P[:16199, 1] < 0.792)
gi = np.where(gold)[0]; Pg = P[:16199][gi]
print("gold hem candidates", len(gi))
bad = 0
for vi in range(16199, 16452):
    d = ((Pg - P[vi]) ** 2).sum(1); k = gi[np.argmin(d)]
    Jnew[vi] = J0[k]; Wnew[vi] = W[k]
    if Jnew[vi, 0] != bead_extra[vi - 16199]: bad += 1
print("bead j0 mismatches vs stored byte:", bad)
# sanity: weights row sums
rs = Wnew.sum(1); print("weight rowsum min %.4f max %.4f" % (rs.min(), rs.max()))
assert np.allclose(rs, 1.0, atol=1e-3)
assert len(Jnew) == len(P) and len(Wnew) == len(P)
at["JOINTS_0"] = add_acc(Jnew, 5121, "VEC4")
at["WEIGHTS_0"] = add_acc(Wnew.astype("<f4"), 5126, "VEC4")
A2 = j["accessors"][at["JOINTS_0"]]; print("new JOINTS accessor:", A2, "bvlen", j["bufferViews"][A2["bufferView"]]["byteLength"])
j["buffers"][0]["byteLength"] = len(bn)
js = json.dumps(j, separators=(",", ":"), ensure_ascii=False).encode("utf-8"); js += b" " * ((4 - len(js) % 4) % 4)
tot = 12 + 8 + len(js) + 8 + len(bn)
open(DST, "wb").write(struct.pack("<4sII", b"glTF", 2, tot) + struct.pack("<I4s", len(js), b"JSON") + js + struct.pack("<I4s", len(bn), b"BIN\x00") + bytes(bn))
print("wrote", DST)