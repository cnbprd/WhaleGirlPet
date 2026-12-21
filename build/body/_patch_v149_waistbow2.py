# -*- coding: utf-8 -*-
"""v149 waistbow2 — rework the back-waist white bow so the loops actually show below the long hair.

v146's bow (knot + two loops at y~1.068) sat behind Hair001 / LongHairMesh2, whose tips come down to
y~1.01-1.06 across x -0.25..0.25, so only the loop tips peeked out. Here we:
  * strip the v146 bow (last 150 verts / 280 tris appended to MaidOutfitMesh prim0 in v146)
  * re-add a larger bow dropped ~5.5 cm: knot at the waist (0, 1.062, -0.170), two loops centred at
    (+-0.090, 1.012, -0.184) radii (0.088, 0.050, 0.016), tilted +-0.30 rad around y so the outer ends
    follow the skirt's cylindrical back (skirt z: -0.194 at x=0 -> -0.154 at x=0.155), and two longer tails
    from (+-0.014, 1.050, -0.186) to (+-0.064, 0.855, -0.202).
Loops now span y 0.962..1.062: hair in x 0.05..0.20 ends at y>=1.03, so most of both loops is visible.
Base = v148 VRM. Same material (6 MaidPalette), UV cell1 white, joint 1 Spine, weight 1.
"""
import json, struct
import numpy as np

SRC = r"F:\WhaleGirlPet\3d\assets\models\whale_girl_b1_maid_v148_lace.vrm"
DST = r"F:\WhaleGirlPet\3d\assets\models\whale_girl_b1_maid_v149_waistbow2.vrm"
MESH, PRIM = 6, 0
UV_WHITE = (1.5 / 16.0, 0.5)
JOINT = 1
OLD_V, OLD_T = 150, 280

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


pr = j["meshes"][MESH]["primitives"][PRIM]; at = pr["attributes"]
P = acc(at["POSITION"]).astype(float); N = acc(at["NORMAL"]).astype(float); U = acc(at["TEXCOORD_0"]).astype(float)
J = acc(at["JOINTS_0"]).astype(np.uint8); W = acc(at["WEIGHTS_0"]).astype("<f4")
I = acc(pr["indices"]).ravel().reshape(-1, 3).astype(int)

# ---- strip v146 bow ----
V0 = len(P) - OLD_V
assert V0 == 16452, V0
assert (I[-OLD_T:] >= V0).all() and (I[:-OLD_T] < V0).all(), "bow tris not at tail / refs unexpected verts"
assert np.allclose(U[V0:], UV_WHITE, atol=1e-6), "tail verts are not bow white"
print("strip v146 bow:", OLD_V, "verts,", OLD_T, "tris; base left", V0, "verts", len(I) - OLD_T, "tris")
P = P[:V0]; N = N[:V0]; U = U[:V0]; J = J[:V0]; W = W[:V0]; I = I[:-OLD_T]

parts = []


def rot_y(p, c, ang):
    x, y, z = p[..., 0] - c[0], p[..., 1] - c[1], p[..., 2] - c[2]
    ca, sa = np.cos(ang), np.sin(ang)
    return np.stack([x * ca + z * sa + c[0], y + c[1], -x * sa + z * ca + c[2]], -1)


def add_ellipsoid(center, radii, ns=10, nr=6, ry=0.0):
    verts = [[0.0, 1.0, 0.0]]
    for r in range(1, nr):
        lat = np.pi / 2 - np.pi * r / nr
        for s in range(ns):
            lon = 2 * np.pi * s / ns
            verts.append([np.cos(lat) * np.cos(lon), np.sin(lat), np.cos(lat) * np.sin(lon)])
    verts.append([0.0, -1.0, 0.0])
    Vv = np.array(verts, float) * np.array(radii, float) + np.array(center, float)
    if ry: Vv = rot_y(Vv, center, ry)
    tris = []
    def ring(r, s): return 1 + (r - 1) * ns + (s % ns)
    for s in range(ns):
        tris.append((0, ring(1, s), ring(1, s + 1)))
        tris.append((len(verts) - 1, ring(nr - 1, s + 1), ring(nr - 1, s)))
    for r in range(1, nr - 1):
        for s in range(ns):
            a, b_, c, d = ring(r, s), ring(r, s + 1), ring(r + 1, s + 1), ring(r + 1, s)
            tris.append((a, d, c)); tris.append((a, c, b_))
    parts.append((Vv, np.array(tris, int)))


