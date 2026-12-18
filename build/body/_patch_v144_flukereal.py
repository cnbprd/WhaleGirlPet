# -*- coding: utf-8 -*-
"""v144: FIX index offset bug from v137-v143 (appended lobe indices were missing +len(P), so lobes pointed at old stalk verts 0..143 and never rendered). Same crescent two-lobe shape as v143.
Base = v136 (old 76v fluke still present there): drop its 148 tris, append two closed thin shells.
Each lobe: 9 sections x 4 across-width verts, top+bottom layers, centred on a quadratic Bezier
root(±0.015,0.02) -> ctrl(±0.065,0.27) -> tip(±0.205,0.445), thickness 8mm->2mm tapering to edges."""
import json, struct
import numpy as np
from collections import defaultdict

SRC = r"F:\WhaleGirlPet\3d\assets\models\whale_girl_b1_maid_v136_flukenotch.vrm"
DST = r"F:\WhaleGirlPet\3d\assets\models\whale_girl_b1_maid_v144_flukereal.vrm"
tr = np.array([0.0, -0.0014426539521596544, 0.0])
N_HAT = np.array([0.97, 0.03, -0.24]); N_HAT /= np.linalg.norm(N_HAT)
SCALE = 1.0
NS, NC = 9, 4
W_MAX, W_ROOT, W_TIP = 0.098, 0.020, 0.004
T_ROOT, T_TIP = 0.0080, 0.0022
ROOT_EMBED = 0.012
CURL_Q = 0.075   # tips curl inward along -s*Q (t^2) for crescent/heart silhouette
BOW_N = 0.035    # mid-lobe bows outward along N_HAT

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


pr = j["meshes"][4]["primitives"][0]; at = pr["attributes"]
P0 = acc(at["POSITION"]).astype(float); P = P0 + tr
N = acc(at["NORMAL"]).astype(float); U = acc(at["TEXCOORD_0"]).astype(float)
J = acc(at["JOINTS_0"]).astype(np.uint8); W = acc(at["WEIGHTS_0"]).astype("<f4")
I = acc(pr["indices"]).ravel().reshape(-1, 3).astype(int)
assert len(P) == 475 and len(I) == 856

par = list(range(len(P)))
def find(x):
    while par[x] != x: par[x] = par[par[x]]; x = par[x]
    return x
for t in I:
    a, b_, c = find(t[0]), find(t[1]), find(t[2]); par[b_] = a; par[c] = a
comp = defaultdict(list)
for i in np.unique(I): comp[find(i)].append(int(i))
fl = sorted([sorted(v) for v in comp.values() if len(v) == 76][0])
st = sorted([sorted(v) for v in comp.values() if len(v) == 361][0])
fmask = np.zeros(len(P), bool); fmask[fl] = True
keep_tris = I[~fmask[I].all(axis=1)]
print("drop fluke tris", int(fmask[I].all(axis=1).sum()), "keep", len(keep_tris))
S = P[st]; Q = P[fl]
d = np.linalg.norm(S[:, None, :] - Q[None, :, :], axis=2)
O = S[np.unravel_index(d.argmin(), d.shape)[0]].copy()
print("stalk end O", O.round(3))

P_AX = np.array([0.0, 1.0, 0.0]); P_AX = P_AX - (P_AX @ N_HAT) * N_HAT; P_AX /= np.linalg.norm(P_AX)
Q_AX = np.cross(P_AX, N_HAT); Q_AX /= np.linalg.norm(Q_AX)
print("Q_AX", Q_AX.round(3), "P_AX", P_AX.round(3), "N", N_HAT.round(3))


def bez(t, s):
    p0 = np.array([s * 0.015, 0.020]); p1 = np.array([s * 0.115, 0.255]); p2 = np.array([s * 0.240, 0.430])
    p0 = p0 * 1.0; p1 = p1; p2 = p2
    return (1 - t) ** 2 * p0 + 2 * (1 - t) * t * p1 + t * t * p2


def bez_tan(t, s):
    p0 = np.array([s * 0.015, 0.020]); p1 = np.array([s * 0.115, 0.255]); p2 = np.array([s * 0.240, 0.430])
    d = 2 * (1 - t) * (p1 - p0) + 2 * t * (p2 - p1)
    return d / np.linalg.norm(d)


