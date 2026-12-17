# -*- coding: utf-8 -*-
"""v107: turn the single broad gold hem band (prim0, 640v/320tri) into a double pinstripe trim + diamond dots."""
import json, struct
import numpy as np

SRC = r"F:\WhaleGirlPet\3d\assets\models\whale_girl_b1_maid_v106_hairwave.vrm"
DST = r"F:\WhaleGirlPet\3d\assets\models\whale_girl_b1_maid_v107_goldtrim.vrm"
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

mi = 6; node = [n for n in j["nodes"] if n.get("mesh") == mi][0]; tr = np.array(node.get("translation", [0, 0, 0]), float)
pr = j["meshes"][mi]["primitives"][0]; at = pr["attributes"]
P = acc(at["POSITION"]).astype(float) + tr; N = acc(at["NORMAL"]).astype(float); U = acc(at["TEXCOORD_0"]).astype(float)
J = acc(at["JOINTS_0"]); W = acc(at["WEIGHTS_0"]).astype(float); I = acc(pr["indices"]).ravel().reshape(-1, 3).astype(int)
assert j["accessors"][at["JOINTS_0"]]["componentType"] == 5121 and j["accessors"][pr["indices"]]["componentType"] == 5123
gold = set(np.where(np.round(U[:, 0] * 16 - 0.5) == 2)[0].tolist())
keep_tris = [t for t in I if not any(int(v) in gold for v in t)]
gold_tris = [t for t in I if all(int(v) in gold for v in t)]
print("prim0", len(P), "gold tris", len(gold_tris), "keep", len(keep_tris))

YMIN = 0.7355; YMAX = 0.7905
BANDS = [(0.7765, 0.7910), (0.7350, 0.7495)]   # upper / lower pinstripe (14.5mm each, ~27mm gap)
DOT_Y = 0.7628; DOT_DX = 0.0100; DOT_DY = 0.0140; DOT_OUT = 0.0030; DOT_EVERY = 6   # diamonds between stripes

# vertex record = [px,py,pz, nx,ny,nz, u,v, j0..j3, w0..w3]
def get_rec(i): return (P[i], N[i], U[i], J[i].astype(float), W[i].astype(float))
def rec_arr(recs):
    Pn = np.array([r[0] for r in recs]); Nn = np.array([r[1] for r in recs]); Un = np.array([r[2] for r in recs])
    Jn = np.array([r[3] for r in recs]); Wn = np.array([r[4] for r in recs]); return Pn, Nn, Un, Jn, Wn

def interp(a, b_, t):
    pa, na, ua, ja, wa = a; pb, nb, ub, jb, wb = b_
    p = pa + (pb - pa) * t; n = na + (nb - na) * t; nl = np.linalg.norm(n); n = n / nl if nl > 1e-9 else n
    u = ua + (ub - ua) * t
    w = wa + (wb - wa) * t; w = w / max(w.sum(), 1e-9)
    jv = ja if t < 0.5 else jb
    return (p, n, u, jv, w)

def clip(recs, ylo=None, yhi=None):
    """clip polygon (list of vertex records) against y>=ylo and/or y<=yhi"""
    out = recs
    if yhi is not None:
        res = []
        for k in range(len(out)):
            a = out[k]; b_ = out[(k + 1) % len(out)]; ya = a[0][1]; yb = b_[0][1]
            ia = ya <= yhi; ib = yb <= yhi
            if ia: res.append(a)
            if ia != ib:
                t = (yhi - ya) / (yb - ya); res.append(interp(a, b_, t))
        out = res
    if ylo is not None:
        res = []
        for k in range(len(out)):
            a = out[k]; b_ = out[(k + 1) % len(out)]; ya = a[0][1]; yb = b_[0][1]
            ia = ya >= ylo; ib = yb >= ylo
            if ia: res.append(a)
            if ia != ib:
                t = (ylo - ya) / (yb - ya); res.append(interp(a, b_, t))
        out = res
    return out

out_recs = []; out_tris = []; base = len(P)
def push(recs):
    global base
    verts = []
    for r in recs:
        p, n, u, jv, w = r
        verts.append((p, n, u, jv, w))
    start = len(out_recs); out_recs.extend(verts)
    return start

# 1) two pinstripes
for t in gold_tris:
    tri = [get_rec(int(v)) for v in t]
    for lo, hi in BANDS:
        poly = clip(tri, lo, hi)
        if len(poly) < 3: continue
        s = push(poly)
        for k in range(1, len(poly) - 1):
            out_tris.append([s, s + k, s + k + 1])
