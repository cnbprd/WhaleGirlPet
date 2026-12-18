# -*- coding: utf-8 -*-
"""v166 apronfrill -- add pleated ruffles along both vertical side edges of the apron skirt (mesh6 p1, white u=0.09425).
Reference art shows the white apron edged with a scalloped ruffle down each side; our apron is a bare sheet
(right edge: y0.774 x0.1688 z0.2052 -> y1.084 x0.1006 z0.0652). Append 3-row pleated bands (inner/mid/outer)
following the edge, w=0.024 outward, pleat 8mm accordion. All new verts take JOINTS/WEIGHTS from nearest apron vert.
"""
import json, struct
import numpy as np
from scipy.sparse import coo_matrix
from scipy.sparse.csgraph import connected_components

SRC = r"F:\WhaleGirlPet\3d\assets\models\whale_girl_b1_maid_v165_whalewise.vrm"
DST = r"F:\WhaleGirlPet\3d\assets\models\whale_girl_b1_maid_v166_apronfrill.vrm"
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


pr = j["meshes"][6]["primitives"][1]; at = pr["attributes"]
P = acc(at["POSITION"]).astype(float); N = acc(at["NORMAL"]).astype(float); U = acc(at["TEXCOORD_0"]).astype(float)
J = acc(at["JOINTS_0"]).astype(np.uint8); W = acc(at["WEIGHTS_0"]).astype("<f4"); I = acc(pr["indices"]).ravel().reshape(-1, 3).astype(int)
print("before p1: verts", len(P), "tris", len(I))

# right-edge profile measured from apron skirt component
YS = [0.7739, 0.8519, 0.9299, 0.9967, 1.0539, 1.0844]
XS = [0.1688, 0.1594, 0.1496, 0.1429, 0.1496, 0.1006]
ZS = [0.2052, 0.1644, 0.1268, 0.1026, 0.0753, 0.0652]
# drop the last (corner) sample: taper edge up to y1.072 to avoid the waist step
YS = YS[:-1] + [1.0720]; XS = XS[:-1] + [0.1330]; ZS = ZS[:-1] + [0.0700]


def edge(y):
    return np.array([np.interp(y, YS, XS), y, np.interp(y, YS, ZS)])


newP, newN, newU, newJ, newW, newI = [], [], [], [], [], []
vbase = len(P)
UW = 0.09425
sel = (np.abs(U[:, 0] - UW) < 1e-3)
refP = P[sel]; refJ = J[sel]; refW = W[sel]


def nearest_jw(p):
    dd = ((refP - p) ** 2).sum(1); k = int(np.argmin(dd)); return refJ[k].copy(), refW[k].copy()


def add_vert(p):
    newP.append(p); newU.append([UW, 0.5]); jj, ww = nearest_jw(p); newJ.append(jj); newW.append(ww)
    return vbase + len(newP) - 1


Y0, Y1 = 0.7820, 1.0700
NR = 42
WIDTH, PLEAT = 0.024, 0.0075
for sgn in (1, -1):
    rows = []
    for i in range(NR):
        y = Y0 + (Y1 - Y0) * i / (NR - 1)
        b0 = edge(y); b0[0] *= sgn
        # local outward direction in xz from tangent
        dy = 0.004
        a1 = edge(min(y + dy, YS[-1])); a0 = edge(max(y - dy, YS[0]))
        tx, tz = (a1[0] - a0[0]), (a1[2] - a0[2])
        nx, nz = tz, -tx
        ln = np.hypot(nx, nz) or 1.0
        nx, nz = nx / ln, nz / ln
        if nx * sgn < 0: nx, nz = -nx, -nz
        nrm = np.array([nx * sgn, 0.0, nz])
        th = 2 * np.pi * (y - Y0) / 0.062
        pleat = PLEAT * np.sin(th)
        inner = b0 - nrm * 0.004
        mid = b0 + nrm * (0.55 * WIDTH + pleat)
        outer = b0 + nrm * (WIDTH - pleat * 0.7)
        outer[1] += 0.0045 * np.sin(th + np.pi / 2)
        rows.append((add_vert(inner), add_vert(mid), add_vert(outer)))
    for i in range(NR - 1):
        for k in range(2):
            a, b2 = rows[i][k], rows[i][k + 1]
            c, d = rows[i + 1][k], rows[i + 1][k + 1]
            newI.append([a, b2, c]); newI.append([b2, d, c])
newP = np.array(newP, float)
print("new verts", len(newP), "new tris", len(newI))

# normals: area-weighted from appended triangles, oriented away from the apron centre axis
Nn = np.zeros_like(newP)
for t in newI:
    a, b2, c = [newP[t[0] - vbase], newP[t[1] - vbase], newP[t[2] - vbase]]
    fn = np.cross(b2 - a, c - a)
    for idx in t:
        Nn[idx - vbase] += fn
ln = np.linalg.norm(Nn, axis=1); ln[ln < 1e-12] = 1.0
Nn /= ln[:, None]
for k, p in enumerate(newP):
    if Nn[k].dot(np.array([p[0], 0.0, p[2]])) < 0: Nn[k] = -Nn[k]
# consistent winding vs normals
Inew = []
for t in newI:
    a, b2, c = [newP[t[0] - vbase], newP[t[1] - vbase], newP[t[2] - vbase]]
    fn = np.cross(b2 - a, c - a)
    if fn.dot(Nn[t[0] - vbase]) >= 0: Inew.append(t)
    else: Inew.append([t[0], t[2], t[1]])

Pall = np.vstack([P, newP]); Nall = np.vstack([N, Nn]); Uall = np.vstack([U, np.array(newU)])
Jall = np.vstack([J, np.array(newJ, np.uint8)]); Wall = np.vstack([W, np.array(newW, np.float32)])
Iall = np.vstack([I, np.array(Inew, int)])
assert len(Pall) < 65535
at["POSITION"] = add_acc(Pall.astype("<f4"), 5126, "VEC3", True)
at["NORMAL"] = add_acc(Nall.astype("<f4"), 5126, "VEC3")
at["TEXCOORD_0"] = add_acc(Uall.astype("<f4"), 5126, "VEC2")
at["JOINTS_0"] = add_acc(Jall.astype("<u1"), 5121, "VEC4")
at["WEIGHTS_0"] = add_acc(Wall.astype("<f4"), 5126, "VEC4")
pr["indices"] = add_acc(Iall.ravel().astype("<u2"), 5123, "SCALAR")
j["buffers"][0]["byteLength"] = len(bn)
js = json.dumps(j, separators=(",", ":"), ensure_ascii=False).encode("utf-8"); js += b" " * ((4 - len(js) % 4) % 4)
tot = 12 + 8 + len(js) + 8 + len(bn)
open(DST, "wb").write(struct.pack("<4sII", b"glTF", 2, tot) + struct.pack("<I4s", len(js), b"JSON") + js + struct.pack("<I4s", len(bn), b"BIN\x00") + bytes(bn))
print("wrote", DST)