# -*- coding: utf-8 -*-
"""v151 collarbow — replace the flat 32v/16tri CollarBowMesh with a real 3D bow.

v150 inspection: CollarBowMesh is 8 coplanar quads/triangles lying on the chest plane
z(x,y) = 0.107 - 0.515*(y-1.443) - 0.10*|x| (gold backing band cell2, two dark loops cell4,
dark knot quad, two dark tails + gold tips). It reads as a flat sticker from the side.

v151 rebuilds it in the same chest plane:
  * knot: gold ellipsoid (0, 1.424, z+0.014) r(0.017,0.019,0.013) ns8 nr4
  * loops: dark ellipsoids (+-0.054, 1.428, z+0.009) r(0.049,0.026,0.013) ns12 nr5, ry=+-0.12
  * gold under-rims: slightly larger flatter ellipsoids (+-0.054, 1.428, z+0.005-0.004) r(0.055,0.031,0.009) -> gold outline
  * tails: dark ribbons (+-0.012,1.414)->(+-0.038,1.344,0.182) w0.020->0.028 th0.008 nb4
  * gold tips: ribbons ->(+-0.044,1.329,0.197) w0.028->0.031 th0.008 nb2
All UV from palette cell ((c+0.5)/16, 0.5), joint 3 (UpperChest) weight 1, material 6.
Base = v150 VRM.
"""
import json, struct
import numpy as np

SRC = r"F:\WhaleGirlPet\3d\assets\models\whale_girl_b1_maid_v150_bibruffle.vrm"
DST = r"F:\WhaleGirlPet\3d\assets\models\whale_girl_b1_maid_v151_collarbow.vrm"
MESH, PRIM = 10, 0
CELL = {2: "gold", 4: "dark"}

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


def zc(x, y):
    return 0.107 - 0.515 * (y - 1.443) - 0.10 * abs(x)


parts = []


def rot_y(p, c, ang):
    x, y, z = p[..., 0] - c[0], p[..., 1] - c[1], p[..., 2] - c[2]
    ca, sa = np.cos(ang), np.sin(ang)
    return np.stack([x * ca + z * sa + c[0], y + c[1], -x * sa + z * ca + c[2]], -1)


def add_ellipsoid(center, radii, ns, nr, ry, cell):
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
    parts.append((Vv, np.array(tris, int), cell))


def add_ribbon(p0, p1, w0, w1, th, nb, cell):
    p0 = np.array(p0, float); p1 = np.array(p1, float)
    d = p1 - p0; dirxy = np.array([-d[1], d[0], 0.0]); dirxy /= np.linalg.norm(dirxy)
    verts = []; idx = {}
    for i in range(nb + 1):
        t = i / nb; c = p0 + d * t; w = w0 + (w1 - w0) * t
        for side, zoff in ((0, -th / 2), (1, th / 2)):
            for k in (0, 1):
                verts.append(c + dirxy * (w * (-0.5 if k == 0 else 0.5)) + np.array([0, 0, zoff]))
                idx[(i, side, k)] = len(verts) - 1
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
    parts.append((np.array(verts, float), np.array(tris, int), cell))


# gold rims behind loops
for sx in (-1, 1):
    add_ellipsoid((sx * 0.054, 1.428, zc(0.054, 1.428) + 0.005), (0.055, 0.031, 0.009), 12, 5, sx * 0.12, 2)
# dark loops
for sx in (-1, 1):
    add_ellipsoid((sx * 0.054, 1.428, zc(0.054, 1.428) + 0.009), (0.049, 0.026, 0.013), 12, 5, sx * 0.12, 4)
# gold knot
add_ellipsoid((0.0, 1.437, zc(0, 1.437) + 0.010), (0.016, 0.013, 0.012), 8, 4, 0.0, 2)
# tails + gold tips
for sx in (-1, 1):
    p0 = (sx * 0.012, 1.414, zc(0.012, 1.414) + 0.014)
    p1 = (sx * 0.038, 1.344, 0.182)
    p2 = (sx * 0.044, 1.329, 0.197)
    add_ribbon(p0, p1, 0.020, 0.028, 0.008, 4, 4)
    add_ribbon(p1, p2, 0.028, 0.031, 0.008, 2, 2)

Vn = []; Fn = []; Un = []; base = 0
for Vp, Fp, cell in parts:
    Vn.append(Vp); Fn.append(Fp + base); Un.append(np.tile(np.array([[(cell + 0.5) / 16.0, 0.5]]), (len(Vp), 1))); base += len(Vp)
V = np.vstack(Vn); F = np.vstack(Fn); U = np.vstack(Un)
Nn = np.zeros_like(V)
for t in F:
    a, b_, c = t; n = np.cross(V[b_] - V[a], V[c] - V[a]); Nn[a] += n; Nn[b_] += n; Nn[c] += n
Nn /= np.maximum(np.linalg.norm(Nn, axis=1, keepdims=True), 1e-12)
for i, t in enumerate(F):
    a, b_, c = t; n = np.cross(V[b_] - V[a], V[c] - V[a])
    if n @ Nn[a] < 0: F[i] = (a, c, b_)
J = np.tile(np.array([[3, 0, 0, 0]], dtype=np.uint8), (len(V), 1)); W = np.tile(np.array([[1.0, 0, 0, 0]], dtype="<f4"), (len(V), 1))
print("collar bow verts %d tris %d bbox %s -> %s" % (len(V), len(F), V.min(0).round(3).tolist(), V.max(0).round(3).tolist()))
pr = j["meshes"][MESH]["primitives"][PRIM]; at = pr["attributes"]
at["POSITION"] = add_acc(V.astype("<f4"), 5126, "VEC3", True)
at["NORMAL"] = add_acc(Nn.astype("<f4"), 5126, "VEC3")
at["TEXCOORD_0"] = add_acc(U.astype("<f4"), 5126, "VEC2")
at["JOINTS_0"] = add_acc(J, 5121, "VEC4")
at["WEIGHTS_0"] = add_acc(W, 5126, "VEC4")
pr["indices"] = add_acc(F.ravel().astype("<u2"), 5123, "SCALAR")
j["buffers"][0]["byteLength"] = len(bn)
js = json.dumps(j, separators=(",", ":"), ensure_ascii=False).encode("utf-8"); js += b" " * ((4 - len(js) % 4) % 4)
tot = 12 + 8 + len(js) + 8 + len(bn)
open(DST, "wb").write(struct.pack("<4sII", b"glTF", 2, tot) + struct.pack("<I4s", len(js), b"JSON") + js + struct.pack("<I4s", len(bn), b"BIN\x00") + bytes(bn))
print("wrote", DST)