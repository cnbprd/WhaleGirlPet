# -*- coding: utf-8 -*-
import json, struct, numpy as np
SRC = r"F:\WhaleGirlPet\3d\assets\models\whale_girl_b1_maid_v149_waistbow2.vrm"
b = open(SRC, "rb").read(); jl = struct.unpack_from("<I", b, 12)[0]; j = json.loads(b[20:20 + jl]); bo = 20 + jl + 8; bn = b[bo:]
CT = {5126: "<f4", 5123: "<u2", 5121: "u1", 5125: "<u4"}; NCc = {"VEC3": 3, "VEC2": 2, "SCALAR": 1, "VEC4": 4}


def acc(ai):
    a = j["accessors"][ai]; bv = j["bufferViews"][a["bufferView"]]; n = NCc[a["type"]]; o = bv.get("byteOffset", 0) + a.get("byteOffset", 0)
    return np.frombuffer(bn, dtype=CT[a["componentType"]], count=a["count"] * n, offset=o).reshape(a["count"], n)


def surf(mi, pi, cell=None):
    p = j["meshes"][mi]["primitives"][pi]
    P = acc(p["attributes"]["POSITION"]).astype(float); I = acc(p["indices"]).ravel().reshape(-1, 3)
    if cell is not None:
        U = acc(p["attributes"]["TEXCOORD_0"]).astype(float); cells = np.round(U[:, 0] * 16 - 0.5).astype(int)
        I = I[(cells[I] == cell).all(1)]
    return P, I


def grid(P, I, name):
    V = P[np.unique(I)]
    print("==", name, "bbox", V.min(0).round(3).tolist(), V.max(0).round(3).tolist(), "tris", len(I))
    for lo, hi in [(1.24, 1.26), (1.26, 1.28), (1.28, 1.30), (1.16, 1.20), (1.10, 1.14), (1.02, 1.06), (0.95, 1.0), (0.88, 0.92), (0.80, 0.85)]:
        m = (P[:, 1] >= lo) & (P[:, 1] < hi)
        if m.any():
            print("  y[%.2f,%.2f) n=%d x[%.3f,%.3f] z[%.3f,%.3f]" % (lo, hi, m.sum(), P[m, 0].min(), P[m, 0].max(), P[m, 2].min(), P[m, 2].max()))


P, I = surf(6, 1)
grid(P, I, "p1 apron white")
# top edge of p1: for x bins max y and z at that y
print("p1 top edge per x-bin:")
for x0 in np.arange(-0.17, 0.171, 0.02):
    m = (P[:, 0] >= x0) & (P[:, 0] < x0 + 0.02) & (P[:, 2] > 0.05)
    if m.any():
        i = np.argmax(P[m, 1]); print("  x[%.2f,%.2f) ymax=%.3f at z=%.3f ; z@ymax band: %s" % (x0, x0 + 0.02, P[m, 1][i], P[m, 2][i], np.round(P[m][np.argsort(-P[m, 1])[:3]], 3).tolist()))

P0, I0 = surf(6, 0, 0)
grid(P0, I0, "p0 navy")
# navy front surface near chest y 1.20..1.34: max z per (x,y) coarse
print("navy front z at chest (x bins):")
for x0 in [-0.12, -0.08, -0.04, 0.0, 0.04, 0.08, 0.12]:
    for yy in [1.22, 1.26, 1.30, 1.34]:
        m = (np.abs(P0[:, 0] - x0) < 0.025) & (np.abs(P0[:, 1] - yy) < 0.025) & (P0[:, 2] > 0.05)
        if m.any():
            print("  x=%.2f y=%.2f zmax=%.3f" % (x0, yy, P0[m, 2].max()), end="")
    print()
P7, I7 = surf(6, 7, 1)
grid(P7, I7, "p7 frill white")
P2, I2 = surf(6, 2, 2)
grid(P2, I2, "p2 gold")