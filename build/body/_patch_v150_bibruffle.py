# -*- coding: utf-8 -*-
"""v150 bibruffle — make the apron bib sit in front of the bodice bust + add a light top-edge ruffle.

v149 chest close-up showed the white apron bib (MaidOutfitMesh prim1, top edge y=1.283) sinking to z=0.157 at
x=0 while the navy bodice (prim0) bulges to z~0.208 at x=+-0.04..0.08, so the bodice poked through the bib's
upper area as two jagged navy bites on either side of the button column.

Two-part fix (all on MaidOutfitMesh prim1, cell1 white, material 6, joints/weights untouched or nearest-copied):
  A) warp: for bib verts with y in [1.16, 1.283] and z>0.10, push z up to at least envelope(x,y)+0.006 with a
     smooth ramp from y=1.16 (weight 0) to 1.24 (weight 1) — the bib now wraps OVER the bust, bites gone.
     (envelope = 92nd percentile z of bodice+bib verts in a 6cm x 3.2cm window around (x,y)).
  B) ruffle: append a 4-row x 29-col strip riding the top edge, y 1.277..1.306, z = envelope + 0.011 +
     0.0035*cos(2*pi*i/6) (~4.5 soft pleats), slightly wavy top edge; gives the bib a real 3D frilled rim
     above the edge without touching the top button (y<=1.279, x +-0.009).
Base = v149 VRM.
"""
import json, struct
import numpy as np

SRC = r"F:\WhaleGirlPet\3d\assets\models\whale_girl_b1_maid_v149_waistbow2.vrm"
DST = r"F:\WhaleGirlPet\3d\assets\models\whale_girl_b1_maid_v150_bibruffle.vrm"
UV_WHITE = np.array([1.5 / 16.0, 0.5])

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


def prim(mi, pi):
    pr = j["meshes"][mi]["primitives"][pi]; at = pr["attributes"]
    return dict(pr=pr, P=acc(at["POSITION"]).astype(float), N=acc(at["NORMAL"]).astype(float), U=acc(at["TEXCOORD_0"]).astype(float),
                J=acc(at["JOINTS_0"]).astype(np.uint8), W=acc(at["WEIGHTS_0"]).astype("<f4"),
                I=acc(pr["indices"]).ravel().reshape(-1, 3).astype(int))


A = prim(6, 1)   # white apron bib/skirt panel
B = prim(6, 0)   # navy bodice
env_pts = np.vstack([A["P"], B["P"], B["P"] * 0 + 0])  # all verts of bib + bodice
env_pts = np.vstack([A["P"], B["P"][(B["P"][:, 2] > 0.10) & (B["P"][:, 1] > 1.05) & (B["P"][:, 1] < 1.40)]])


def zenv(x, y, dx=0.030, dy=0.016):
    m = (np.abs(env_pts[:, 0] - x) < dx) & (np.abs(env_pts[:, 1] - y) < dy) & (env_pts[:, 2] > 0.12)
    return float(np.percentile(env_pts[m, 2], 92)) if m.sum() >= 3 else 0.20


# ---- A) push bib upper verts in front of the bust ----
P = A["P"].copy()
moved = 0; maxpush = 0.0
for i in range(len(P)):
    x, y, z = P[i]
    if 1.16 < y <= 1.290 and abs(x) < 0.13 and z > 0.10:
        w = min(1.0, (y - 1.16) / 0.08)
        target = zenv(x, y) + 0.008
        if z < target:
            dz = w * (target - z)
            P[i, 2] = z + dz; moved += 1; maxpush = max(maxpush, dz)
print("bib verts pushed:", moved, "max dz %.3f" % maxpush)

# ---- B) ruffle strip along the top edge ----
xs = np.linspace(-0.108, 0.108, 29)
ys = np.array([1.310, 1.301, 1.293, 1.286])
NY, NX = len(ys), len(xs)
V = np.zeros((NY, NX, 3))
for jy, y in enumerate(ys):
    for ix, x in enumerate(xs):
        ph = 2 * np.pi * ix / 6.0 + 0.25 * jy
        taper = min(1.0, (xs.max() - abs(x)) / 0.020 + 0.2)
        p = 0.0025 * np.cos(ph) * taper
        yy = y + (0.004 * np.cos(ph) + 0.002 * np.sin(ph)) * taper if jy == 0 else y
        V[jy, ix] = (x, yy, zenv(x, min(y, 1.296)) + 0.013 + p)
