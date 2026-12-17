# -*- coding: utf-8 -*-
"""v106: add S-wave curl to long hair below the chin (mesh5 Hair + mesh14 LongHair overlay) in place."""
import json, struct
import numpy as np

SRC = r"F:\WhaleGirlPet\3d\assets\models\whale_girl_b1_maid_v105_buttons.vrm"
DST = r"F:\WhaleGirlPet\3d\assets\models\whale_girl_b1_maid_v106_hairwave.vrm"
b = open(SRC, "rb").read(); off = 12
jl = struct.unpack_from("<I", b, off)[0]; j = json.loads(b[off + 8: off + 8 + jl]); bo = off + 8 + jl
bl = struct.unpack_from("<I", b, bo)[0]; bn = bytearray(b[bo + 8: bo + 8 + bl])
CT = {5126: "<f4", 5123: "<u2", 5121: "u1", 5125: "<u4"}; NC = {"VEC3": 3, "VEC2": 2, "SCALAR": 1, "VEC4": 4}

def acc(ai):
    a = j["accessors"][ai]; bv = j["bufferViews"][a["bufferView"]]; n = NC[a["type"]]; o = bv.get("byteOffset", 0) + a.get("byteOffset", 0)
    return np.frombuffer(bytes(bn), dtype=CT[a["componentType"]], count=a["count"] * n, offset=o).reshape(a["count"], n).copy()

def write_acc(ai, arr):
    a = j["accessors"][ai]; bv = j["bufferViews"][a["bufferView"]]; n = NC[a["type"]]; o = bv.get("byteOffset", 0) + a.get("byteOffset", 0)
    raw = arr.astype(CT[a["componentType"]]).tobytes(); bn[o:o + len(raw)] = raw
    if "min" in a:
        a["min"] = arr.min(0).tolist(); a["max"] = arr.max(0).tolist()

Y0 = 1.44; YTIP = 1.04; AMPX = 0.050; AMPZ = 0.030; FREQ = 3.0; KX = 7.0; BACK = -0.022

def displace(P):
    P = P.astype(float).copy()
    m = P[:, 1] < Y0
    t = np.clip((Y0 - P[m, 1]) / (Y0 - YTIP), 0, 1)
    ramp = t ** 1.25
    ph = 2 * np.pi * FREQ * t + KX * np.abs(P[m, 0])
    sgn = np.sign(P[m, 0])
    sgn[sgn == 0] = 1
    dx = AMPX * ramp * np.sin(ph) * sgn
    dz = AMPZ * ramp * np.cos(ph) + BACK * ramp
    P[m, 0] += dx; P[m, 2] += dz
    return P, int(m.sum())

def recompute_normals(P, I):
    N = np.zeros_like(P)
    a = P[I[:, 0]]; b_ = P[I[:, 1]]; c = P[I[:, 2]]
    fn = np.cross(b_ - a, c - a)
    for k in range(3):
        np.add.at(N, I[:, k], fn)
    L = np.linalg.norm(N, axis=1, keepdims=True); L[L < 1e-12] = 1
    return (N / L).astype("<f4")

for mi in (5, 14):
    pr = j["meshes"][mi]["primitives"][0]; at = pr["attributes"]
    P = acc(at["POSITION"]); P2, nm = displace(P)
    N = recompute_normals(P2, acc(pr["indices"]).ravel().reshape(-1, 3).astype(int))
    write_acc(at["POSITION"], P2.astype("<f4")); write_acc(at["NORMAL"], N)
    print("mesh", mi, "moved", nm, "x %.3f..%.3f y %.3f..%.3f z %.3f..%.3f" % (P2[:, 0].min(), P2[:, 0].max(), P2[:, 1].min(), P2[:, 1].max(), P2[:, 2].min(), P2[:, 2].max()))

j["buffers"][0]["byteLength"] = len(bn)
js = json.dumps(j, separators=(",", ":"), ensure_ascii=False).encode("utf-8"); js += b" " * ((4 - len(js) % 4) % 4)
tot = 12 + 8 + len(js) + 8 + len(bn)
open(DST, "wb").write(struct.pack("<4sII", b"glTF", 2, tot) + struct.pack("<I4s", len(js), b"JSON") + js + struct.pack("<I4s", len(bn), b"BIN\x00") + bytes(bn))
print("wrote", DST)
