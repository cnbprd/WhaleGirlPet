# -*- coding: utf-8 -*-
"""v161 goldband — rebuild the skirt hem gold band cleanly.
Problem (v160 close-ups): the gold decoration on the skirt hem (mesh6 p0, 1218 gold-UV triangles, 3189 verts, 677 disjoint
fragments) is a noisy shell sitting over the pleated navy skirt cone (navy rows only at y0.707 and y0.907). It intersects the
navy surface irregularly -> lumpy stripes and half-buried dots (crescents / triangles / squares) on the back view.
Fix: drop all gold-UV triangles/verts from p0, then append clean geometry sampled from the same navy cone profile:
  - navy base band shell (y 0.7335..0.7945, 40 cols x 8 rows) offset +3.0mm radially
  - two gold stripe ribbons (y 0.7374..0.7509 and 0.7779..0.7913) offset +4.2mm
  - 24 gold round dots (y centre 0.7642, r 5.6mm x 5.7mm) evenly spaced every 15 deg starting 0.5 deg, offset +4.4mm
UV stays on the MaidPalette solid swatches: navy u=0.03125, gold u=0.15625. JOINTS/WEIGHTS copied from nearest navy skirt vert.
"""
import json, struct
import numpy as np

SRC = r"F:\WhaleGirlPet\3d\assets\models\whale_girl_b1_maid_v160_stocktuck.vrm"
DST = r"F:\WhaleGirlPet\3d\assets\models\whale_girl_b1_maid_v161_goldband.vrm"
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
gold = np.isclose(U[:, 0], 0.15625, atol=1e-3)
navy = np.isclose(U[:, 0], 0.03125, atol=1e-3)
_G = P[gold]; _GY = _G[:, 1]
assert (_GY > 0.73).all() and (_GY < 0.80).all(), "unexpected gold vert outside hem band"
_gold_tri = gold[I].all(1); _any_gold = gold[I].any(1)
assert not (_any_gold & ~_gold_tri).any(), "mixed gold/navy tri"

# keep only non-gold triangles, compact vertices
I2 = I[~gold[I].any(1)]
used = np.unique(I2); remap = -np.ones(len(P), int); remap[used] = np.arange(len(used))
P, N, U, J, W = P[used], N[used], U[used], J[used], W[used]; I2 = remap[I2]
navy = navy[used]; print("after delete gold: verts", len(P), "tris", len(I2), "navy", int(navy.sum()))


def ring(y0, y1):
    m = navy & (P[:, 1] > y0) & (P[:, 1] < y1)
    Q = P[m]; th = np.degrees(np.arctan2(Q[:, 0], Q[:, 2])); r = np.hypot(Q[:, 0], Q[:, 2])
    o = np.argsort(th); return th[o], r[o]


tA, rA = ring(0.7077, 0.7084); tB, rB = ring(0.9082, 0.9090)
assert len(tA) == 40 and len(tB) == 40, (len(tA), len(tB))
yA, yB = 0.7081, 0.9086


def interp(th, tt, rr):
    # circular linear interpolation r(theta), th sorted within (-180,180)
    th = np.array(th, float); rr = np.array(rr, float)
    x = np.concatenate([th - 360, th, th + 360]); y = np.concatenate([rr, rr, rr])
    return np.interp(tt, x, y)


def surf(theta_deg, y):
    r = rA_i(theta_deg) + (rB_i(theta_deg) - rA_i(theta_deg)) * np.clip((y - yA) / (yB - yA), 0, 1)
    th = np.radians(theta_deg); return np.stack([r * np.sin(th), y, r * np.cos(th)], -1)


rA_i = lambda t: interp(tA, t, rA); rB_i = lambda t: interp(tB, t, rB)
cols = np.sort(tB)  # 40 column angles around
colN = len(cols)
# navy skirt reference verts for skin weights
nm = navy & (P[:, 1] > 0.70) & (P[:, 1] < 0.92); Pref = P[nm]; Jref = J[nm]; Wref = W[nm]


def nearest_jw(pos):
    dd = ((Pref - pos) ** 2).sum(1); k = int(np.argmin(dd)); return Jref[k].copy(), Wref[k].copy()


newP, newN, newU, newJ, newW, newI = [], [], [], [], [], []
vbase = len(P)


