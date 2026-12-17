# -*- coding: utf-8 -*-
"""v103: flare the navy pleated skirt hem outward (A-line) while keeping gold band coincident."""
import json, struct
import numpy as np

SRC = r"F:\WhaleGirlPet\3d\assets\models\whale_girl_b1_maid_v102_skirt_gold.vrm"
DST = r"F:\WhaleGirlPet\3d\assets\models\whale_girl_b1_maid_v103_skirt_flare.vrm"
b = open(SRC, "rb").read(); off = 12
jl, jt = struct.unpack_from("<I4s", b, off); j = json.loads(b[off + 8: off + 8 + jl]); bo = off + 8 + jl
bl, bt = struct.unpack_from("<I4s", b, bo); bn = bytearray(b[bo + 8: bo + 8 + bl])
CT = {5126: "<f4", 5123: "<u2", 5121: "u1", 5125: "<u4"}; NC = {"VEC3": 3, "VEC2": 2, "SCALAR": 1, "VEC4": 4}

def acc(ai):
    a = j["accessors"][ai]; bv = j["bufferViews"][a["bufferView"]]; n = NC[a["type"]]; o = bv.get("byteOffset", 0) + a.get("byteOffset", 0)
    return np.frombuffer(bytes(bn), dtype=CT[a["componentType"]], count=a["count"] * n, offset=o).reshape(a["count"], n).copy()

def write_acc(ai, arr):
    a = j["accessors"][ai]; bv = j["bufferViews"][a["bufferView"]]; o = bv.get("byteOffset", 0) + a.get("byteOffset", 0)
    raw = arr.astype(CT[a["componentType"]]).tobytes(); bn[o:o + len(raw)] = raw
    if "min" in a and a["type"] == "VEC3":
        a["min"] = arr.min(0).tolist(); a["max"] = arr.max(0).tolist()

mi = 6
node = [n for n in j["nodes"] if n.get("mesh") == mi][0]
tr = np.array(node.get("translation", [0, 0, 0]), float)
pr = j["meshes"][mi]["primitives"][0]
P = acc(pr["attributes"]["POSITION"]).astype(float) + tr
N = acc(pr["attributes"]["NORMAL"]).astype(float)

Y_TOP = 0.906; Y_HEM = 0.705; FLARE_X = 0.06; FLARE_Z = 0.0; ZC = 0.018
sel = (P[:, 1] > 0.69) & (P[:, 1] < 0.93)
t = np.clip((Y_TOP - P[sel, 1]) / (Y_TOP - Y_HEM), 0.0, 1.0)
fx = 1.0 + FLARE_X * t; fz = 1.0 + FLARE_Z * t
P2 = P[sel].copy()
P2[:, 0] *= fx
P2[:, 2] = ZC + (P2[:, 2] - ZC) * fz
N2 = N[sel].copy()
N2[:, 0] /= fx; N2[:, 2] /= fz
N2 /= np.maximum(np.linalg.norm(N2, axis=1, keepdims=True), 1e-9)
P[sel] = P2; N[sel] = N2
write_acc(pr["attributes"]["POSITION"], (P - tr).astype("<f4"))
write_acc(pr["attributes"]["NORMAL"], N.astype("<f4"))
print("flared", int(sel.sum()), "skirt verts; hem x±", np.abs(P[sel, 0]).max().round(3), "z", P[sel, 2].min().round(3), P[sel, 2].max().round(3))

# expand the white petticoat frill (mesh13 ApronFrill) to match the flared skirt and peek below it
node13 = [n for n in j["nodes"] if n.get("mesh") == 13][0]
tr13 = np.array(node13.get("translation", [0, 0, 0]), float)
pr13 = j["meshes"][13]["primitives"][0]
P13 = acc(pr13["attributes"]["POSITION"]).astype(float) + tr13
N13 = acc(pr13["attributes"]["NORMAL"]).astype(float)
C13 = np.array([0.0, 0.0, 0.16])
S13 = np.array([1.03, 1.0, 1.02]); DY13 = -0.006
P13 = C13 + (P13 - C13) * S13; P13[:, 1] += DY13
N13 = N13 / S13; N13 /= np.maximum(np.linalg.norm(N13, axis=1, keepdims=True), 1e-9)
write_acc(pr13["attributes"]["POSITION"], (P13 - tr13).astype("<f4"))
write_acc(pr13["attributes"]["NORMAL"], N13.astype("<f4"))
print("frill x±", np.abs(P13[:, 0]).max().round(3), "y", P13[:, 1].min().round(3), P13[:, 1].max().round(3), "z", P13[:, 2].min().round(3), P13[:, 2].max().round(3))

j["buffers"][0]["byteLength"] = len(bn)
js = json.dumps(j, separators=(",", ":"), ensure_ascii=False).encode("utf-8"); js += b" " * ((4 - len(js) % 4) % 4)
tot = 12 + 8 + len(js) + 8 + len(bn)
out = struct.pack("<4sII", b"glTF", 2, tot) + struct.pack("<I4s", len(js), b"JSON") + js + struct.pack("<I4s", len(bn), b"BIN\x00") + bytes(bn)
open(DST, "wb").write(out)
print("wrote", DST, len(out))

