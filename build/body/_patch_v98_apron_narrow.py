# -*- coding: utf-8 -*-
"""v98: narrow the skirt apron panel (x factor 0.70) so the navy skirt shows at both sides like the reference."""
import json, struct
import numpy as np

SRC = r"F:\WhaleGirlPet\3d\assets\models\whale_girl_b1_maid_v97_apron_gold.vrm"
DST = r"F:\WhaleGirlPet\3d\assets\models\whale_girl_b1_maid_v98_apron_narrow.vrm"

b = open(SRC, "rb").read(); off = 12
jl, jt = struct.unpack_from("<I4s", b, off)
j = json.loads(b[off + 8: off + 8 + jl])
bo = off + 8 + jl
bl, bt = struct.unpack_from("<I4s", b, bo)
bn = bytearray(b[bo + 8: bo + 8 + bl])
CT = {5126: "<f4", 5123: "<u2", 5121: "u1", 5125: "<u4"}
NC = {"VEC3": 3, "VEC2": 2, "SCALAR": 1, "VEC4": 4}


def acc(ai):
    a = j["accessors"][ai]; bv = j["bufferViews"][a["bufferView"]]
    n = NC[a["type"]]; o = bv.get("byteOffset", 0) + a.get("byteOffset", 0)
    return np.frombuffer(bytes(bn), dtype=CT[a["componentType"]], count=a["count"] * n, offset=o).reshape(a["count"], n).copy()


def write_acc(ai, arr):
    a = j["accessors"][ai]; bv = j["bufferViews"][a["bufferView"]]
    o = bv.get("byteOffset", 0) + a.get("byteOffset", 0)
    raw = arr.astype(CT[a["componentType"]]).tobytes()
    bn[o:o + len(raw)] = raw
    if "min" in a and a["type"] == "VEC3":
        a["min"] = arr.min(0).tolist(); a["max"] = arr.max(0).tolist()


mi = 6
node = [n for n in j["nodes"] if n.get("mesh") == mi][0]
tr = np.array(node.get("translation", [0, 0, 0]), float)
prs = j["meshes"][mi]["primitives"]

# fit apron surface z(x) from old apron near its hem
P1 = acc(prs[1]["attributes"]["POSITION"]) + tr
E = P1[(P1[:, 1] < 0.778) & (P1[:, 2] > 0.04)]
coef = np.polyfit(E[:, 0], E[:, 2], 4)
dcoef = np.polyder(coef)


def zpoly(x):
    return np.polyval(coef, x)


def sx(y):
    # 0.70 over skirt apron; smoothly relax to 0.86 at the gathered waist (y 1.000 -> 1.085)
    t = np.clip((y - 1.000) / 0.085, 0.0, 1.0)
    return 0.70 + 0.16 * (t * t * (3 - 2 * t))


def warp(P, N=None):
    P = P.copy(); outN = None if N is None else N.copy()
    for i in range(len(P)):
        y = P[i, 1]
        if y < 1.095:
            x = P[i, 0]; z = P[i, 2]
            s = sx(y); xn = x * s
            P[i, 2] = zpoly(xn) + (z - zpoly(x))
            P[i, 0] = xn
            if outN is not None:
                # surface slope reduces by ~1/s => normal x scales by 1/s
                nx, ny, nz = N[i] / np.array([s, 1.0, 1.0])
                ln = np.linalg.norm([nx, ny, nz])
                if ln > 1e-9:
                    outN[i] = [nx / ln, ny / ln, nz / ln]
    return P, outN


# 1) apron prim1 (bib rows y>=1.095 untouched)
pos1 = prs[1]["attributes"]["POSITION"]
np1, nn1 = warp(acc(pos1) + tr, acc(prs[1]["attributes"]["NORMAL"]))
write_acc(pos1, np1 - tr); write_acc(prs[1]["attributes"]["NORMAL"], nn1)

# 2) prim7 (v94 scallop lace 483v + v97 gold braid 726v)
pos7 = prs[7]["attributes"]["POSITION"]; nrm7 = prs[7]["attributes"]["NORMAL"]
np7, nn7 = warp(acc(pos7) + tr, acc(nrm7))
write_acc(pos7, np7 - tr); write_acc(nrm7, nn7)

print("prim1 x range now", float(np1[:, 0].min().round(3)), float(np1[:, 0].max().round(3)))
print("prim7 x range now", float(np7[:, 0].min().round(3)), float(np7[:, 0].max().round(3)))

out = bytearray(struct.pack("<4sII", b"glTF", 2, 0))
js = json.dumps(j, separators=(",", ":"), ensure_ascii=False).encode("utf-8"); js += b" " * ((4 - len(js) % 4) % 4)
out += struct.pack("<I4s", len(js), b"JSON") + js
out += struct.pack("<I4s", len(bn), b"BIN\x00") + bn
struct.pack_into("<I", out, 8, len(out))
open(DST, "wb").write(out)
print("wrote", DST, len(out))