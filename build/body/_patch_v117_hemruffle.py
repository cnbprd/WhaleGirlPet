# -*- coding: utf-8 -*-
"""v117: rebuild prim3 skirt-bottom white frill (192v/192tri, joints 89..108) as a smooth 48-seg scalloped ruffle."""
import json, struct
import numpy as np

SRC = r"F:\WhaleGirlPet\3d\assets\models\whale_girl_b1_maid_v116_flukefat.vrm"
DST = r"F:\WhaleGirlPet\3d\assets\models\whale_girl_b1_maid_v117_hemruffle.vrm"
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

tr = np.array([0, -0.0014426539521596544, 0]); pr = j["meshes"][6]["primitives"][3]; at = pr["attributes"]
P = acc(at["POSITION"]).astype(float) + tr; U = acc(at["TEXCOORD_0"]); J = acc(at["JOINTS_0"]); W = acc(at["WEIGHTS_0"]).astype("<f4"); I = acc(acc(pr["indices"]).ravel() if False else pr["indices"]).ravel().reshape(-1, 3).astype(int)
assert j["accessors"][at["JOINTS_0"]]["componentType"] == 5121 and j["accessors"][pr["indices"]]["componentType"] == 5123
rad = np.hypot(P[:, 0], P[:, 2]); hem = (P[:, 1] < 0.80) & (rad > 0.18)
hidx = np.where(hem)[0]; hset = set(hidx.tolist())
htri = np.array([all(v in hset for v in t) for t in I]); keep_tri = I[~htri]; rem_tri = I[htri]
print("hem verts", len(hidx), "hem tris", len(rem_tri), "kept tris", len(keep_tri))
P_h = P[hidx]
cx = (P_h[:, 0].min() + P_h[:, 0].max()) / 2; cz = (P_h[:, 2].min() + P_h[:, 2].max()) / 2
top = P_h[P_h[:, 1] > 0.73]; bot = P_h[P_h[:, 1] < 0.705]
def rr(Q): return np.hypot(Q[:, 0] - cx, Q[:, 2] - cz)
print("center %.4f %.4f  top(y%.3f) r %.4f..%.4f mean %.4f  bot(y%.3f) r %.4f..%.4f mean %.4f" % (cx, cz, top[:, 1].mean(), rr(top).min(), rr(top).max(), rr(top).mean(), bot[:, 1].mean(), rr(bot).min(), rr(bot).max(), rr(bot).mean()))
# use actual top/bottom ring radii (ellipse-like: fit Rx, Rz)
def axes(Q):
    return (Q[:, 0].max() - Q[:, 0].min()) / 2, (Q[:, 2].max() - Q[:, 2].min()) / 2
tx, tz = axes(top); bx, bz = axes(bot)
print("top ellipse Rx %.4f Rz %.4f | bot Rx %.4f Rz %.4f" % (tx, tz, bx, bz))

# new ruffle: 48 segs, 5 rings, scallop cos(24 theta), grows outward/downward
SEG = 96; THETA = np.linspace(0, 2 * np.pi, SEG, endpoint=False); NTH = 16; PH = 0.0
RINGS = [  # (y, scale, rw, yw) scale relative to interpolated top/bottom ellipse, rw radial wave, yw vertical wave
    (0.7410, 1.005, 0.000, 0.000),
    (0.7290, 1.030, 0.006, 0.002),
    (0.7150, 1.060, 0.018, 0.004),
    (0.7010, 1.090, 0.034, 0.007),
    (0.6870, 1.118, 0.050, 0.009),
]
newP = []; newN = []; newJ = []; newW = []; newU = []
# weights via IDW over nearest 3 hem verts
def weights_at(pt):
    d = np.linalg.norm(P_h - pt, axis=1); nn = np.argsort(d)[:3]; w = 1.0 / (d[nn] + 1e-6)
    acc_w = {}
    for k, vi in zip(nn, w):
        for jj, ww in zip(J[hidx[k]], W[hidx[k]]):
            if jj != 0 or ww > 0:
                acc_w[int(jj)] = acc_w.get(int(jj), 0.0) + ww * k
    items = sorted(acc_w.items(), key=lambda kv: -kv[1])[:4]
    tot = sum(v for _, v in items); jj = np.zeros(4, "<u1"); ww = np.zeros(4, "<f4")
    for k, (a, v) in enumerate(items): jj[k] = a; ww[k] = v / tot
    return jj, ww

