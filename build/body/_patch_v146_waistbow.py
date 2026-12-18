# -*- coding: utf-8 -*-
"""v146: add a white waist bow (2 loops + knot + 2 tails) on the back of the maid dress.
Appended into MaidOutfitMesh prim0 (material 6 MaidPalette, doubleSided), UV cell1 white, bound to Spine joint 1.
Base = v145 VRM."""
import json, struct
import numpy as np

SRC = r"F:\WhaleGirlPet\3d\assets\models\whale_girl_b1_maid_v145_flukecompact.vrm"
DST = r"F:\WhaleGirlPet\3d\assets\models\whale_girl_b1_maid_v146_waistbow.vrm"
MESH, PRIM = 6, 0
UV_WHITE = (1.5 / 16.0, 0.5)   # MaidPalette cell1 (243,241,234)
JOINT = 1                       # J_Bip_C_Spine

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
V0 = len(P); print("base verts", V0, "tris", len(I))

parts = []   # (verts ndarray, tris ndarray)


def rot_y(p, c, ang):
    x, y, z = p[..., 0] - c[0], p[..., 1] - c[1], p[..., 2] - c[2]
    ca, sa = np.cos(ang), np.sin(ang)
    return np.stack([x * ca + z * sa + c[0], y + c[1], -x * sa + z * ca + c[2]], -1)


def add_ellipsoid(center, radii, ns=10, nr=6, ry=0.0):
    verts = [[0.0, 1.0, 0.0]]  # top pole (unit sphere)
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
    """flat tapered ribbon from p0 to p1 (both (x,y,z)), width along x-ish perpendicular in xy, thickness along z."""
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


Y0 = 1.062; Z0 = -0.170
add_ellipsoid((0.0, Y0, Z0), (0.021, 0.027, 0.017), ns=8, nr=4)                      # knot
add_ellipsoid((-0.082, Y0 + 0.006, Z0 - 0.004), (0.072, 0.046, 0.016), ns=10, nr=5, ry=0.30)   # left loop
add_ellipsoid((0.082, Y0 + 0.006, Z0 - 0.004), (0.072, 0.046, 0.016), ns=10, nr=5, ry=-0.30)  # right loop
add_ribbon((-0.012, Y0 - 0.012, Z0 - 0.006), (-0.062, Y0 - 0.205, -0.198), 0.036, 0.052, 0.010, nb=4)
add_ribbon((0.012, Y0 - 0.012, Z0 - 0.006), (0.062, Y0 - 0.205, -0.198), 0.036, 0.052, 0.010, nb=4)

Vn = []; Fn = []; base = 0
for Vp, Fp in parts:
    Vn.append(Vp); Fn.append(Fp + base); base += len(Vp)
V = np.vstack(Vn); F = np.vstack(Fn)
print("new bow verts", len(V), "tris", len(F), "bbox", V.min(0).round(3).tolist(), V.max(0).round(3).tolist())

# vertex normals (area weighted), outward sanity for closed parts
Nn = np.zeros_like(V)
for t in F:
    a, b_, c = t
    n = np.cross(V[b_] - V[a], V[c] - V[a])
    Nn[a] += n; Nn[b_] += n; Nn[c] += n
Nn /= np.maximum(np.linalg.norm(Nn, axis=1, keepdims=True), 1e-12)
# flip inward triangles for ellipsoid parts by checking winding vs accumulated normal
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