def emit_grid(yrows, ncols, off, uval):
    """emit a (rows x ncols+1) cylindrical patch around theta, offset radially outward; returns nothing, appends to lists"""
    rows = len(yrows); start = vbase + len(newP)
    pos = np.zeros((rows, ncols + 1, 3))
    for i, y in enumerate(yrows):
        for k in range(ncols + 1):
            t = cols[k % ncols] + (360 if k == ncols else 0)
            p = surf(t, y); th = np.radians(t); rad = np.array([np.sin(th), 0.0, np.cos(th)])
            pos[i, k] = p + rad * off
    # normals by finite differences on unwrapped theta grid
    for i in range(rows):
        for k in range(ncols + 1):
            p = pos[i, k]
            if k == 0: dpdt = pos[i, 1] - pos[i, 0]
            elif k == ncols: dpdt = pos[i, ncols] - pos[i, ncols - 1]
            else: dpdt = pos[i, k + 1] - pos[i, k - 1]
            if i == 0: dpdy = pos[1, k] - pos[0, k]
            elif i == rows - 1: dpdy = pos[rows - 1, k] - pos[rows - 2, k]
            else: dpdy = pos[i + 1, k] - pos[i - 1, k]
            n = np.cross(dpdt, dpdy); ln = np.linalg.norm(n)
            if ln < 1e-12: n = np.array([np.sin(np.radians(cols[k % ncols])), 0, np.cos(np.radians(cols[k % ncols]))])
            else: n = n / ln
            th = np.radians(cols[k % ncols])
            if n[0] * np.sin(th) + n[2] * np.cos(th) < 0: n = -n
            newP.append(p); newN.append(n); newU.append([uval, 0.5])
            jj, ww = nearest_jw(p); newJ.append(jj); newW.append(ww)
    for i in range(rows - 1):
        for k in range(ncols):
            a = start + i * (ncols + 1) + k; b2 = a + 1; c = a + (ncols + 1); d = c + 1
            newI.append([a, b2, c]); newI.append([b2, d, c])


# 1) navy base band
emit_grid(np.linspace(0.7335, 0.7945, 9), colN, 0.0030, 0.03125)
# 2) gold stripes (lower & upper)
emit_grid([0.7374, 0.7509], colN, 0.0042, 0.15625)
emit_grid([0.7779, 0.7913], colN, 0.0042, 0.15625)
# 3) dots
yC = 0.7642; nd = 10
for d in range(24):
    thC = 0.5 + d * 15.0
    rmid = float(rA_i(thC) + (rB_i(thC) - rA_i(thC)) * (yB - yC) / (yB - yA))
    dang = np.degrees(0.0056 / rmid); dy = 0.0057
    cen = surf(thC, yC) + np.array([np.sin(np.radians(thC)), 0, np.cos(np.radians(thC))]) * 0.0044
    start = vbase + len(newP); lstart = len(newP)
    ringp = []
    for l in range(nd):
        a = 2 * np.pi * l / nd; t = thC + dang * np.cos(a); y = yC + dy * np.sin(a)
        p = surf(t, y) + np.array([np.sin(np.radians(t)), 0, np.cos(np.radians(t))]) * 0.0044
        ringp.append(p)
    # append center then ring
    pts = [cen] + ringp
    for idx, p in enumerate(pts):
        if idx == 0: t = thC
        else: t = thC + dang * np.cos(2 * np.pi * (idx - 1) / nd)
        n = np.array([np.sin(np.radians(t)), 0.0, np.cos(np.radians(t))])
        newP.append(p); newN.append(n); newU.append([0.15625, 0.5])
        jj, ww = nearest_jw(p); newJ.append(jj); newW.append(ww)
    c0 = start
    for l in range(nd):
        a1 = start + 1 + l; a2 = start + 1 + ((l + 1) % nd)
        # ensure outward winding
        e1 = newP[lstart + 1 + l] - newP[lstart]; e2 = newP[lstart + 1 + ((l + 1) % nd)] - newP[lstart]; nn = np.cross(e1, e2)
        rad = np.array([np.sin(np.radians(thC)), 0, np.cos(np.radians(thC))])
        newI.append([c0, a1, a2] if nn.dot(rad) > 0 else [c0, a2, a1])

Pall = np.vstack([P, np.array(newP)]); Nall = np.vstack([N, np.array(newN)]); Uall = np.vstack([U, np.array(newU)])
Jall = np.vstack([J, np.array(newJ, np.uint8)]); Wall = np.vstack([W, np.array(newW, np.float32)])
Iall = np.vstack([I2, np.array(newI, int)]).astype("<u2")
print("after rebuild: verts", len(Pall), "tris", len(Iall), "(+%d new verts, net tris %d)" % (len(newP), len(Iall) - 26522))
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