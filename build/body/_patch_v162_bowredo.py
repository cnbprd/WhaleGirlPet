# -*- coding: utf-8 -*-
"""v162 bowredo — rebuild the back-waist white bow loops and tails (mesh6 p0, white u=0.094).
v161 close-up: the bow reads as two big white eggs (72v each, 17.4cm wide x 10cm tall x 5.6cm deep, no pinch) + two flat grey
rectangles (10v each). Fix: delete the 5 white components in the back-waist box (190v / 354 tri; centre knot 26v kept), append:
  - 2 slimmer squash-torus loops: Rx 0.066, Ry 0.030, tube 0.012 x 0.012, centre (+-0.088, 1.046, -0.186), outer end tilted up
  - 2 draped ribbon tails: 7 rows x 5 cols, width 0.034->0.042, y 1.032->0.940, z -0.183->-0.201, swallowtail notch at bottom
All white u=0.09425 (cell1). Normals outward / -z. Joints/weights copied from nearest old bow vertex.
"""
import json, struct
import numpy as np
from scipy.sparse import coo_matrix
from scipy.sparse.csgraph import connected_components

SRC = r"F:\WhaleGirlPet\3d\assets\models\whale_girl_b1_maid_v161_goldband.vrm"
DST = r"F:\WhaleGirlPet\3d\assets\models\whale_girl_b1_maid_v162_bowredo.vrm"
b = open(SRC, "rb").read()
jl = struct.unpack_from("<I", b, 12)[0]; j = json.loads(b[20:20 + jl]); bo = 20 + jl + 8
bl = struct.unpack_from("<I", b, 20 + jl)[0]; bn = bytearray(b[bo: bo + bl])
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


pr = j["meshes"][6]["primitives"][0]; at = pr["attributes"]
P = acc(at["POSITION"]).astype(float); N = acc(at["NORMAL"]).astype(float); U = acc(at["TEXCOORD_0"]).astype(float)
J = acc(at["JOINTS_0"]).astype(np.uint8); W = acc(at["WEIGHTS_0"]).astype("<f4"); I = acc(pr["indices"]).ravel().reshape(-1, 3).astype(int)
print("before: verts", len(P), "tris", len(I))
white = np.isclose(U[:, 0], 0.09425, atol=1e-3) | np.isclose(U[:, 0], 0.094, atol=1e-3)
box = (P[:, 2] < -0.15) & (P[:, 1] > 0.84) & (P[:, 1] < 1.10) & (np.abs(P[:, 0]) < 0.20)
inb = white & box
tri_white_box = inb[I].all(1)
nI = I[tri_white_box]; rows = np.concatenate([nI[:, 0], nI[:, 1], nI[:, 2]]); cols = np.concatenate([nI[:, 1], nI[:, 2], nI[:, 0]])
g = coo_matrix((np.ones(len(rows)), (rows, cols)), shape=(len(P), len(P))); nc, lab = connected_components(g, directed=False)
vs = np.unique(nI); cs = np.unique(lab[vs]); kill_v = set()
for c in cs:
    v = np.intersect1d(vs, np.where(lab == c)[0]); Q = P[v]
    knot = (Q[:, 1].max() > 1.070 and Q[:, 0].max() < 0.03 and Q[:, 0].min() > -0.03)
    print("  comp v=%d bbox" % len(v), Q.min(0).round(3), Q.max(0).round(3), "KNOT-KEEP" if knot else "delete")
    if not knot: kill_v.update(v.tolist())
kill = np.zeros(len(P), bool); kill[list(kill_v)] = True
print("kill verts", int(kill.sum()), "kill tris", int(kill[I].any(1).sum()))
refP = P[list(kill_v)]; refJ = J[list(kill_v)]; refW = W[list(kill_v)]

keep_tri = ~kill[I].any(1)
I2 = I[keep_tri]; used = np.unique(I2); remap = -np.ones(len(P), int); remap[used] = np.arange(len(used))
P, N, U, J, W = P[used], N[used], U[used], J[used], W[used]; I2 = remap[I2]
print("after delete: verts", len(P), "tris", len(I2))


def nearest_jw(p):
    dd = ((refP - p) ** 2).sum(1); k = int(np.argmin(dd)); return refJ[k].copy(), refW[k].copy()


newP, newN, newU, newJ, newW, newI = [], [], [], [], [], []
vbase = len(P)
UWHITE = 0.09425


def add_vert(p, n):
    newP.append(np.asarray(p, float)); newN.append(np.asarray(n, float)); newU.append([UWHITE, 0.5])
    jj, ww = nearest_jw(p); newJ.append(jj); newW.append(ww)
    return vbase + len(newP) - 1


def emit_grid(pos, flip=False):
    """pos: (nr, nc, 3). normals from cross(dj, di); flip negates. Winding consistent with normal."""
    nr, nc = pos.shape[:2]; idx = np.zeros((nr, nc), int)
    for i in range(nr):
        for k in range(nc):
            di = pos[min(i + 1, nr - 1), k] - pos[max(i - 1, 0), k]
            dj = pos[i, min(k + 1, nc - 1)] - pos[i, max(k - 1, 0)]
            n = np.cross(dj, di); ln = np.linalg.norm(n); n = n / ln if ln > 1e-12 else np.array([0, 0, -1.0])
            if flip: n = -n
            idx[i, k] = add_vert(pos[i, k], n)
    for i in range(nr - 1):
        for k in range(nc - 1):
            a, b2, c, d = idx[i, k], idx[i, k + 1], idx[i + 1, k], idx[i + 1, k + 1]
            # verify winding against stored normal
            va, vb, vc = newP[a - vbase], newP[b2 - vbase], newP[c - vbase]
            nn = np.cross(vb - va, vc - va)
            if nn.dot(newN[a - vbase]) >= 0:
                newI.append([a, b2, c]); newI.append([b2, d, c])
            else:
                newI.append([a, c, b2]); newI.append([b2, c, d])