Vf = V.reshape(-1, 3)
F = []
for jy in range(NY - 1):
    for ix in range(NX - 1):
        a = jy * NX + ix; b_ = a + 1; c = a + NX + 1; d = a + NX
        F += [(a, b_, c), (a, c, d)]
F = np.array(F, int)
Nn = np.zeros_like(Vf)
for t in F:
    a, b_, c = t; n = np.cross(Vf[b_] - Vf[a], Vf[c] - Vf[a]); Nn[a] += n; Nn[b_] += n; Nn[c] += n
Nn /= np.maximum(np.linalg.norm(Nn, axis=1, keepdims=True), 1e-12)
for i, t in enumerate(F):
    a, b_, c = t; n = np.cross(Vf[b_] - Vf[a], Vf[c] - Vf[a])
    if n @ Nn[a] < 0: F[i] = (a, c, b_)

bib_idx = np.nonzero((A["P"][:, 1] > 1.18) & (A["P"][:, 1] < 1.30) & (A["P"][:, 2] > 0.12))[0]
bp = A["P"][bib_idx]
Jadd = np.zeros((len(Vf), 4), np.uint8); Wadd = np.zeros((len(Vf), 4), "<f4")
for i, p in enumerate(Vf):
    k = bib_idx[np.argmin(((bp - p) ** 2).sum(1))]
    Jadd[i] = A["J"][k]; Wadd[i] = A["W"][k]
Wadd = Wadd / Wadd.sum(1, keepdims=True)
print("ruffle joints:", dict(zip(*np.unique(Jadd[:, 0], return_counts=True))))

V0 = len(P)
Pv = np.vstack([P, Vf]); Nv = np.vstack([A["N"], Nn]); Uv = np.vstack([A["U"], np.tile(UV_WHITE, (len(Vf), 1))])
Jv = np.vstack([A["J"], Jadd]); Wv = np.vstack([A["W"], Wadd])
Iv = np.vstack([A["I"], F + V0]).astype("<u2")
assert len(Pv) < 65536
print("prim1 verts %d -> %d, tris %d -> %d, ruffle bbox %s -> %s" % (len(A["P"]), len(Pv), len(A["I"]), len(Iv), Vf.min(0).round(3), Vf.max(0).round(3)))
at = A["pr"]["attributes"]
at["POSITION"] = add_acc(Pv.astype("<f4"), 5126, "VEC3", True)
at["NORMAL"] = add_acc(Nv.astype("<f4"), 5126, "VEC3")
at["TEXCOORD_0"] = add_acc(Uv.astype("<f4"), 5126, "VEC2")
at["JOINTS_0"] = add_acc(Jv.astype("<u1"), 5121, "VEC4")
at["WEIGHTS_0"] = add_acc(Wv.astype("<f4"), 5126, "VEC4")
A["pr"]["indices"] = add_acc(Iv.ravel().astype("<u2"), 5123, "SCALAR")
# ---- C) push the button column (prim4) out so it rides on the warped bib ----
Btn = prim(6, 4)
PB = Btn["P"].copy(); bm = 0
for i in range(len(PB)):
    x, y, z = PB[i]
    if 1.16 < y <= 1.290:
        w = min(1.0, (y - 1.16) / 0.08)
        target = z + w * max(0.0, zenv(x, y) + 0.012 - z)
        if z < target:
            PB[i, 2] = z + w * (target - z); bm += 1
print("button verts pushed:", bm)
atb = Btn["pr"]["attributes"]
atb["POSITION"] = add_acc(PB.astype("<f4"), 5126, "VEC3", True)
j["buffers"][0]["byteLength"] = len(bn)
js = json.dumps(j, separators=(",", ":"), ensure_ascii=False).encode("utf-8"); js += b" " * ((4 - len(js) % 4) % 4)
tot = 12 + 8 + len(js) + 8 + len(bn)
open(DST, "wb").write(struct.pack("<4sII", b"glTF", 2, tot) + struct.pack("<I4s", len(js), b"JSON") + js + struct.pack("<I4s", len(bn), b"BIN\x00") + bytes(bn))
print("wrote", DST)