grid = []
for ri, (y, sc, rw, yw) in enumerate(RINGS):
    # interpolate ellipse axes between top and bottom rings
    fy = np.clip((y - bot[:, 1].mean()) / (top[:, 1].mean() - bot[:, 1].mean()), 0, 1)
    Rx = bx + (tx - bx) * fy; Rz = bz + (tz - bz) * fy
    row = []
    for si, th in enumerate(THETA):
        w = np.cos(NTH * th + PH); w01 = 0.5 + 0.5 * w
        d = (sc + rw * w01) / sc
        x = cx + Rx * sc * d * np.sin(th); z = cz + Rz * sc * d * np.cos(th)
        yy = y - yw * w01
        row.append(len(newP)); newP.append([x, yy, z])
        # normal roughly radial outward, slant down
        nr = np.array([np.sin(th) / Rx, 0.25, np.cos(th) / Rz]); nr /= np.linalg.norm(nr); newN.append(nr)
        jj, ww = weights_at(np.array([x, yy, z])); newJ.append(jj); newW.append(ww); newU.append([0.21875, 0.5])
    grid.append(row)
newP = np.array(newP); newN = np.array(newN); newJ = np.array(newJ); newW = np.array(newW); newU = np.array(newU, "<f4")
newI = []
for r in range(len(RINGS) - 1):
    for s in range(SEG):
        a = grid[r][s]; b_ = grid[r][(s + 1) % SEG]; c = grid[r + 1][s]; d_ = grid[r + 1][(s + 1) % SEG]
        newI.append([a, c, b_]); newI.append([b_, c, d_])
newI = np.array(newI)
print("new ruffle", len(newP), "v", len(newI), "tri; y %.3f..%.3f x %.3f..%.3f z %.3f..%.3f" % (newP[:, 1].min(), newP[:, 1].max(), newP[:, 0].min(), newP[:, 0].max(), newP[:, 2].min(), newP[:, 2].max()))
# fix winding so face normal ~ newN
flips = 0
for t in range(len(newI)):
    a, b_, c = newI[t]; fn = np.cross(newP[b_] - newP[a], newP[c] - newP[a])
    if fn @ newN[a] < 0: newI[t] = [a, c, b_]; flips += 1
print("winding flips", flips)

# rebuild prim3: drop old hem verts, keep others, append new
keep_v = np.ones(len(P), bool); keep_v[hidx] = False
remap = -np.ones(len(P), int); remap[keep_v] = np.arange(keep_v.sum())
base = int(keep_v.sum())
Pk = P[keep_v]; Nk = acc(at["NORMAL"])[keep_v].astype(float); Uk = U[keep_v]; Jk = J[keep_v]; Wk = W[keep_v]
Pv = np.concatenate([Pk, newP]).astype("<f4"); Nv = np.concatenate([Nk, newN]).astype("<f4"); Uv = np.concatenate([Uk, newU]).astype("<f4")
Jv = np.concatenate([Jk, newJ]).astype("<u1"); Wv = np.concatenate([Wk, newW]).astype("<f4")
It = remap[keep_tri]; assert (It >= 0).all(); Iv = np.concatenate([It.ravel(), (newI + base).ravel()]).astype("<u2")
print("prim3 after:", len(Pv), "v", len(Iv) // 3, "tri")

at["POSITION"] = add_acc((Pv - tr).astype("<f4"), 5126, "VEC3", True)
at["NORMAL"] = add_acc(Nv.astype("<f4"), 5126, "VEC3")
at["TEXCOORD_0"] = add_acc(Uv, 5126, "VEC2")
at["JOINTS_0"] = add_acc(Jv, 5121, "VEC4")
at["WEIGHTS_0"] = add_acc(Wv, 5126, "VEC4")
pr["indices"] = add_acc(Iv, 5123, "SCALAR")
j["buffers"][0]["byteLength"] = len(bn)
js = json.dumps(j, separators=(",", ":"), ensure_ascii=False).encode("utf-8"); js += b" " * ((4 - len(js) % 4) % 4)
tot = 12 + 8 + len(js) + 8 + len(bn)
open(DST, "wb").write(struct.pack("<4sII", b"glTF", 2, tot) + struct.pack("<I4s", len(js), b"JSON") + js + struct.pack("<I4s", len(bn), b"BIN\x00") + bytes(bn))
print("wrote", DST)