# ---- 2 squash-torus loops (periodic in both directions) ----
NMA, NMI = 18, 8
for sgn in (1, -1):
    Rx, Ry, rt, rz = 0.064, 0.022, 0.0165, 0.015
    cx, cy, cz = 0.086 * sgn, 1.046, -0.186
    pts = np.zeros((NMA, NMI, 3))
    ctr = np.zeros((NMA, 3))
    for a in range(NMA):
        th = 2 * np.pi * a / NMA; lx = Rx * np.cos(th); ly = Ry * np.sin(th)
        nx, ny = np.cos(th) / Rx, np.sin(th) / Ry; ln = np.hypot(nx, ny); nx /= ln; ny /= ln
        ctr[a] = [cx + sgn * lx, cy + ly, cz]
        for q in range(NMI):
            ph = 2 * np.pi * q / NMI
            pts[a, q] = [cx + sgn * (lx + rt * np.cos(ph) * nx),
                         cy + ly + rt * np.cos(ph) * ny + 0.010 * sgn * lx / (Rx + rt),
                         cz + rz * np.sin(ph)]
    idx = np.zeros((NMA, NMI), int)
    for a in range(NMA):
        for q in range(NMI):
            pa = pts[(a + 1) % NMA, q] - pts[(a - 1) % NMA, q]
            pb = pts[a, (q + 1) % NMI] - pts[a, (q - 1) % NMI]
            n = np.cross(pa, pb); ln = np.linalg.norm(n); n = n / ln if ln > 1e-12 else np.array([0, 0, 1.0])
            if n.dot(pts[a, q] - ctr[a]) < 0: n = -n
            idx[a, q] = add_vert(pts[a, q], n)
    for a in range(NMA):
        for q in range(NMI):
            a1, q1 = (a + 1) % NMA, (q + 1) % NMI
            v = [idx[a, q], idx[a1, q], idx[a, q1], idx[a1, q1]]
            nn = np.cross(newP[v[1] - vbase] - newP[v[0] - vbase], newP[v[2] - vbase] - newP[v[0] - vbase])
            if nn.dot(newN[v[0] - vbase]) >= 0:
                newI.append([v[0], v[1], v[2]]); newI.append([v[1], v[3], v[2]])
            else:
                newI.append([v[0], v[2], v[1]]); newI.append([v[1], v[2], v[3]])

# ---- 2 draped ribbon tails (right = +x; left mirror), normal toward -z ----
NROW, NCOL = 7, 5
for sgn in (1, -1):
    grid = np.zeros((NROW, NCOL, 3))
    for i in range(NROW):
        t = i / (NROW - 1)
        y = 1.030 + (0.905 - 1.030) * t
        xc = sgn * (0.016 + 0.024 * t); halfw = 0.017 + 0.005 * t
        zc = -0.185 - 0.018 * (4 * t * (1 - t)) - 0.004 * t
        for k in range(NCOL):
            u = (k / (NCOL - 1)) * 2 - 1
            notch = 0.0
            if t > 0.75:
                tt = (t - 0.75) / 0.25; notch = 0.016 * tt * (1 - abs(u)) * 0.85
            grid[i, k] = [xc + sgn * halfw * u, y + notch + 0.004 * (u * u) * t, zc - 0.006 * (1 - u * u)]
    # emit with flip chosen so normal is -z: test orientation of first quad
    e1 = grid[0, 1] - grid[0, 0]; e2 = grid[1, 0] - grid[0, 0]; test = np.cross(e1, e2)
    emit_grid(grid, flip=(test[2] > 0))

Pall = np.vstack([P, np.array(newP)]); Nall = np.vstack([N, np.array(newN)]); Uall = np.vstack([U, np.array(newU)])
Jall = np.vstack([J, np.array(newJ, np.uint8)]); Wall = np.vstack([W, np.array(newW, np.float32)])
Iall = np.vstack([I2, np.array(newI, int)]).astype("<u2")
print("after rebuild: verts", len(Pall), "tris", len(Iall), "new verts", len(newP), "new tris", len(newI))
assert len(Pall) < 65535
at["POSITION"] = add_acc(Pall.astype("<f4"), 5126, "VEC3", True)
at["NORMAL"] = add_acc(Nall.astype("<f4"), 5126, "VEC3")
at["TEXCOORD_0"] = add_acc(Uall.astype("<f4"), 5126, "VEC2")
at["JOINTS_0"] = add_acc(Jall.astype("<u1"), 5121, "VEC4")
at["WEIGHTS_0"] = add_acc(Wall.astype("<f4"), 5126, "VEC4")
pr["indices"] = add_acc(Iall.ravel(), 5123, "SCALAR")
j["buffers"][0]["byteLength"] = len(bn)
js = json.dumps(j, separators=(",", ":"), ensure_ascii=False).encode("utf-8"); js += b" " * ((4 - len(js) % 4) % 4)
tot = 12 + 8 + len(js) + 8 + len(bn)
open(DST, "wb").write(struct.pack("<4sII", b"glTF", 2, tot) + struct.pack("<I4s", len(js), b"JSON") + js + struct.pack("<I4s", len(bn), b"BIN\x00") + bytes(bn))
print("wrote", DST)