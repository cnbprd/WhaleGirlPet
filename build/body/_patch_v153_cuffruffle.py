# -*- coding: utf-8 -*-
"""v153 cuffruffle — replace the chaotic white spiky 'star' at the puff-sleeve cuff (mesh6 prim3, 2 components
x 192 verts, joint50, cell3 white) with a clean scalloped ruffle ring.

v152 arm close-up: prim3's j50 verts (384v in x0.437..0.544, y1.224..1.349, z0.019..0.151) form 2 isotropic blobs
(std ~0.023/0.028/0.028 m) -> render as a white angular star. Delete those 2 components and append a
scalloped flared ring (nu=40 x nv=5 rows, 200v/320tri): attach ring r0=0.036 at t=-0.022, hem R=0.058 + 0.007*cos(8*th),
axial hem wave 0.005*cos(8*th+0.6), along axis a = normalize(c_frill - c_sleeve); cell3 white, joint50, w=1.
Base = v152 VRM.
"""
import json, struct
import numpy as np

SRC = r"F:\WhaleGirlPet\3d\assets\models\whale_girl_b1_maid_v152_cuff.vrm"
DST = r"F:\WhaleGirlPet\3d\assets\models\whale_girl_b1_maid_v153_cuffruffle.vrm"
UV_CELL = lambda c: ((c + 0.5) / 16.0, 0.5)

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


# reference: sleeve navy cloud centre (prim0, joint50, x>0.25)
p0 = j["meshes"][6]["primitives"][0]
P0 = acc(p0["attributes"]["POSITION"]).astype(float); J0 = acc(p0["attributes"]["JOINTS_0"]).astype(np.uint8)
m = (J0[:, 0] == 50) & (P0[:, 0] > 0.25)
cs = P0[m].mean(0)

pr = j["meshes"][6]["primitives"][3]; at = pr["attributes"]
P = acc(at["POSITION"]).astype(float); N = acc(at["NORMAL"]).astype(float); U = acc(at["TEXCOORD_0"]).astype(float)
J = acc(at["JOINTS_0"]).astype(np.uint8); W = acc(at["WEIGHTS_0"]).astype("<f4"); I = acc(pr["indices"]).ravel().reshape(-1, 3).astype(int)

# ---- A) drop the two spiky components on both arms in prim3 ----
kill = np.isin(J[:, 0], [50, 69]) & (np.abs(P[:, 0]) > 0.35)
print("kill verts", int(kill.sum()), "index range", int(np.nonzero(kill)[0].min()), int(np.nonzero(kill)[0].max()))
# verify they are a contiguous tail block so compaction is simple
keep = ~kill
remap = -np.ones(len(P), int); remap[keep] = np.arange(int(keep.sum()))
I = remap[I[(keep[I]).all(1)]]
P, N, U, J, W = P[keep], N[keep], U[keep], J[keep], W[keep]
print("prim3 after cut: verts", len(P), "tris", len(I))

# ---- B) build scalloped flared cuff ruffle for both arms ----
cf = np.array([0.48, 1.279, 0.096])  # right (+x) frill centroid
a_r = cf - cs; a_r = a_r / np.linalg.norm(a_r)
print("sleeve centre", cs.round(3), "axis", a_r.round(3))

rng = np.random.RandomState(7)


def ruffle(sign):
    a = np.array([sign * a_r[0], a_r[1], a_r[2]])
    c = np.array([sign * cf[0], cf[1], cf[2]])
    u = np.cross(a, [0, 0, 1.0]); u /= np.linalg.norm(u); v = np.cross(a, u)
    nu, nv = 40, 5
    R0, R1, A, T0, T1, B, k = 0.032, 0.056, 0.011, -0.030, 0.030, 0.009, 10
    V = []
    for i in range(nu):
        th = 2 * np.pi * i / nu
        for q in range(nv):
            s = q / (nv - 1.0)
            rr = R0 + (R1 + A * np.cos(k * th) - R0) * (s ** 0.85)
            tt = T0 + (T1 + B * np.cos(k * th + 0.6) - T0) * s
            V.append(c + a * tt + rr * (np.cos(th) * u + np.sin(th) * v))
    V = np.array(V)
    F = []
    for i in range(nu):
        i2 = (i + 1) % nu
        for q in range(nv - 1):
            p00 = i * nv + q; p01 = i * nv + q + 1; p10 = i2 * nv + q; p11 = i2 * nv + q + 1
            F.append([p00, p10, p11]); F.append([p00, p11, p01])
    return V, np.array(F)


parts = []
for sgn in (1.0, -1.0):
    V, F = ruffle(sgn)
    parts.append((V, F))
V = np.vstack([p[0] for p in parts]); F = np.vstack([p[1] for p in parts]) + 0
F[len(parts[0][1]):] += len(parts[0][0])
# outward normals: area-weighted from winding, then orient away from ring centre line
Nn = np.zeros_like(V)
for t in F:
    fn = np.cross(V[t[1]] - V[t[0]], V[t[2]] - V[t[0]])
    for q in t: Nn[q] += fn
Nn /= np.linalg.norm(Nn, axis=1, keepdims=True)
# ensure normals point outward radially (away from axis) for consistent toon lighting
cen = np.vstack([np.repeat(cf.reshape(1, 3), len(parts[0][0]), 0), np.repeat((cf * np.array([-1, 1, 1])).reshape(1, 3), len(parts[1][0]), 0)])
for q in range(len(V)):
    sgn = 1.0 if q < len(parts[0][0]) else -1.0
    a = np.array([sgn * a_r[0], a_r[1], a_r[2]])
    rad = V[q] - cen[q]; rad = rad - a * (rad @ a)
    if rad @ Nn[q] < 0: Nn[q] = -Nn[q]
print("ruffle verts", len(V), "tris", len(F), "bbox", V.min(0).round(3), V.max(0).round(3))

V0 = len(P)
Pv = np.vstack([P, V]); Nv = np.vstack([N, Nn]); Uv = np.vstack([U, np.tile(np.array([UV_CELL(3)]), (len(V), 1))])
Jnew = np.vstack([np.tile(np.array([[50, 0, 0, 0]], np.uint8), (len(parts[0][0]), 1)), np.tile(np.array([[69, 0, 0, 0]], np.uint8), (len(parts[1][0]), 1))])
Jv = np.vstack([J, Jnew]); Wv = np.vstack([W, np.tile(np.array([[1.0, 0, 0, 0]], "<f4"), (len(V), 1))])
Iv = np.vstack([I, F + V0]).astype("<u2")
assert len(Pv) < 65536
print("prim3 verts %d -> %d, tris %d -> %d" % (len(P), len(Pv), len(I), len(Iv)))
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