print("pinstripe verts", len(out_recs), "tris", len(out_tris))

# 2) diamonds between stripes: intersect each gold tri with y=DOT_Y, take edge midpoint, cluster by angle
ang = lambda p: float(np.arctan2(p[0], p[2]))
mids = []
for t in gold_tris:
    recs_t = [get_rec(int(v)) for v in t]
    cross = []
    for k in range(3):
        a = recs_t[k]; b_ = recs_t[(k + 1) % 3]; ya = a[0][1]; yb = b_[0][1]
        if (ya - DOT_Y) * (yb - DOT_Y) < 0:
            tt = (DOT_Y - ya) / (yb - ya); cross.append(interp(a, b_, tt))
    if len(cross) == 2:
        p_ = (cross[0][0] + cross[1][0]) * 0.5; n = cross[0][1] + cross[1][1]; nl = np.linalg.norm(n); n = n / nl if nl else n
        mids.append((ang(p_), p_, n, cross[0][2], cross[0][3], cross[0][4]))
mids.sort(key=lambda m: m[0])
clusters = []; cur = [mids[0]]
for m in mids[1:]:
    if abs(m[0] - cur[-1][0]) < 0.045: cur.append(m)
    else: clusters.append(cur); cur = [m]
clusters.append(cur)
print("mid samples", len(mids), "clusters", len(clusters))
pick = [c for i, c in enumerate(clusters) if i % 2 == 0]
recs_d = []
for c in pick:
    p_ = np.mean([m[1] for m in c], 0); n = np.mean([m[2] for m in c], 0); n = n / max(np.linalg.norm(n), 1e-9)
    u = np.array([0.15625, 0.5]); jv = c[0][4]; w = c[0][5]
    up = np.array([0.0, 1.0, 0.0]); tg = np.cross(up, n); tl = np.linalg.norm(tg)
    if tl < 1e-6: tg = np.array([1.0, 0, 0]); tl = 1.0
    tg = tg / tl
    pc = np.array([p_[0], DOT_Y, p_[2]]) + n * 0.0025
    recs_d.append((pc + up * DOT_DY, n, u, jv, w)); recs_d.append((pc + tg * DOT_DX, n, u, jv, w))
    recs_d.append((pc - up * DOT_DY, n, u, jv, w)); recs_d.append((pc - tg * DOT_DX, n, u, jv, w))
print("diamonds", len(pick))
for k in range(0, len(recs_d), 4):
    s = push(recs_d[k:k + 4])
    out_tris.append([s, s + 1, s + 2]); out_tris.append([s, s + 2, s + 3])
print("total new verts", len(out_recs), "new tris", len(out_tris))


Pn, Nn, Un, Jn, Wn = rec_arr(out_recs)
# append new verts to existing attribute arrays
P_all = np.concatenate([P, Pn], 0); N_all = np.concatenate([N, Nn], 0); U_all = np.concatenate([U, Un], 0)
J_all = np.concatenate([J, Jn.astype(np.uint8)], 0); W_all = np.concatenate([W, Wn.astype("<f4")], 0)
I_all = np.array(keep_tris + [[a + base, b_ + base, c + base] for a, b_, c in out_tris], "<u2")
at["POSITION"] = add_acc((P_all - tr).astype("<f4"), 5126, "VEC3", True)
at["NORMAL"] = add_acc(N_all.astype("<f4"), 5126, "VEC3")
at["TEXCOORD_0"] = add_acc(U_all.astype("<f4"), 5126, "VEC2")
at["JOINTS_0"] = add_acc(J_all, 5121, "VEC4")
at["WEIGHTS_0"] = add_acc(W_all.astype("<f4"), 5126, "VEC4")
pr["indices"] = add_acc(I_all.ravel(), 5123, "SCALAR")
print("prim0 final verts", len(P_all), "tris", len(I_all), "max idx", int(I_all.max()))

j["buffers"][0]["byteLength"] = len(bn)
js = json.dumps(j, separators=(",", ":"), ensure_ascii=False).encode("utf-8"); js += b" " * ((4 - len(js) % 4) % 4)
tot = 12 + 8 + len(js) + 8 + len(bn)
open(DST, "wb").write(struct.pack("<4sII", b"glTF", 2, tot) + struct.pack("<I4s", len(js), b"JSON") + js + struct.pack("<I4s", len(bn), b"BIN\x00") + bytes(bn))
print("wrote", DST)