V = []; VN = []; all_tris = []
for s in (+1.0, -1.0):
    base = len(V)
    for i in range(NS):
        t = i / (NS - 1)
        c2 = bez(t, s) * SCALE
        tg = bez_tan(t, s); pp = np.array([-tg[1], tg[0]])
        # width profile: fat mid, pointed tip
        w = W_ROOT + (W_MAX - W_ROOT) * np.sin(np.pi * (t ** 0.85)) ** 0.9
        w = w * (1 - t ** 3) + W_TIP * (t ** 3)
        th0 = (T_ROOT + (T_TIP - T_ROOT) * t) * SCALE
        for k in range(NCc_ := NC):
            u = -1.0 + 2.0 * k / (NC - 1)
            q2 = c2 + u * w * pp
            th = th0 * max(0.18, 1 - 0.82 * u * u)
            q2[0] -= s * CURL_Q * (t ** 2.0)
            pos = O + q2[0] * Q_AX + (q2[1] - ROOT_EMBED) * P_AX + N_HAT * (BOW_N * np.sin(np.pi * t))
            V.append(pos + N_HAT * th); VN.append((N_HAT + 0.25 * u * (pp[0] * Q_AX + pp[1] * P_AX)))
            V.append(pos - N_HAT * th); VN.append((-N_HAT + 0.25 * u * (pp[0] * Q_AX + pp[1] * P_AX)))
    # index helpers
    def top(i, k): return base + (i * NC + k) * 2
    def bot(i, k): return base + (i * NC + k) * 2 + 1
    loc = []
    for i in range(NS - 1):
        for k in range(NC - 1):
            a, b_, c, d_ = top(i, k), top(i, k + 1), top(i + 1, k + 1), top(i + 1, k)
            loc.append((a, b_, c)); loc.append((a, c, d_))
            a, b_, c, d_ = bot(i, k), bot(i, k + 1), bot(i + 1, k + 1), bot(i + 1, k)
            loc.append((a, c, b_)); loc.append((a, d_, c))
    # rim: k=0 edge, k=NC-1 edge, i=0 root cap, i=NS-1 tip cap
    for i in range(NS - 1):
        loc.append((top(i, 0), top(i + 1, 0), bot(i + 1, 0))); loc.append((top(i, 0), bot(i + 1, 0), bot(i, 0)))
        loc.append((top(i, NC - 1), bot(i + 1, NC - 1), top(i + 1, NC - 1))); loc.append((top(i, NC - 1), bot(i, NC - 1), bot(i + 1, NC - 1)))
    for k in range(NC - 1):
        loc.append((top(0, k), bot(0, k), bot(0, k + 1))); loc.append((top(0, k), bot(0, k + 1), top(0, k + 1)))
        loc.append((top(NS - 1, k), bot(NS - 1, k + 1), bot(NS - 1, k))); loc.append((top(NS - 1, k), top(NS - 1, k + 1), bot(NS - 1, k + 1)))
    # orientation: per-triangle decide by comparing to outward guess
    loc = np.array(loc, int)
    Varr = np.array(V)
    for ti in range(len(loc)):
        a, b_, c = loc[ti]
        nrm = np.cross(Varr[b_] - Varr[a], Varr[c] - Varr[a])
        cen = Varr[[a, b_, c]].mean(0)
        # outward guess: for top tris sign of N_HAT at verts; fallback: from shell axis
        is_top = (a - base) % 2 == 0 and (b_ - base) % 2 == 0 and (c - base) % 2 == 0
        is_bot = (a - base) % 2 == 1 and (b_ - base) % 2 == 1 and (c - base) % 2 == 1
        if is_top:
            if nrm @ N_HAT < 0: loc[ti] = (a, c, b_)
        elif is_bot:
            if nrm @ N_HAT > 0: loc[ti] = (a, c, b_)
        else:
            # rim: outward in-plane from section centroid
            i = (a - base) // (2 * NC); c2 = bez(i / (NS - 1), s)
            axis = O + c2[0] * Q_AX + (c2[1] - ROOT_EMBED) * P_AX
            outv = cen - axis; outv -= (outv @ N_HAT) * N_HAT
            if nrm @ outv < 0: loc[ti] = (a, c, b_)
    all_tris.append(loc)

tris = np.vstack(all_tris) + len(P)   # offset into stacked [P; V]
V = np.array(V); VN = np.array(VN); VN /= np.linalg.norm(VN, axis=1, keepdims=True)
nv = len(V)
print("new lobes verts", nv, "tris", len(tris), "bbox x[%.3f,%.3f] y[%.3f,%.3f] z[%.3f,%.3f]" % (V[:, 0].min(), V[:, 0].max(), V[:, 1].min(), V[:, 1].max(), V[:, 2].min(), V[:, 2].max()))

d2 = ((V[:, None, :] - Q[None, :, :]) ** 2).sum(2); nn_idx = d2.argmin(1)
Jadd = np.array([J[fl[k]] for k in nn_idx], dtype=np.uint8)
Wadd = np.array([W[fl[k]] for k in nn_idx], dtype="<f4")
Uadd = np.empty((nv, 2), float); Uadd[: NS * NC * 2] = (0.78125, 0.5); Uadd[NS * NC * 2:] = (0.84375, 0.5)

Pv = np.vstack([P, V]) - tr
Nv = np.vstack([N, VN]); Uv = np.vstack([U, Uadd]); Jv = np.vstack([J, Jadd]); Wv = np.vstack([W, Wadd])
Iv = np.vstack([keep_tris, tris]).astype("<u2")
assert len(Iv) < 65536
print("after: verts", len(Pv), "tris", len(Iv))

at["POSITION"] = add_acc(Pv.astype("<f4"), 5126, "VEC3", True)
at["NORMAL"] = add_acc(Nv.astype("<f4"), 5126, "VEC3")
at["TEXCOORD_0"] = add_acc(Uv.astype("<f4"), 5126, "VEC2")
at["JOINTS_0"] = add_acc(Jv.astype("<u1"), 5121, "VEC4")
at["WEIGHTS_0"] = add_acc(Wv.astype("<f4"), 5126, "VEC4")
pr["indices"] = add_acc(Iv.ravel().astype("<u2"), 5123, "SCALAR")
j["buffers"][0]["byteLength"] = len(bn)
js = json.dumps(j, separators=(",", ":"), ensure_ascii=False).encode("utf-8"); js += b" " * ((4 - len(js) % 4) % 4)
tot = 12 + 8 + len(js) + 8 + len(bn)
open(DST, "wb").write(struct.pack("<4sII", b"glTF", 2, tot) + struct.pack("<I4s", len(js), b"JSON") + js + struct.pack("<I4s", len(bn), b"BIN\x00") + bytes(bn))
print("wrote", DST)