def add_ribbon(p0, p1, w0, w1, th, nb=4):
    p0 = np.array(p0, float); p1 = np.array(p1, float)
    d = p1 - p0; dirxy = np.array([-d[1], d[0], 0.0]); dirxy /= np.linalg.norm(dirxy)
    verts = []; idx = {}
    for i in range(nb + 1):
        t = i / nb
        c = p0 + d * t
        w = w0 + (w1 - w0) * t
        for side, zoff in ((0, -th / 2), (1, th / 2)):
            for k in (0, 1):
                p = c + dirxy * (w * (-0.5 if k == 0 else 0.5)) + np.array([0, 0, zoff])
                idx[(i, side, k)] = len(verts); verts.append(p)
    tris = []
    for i in range(nb):
        for side in (0, 1):
            a, b_, c2, d2 = idx[(i, side, 0)], idx[(i, side, 1)], idx[(i + 1, side, 1)], idx[(i + 1, side, 0)]
            tris += [(a, b_, c2), (a, c2, d2)] if side == 0 else [(a, c2, b_), (a, d2, c2)]
        for k in (0, 1):
            a, b_, c2, d2 = idx[(i, 0, k)], idx[(i, 1, k)], idx[(i + 1, 1, k)], idx[(i + 1, 0, k)]
            tris += [(a, b_, c2), (a, c2, d2)] if k == 0 else [(a, c2, b_), (a, d2, c2)]
    for i, flip in ((0, True), (nb, False)):
        a, b_, c2, d2 = idx[(i, 0, 0)], idx[(i, 0, 1)], idx[(i, 1, 1)], idx[(i, 1, 0)]
        tris += [(a, c2, b_), (a, d2, c2)] if flip else [(a, b_, c2), (a, c2, d2)]
    parts.append((np.array(verts, float), np.array(tris, int)))


# knot stays at the waist
add_ellipsoid((0.0, 1.062, -0.170), (0.021, 0.027, 0.017), ns=8, nr=4)
# bigger loops dropped below the hair line
add_ellipsoid((-0.092, 1.012, -0.187), (0.090, 0.050, 0.019), ns=14, nr=6, ry=0.24)
add_ellipsoid((0.092, 1.012, -0.187), (0.090, 0.050, 0.019), ns=14, nr=6, ry=-0.24)
# longer tails to the hem
add_ribbon((-0.014, 1.050, -0.186), (-0.064, 0.855, -0.202), 0.036, 0.052, 0.010, nb=4)
add_ribbon((0.014, 1.050, -0.186), (0.064, 0.855, -0.202), 0.036, 0.052, 0.010, nb=4)

Vn = []; Fn = []; base = 0
for Vp, Fp in parts:
    Vn.append(Vp); Fn.append(Fp + base); base += len(Vp)
V = np.vstack(Vn); F = np.vstack(Fn)
print("new bow verts", len(V), "tris", len(F), "bbox", V.min(0).round(3).tolist(), V.max(0).round(3).tolist())

Nn = np.zeros_like(V)
for t in F:
    a, b_, c = t
    n = np.cross(V[b_] - V[a], V[c] - V[a])
    Nn[a] += n; Nn[b_] += n; Nn[c] += n
Nn /= np.maximum(np.linalg.norm(Nn, axis=1, keepdims=True), 1e-12)
for i, t in enumerate(F):
    a, b_, c = t
    n = np.cross(V[b_] - V[a], V[c] - V[a])
    if n @ Nn[a] < 0: F[i] = (a, c, b_)

Uadd = np.tile(np.array([UV_WHITE], float), (len(V), 1))
Jadd = np.tile(np.array([[JOINT, 0, 0, 0]], dtype=np.uint8), (len(V), 1))
Wadd = np.tile(np.array([[1.0, 0, 0, 0]], dtype="<f4"), (len(V), 1))

Pv = np.vstack([P, V]); Nv = np.vstack([N, Nn]); Uv = np.vstack([U, Uadd]); Jv = np.vstack([J, Jadd]); Wv = np.vstack([W, Wadd])
Iv = np.vstack([I, F + V0]).astype("<u2")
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