# -*- coding: utf-8 -*-
"""v122: widen the maid headdress with an outer flared lace frill (mesh7 prim0, white cell1), 12 lobes."""
import json, struct
import numpy as np

SRC = r"F:\WhaleGirlPet\3d\assets\models\whale_girl_b1_maid_v121_apronbeads.vrm"
DST = r"F:\WhaleGirlPet\3d\assets\models\whale_girl_b1_maid_v122_headdress.vrm"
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

tr = np.array([0, -0.0014426539521596544, 0])
node = [n for n in j["nodes"] if n.get("mesh") == 7][0]; t2 = tr + np.array(node.get("translation", [0, 0, 0]))
pr = j["meshes"][7]["primitives"][0]; at = pr["attributes"]
P = acc(at["POSITION"]).astype(float) + t2; U = acc(at["TEXCOORD_0"]); N = acc(at["NORMAL"]).astype(float)
J = acc(at["JOINTS_0"]).astype("<u2"); W = acc(at["WEIGHTS_0"]).astype("<f4"); I = acc(pr["indices"]).ravel().reshape(-1, 3).astype(int)
assert j["accessors"][at["JOINTS_0"]]["componentType"] == 5123 and j["accessors"][pr["indices"]]["componentType"] == 5123

YC = 1.635; RX = 0.160; RY = 0.194; AMAX = np.radians(102.0)
COLS = 96; LOBES = 12; ROWS = [0.0, 0.22, 0.45, 0.68, 0.86, 1.0]
def pt(t, r):
    a = t * AMAX
    u = (t + 1) * 0.5 * LOBES * np.pi
    w = np.abs(np.sin(u)) ** 0.55
    g = r ** 1.3
    side = max(0.0, (abs(t) - 0.50) / 0.50) ** 1.6
    ext = (0.060 + 0.090 * w + 0.055 * side) * g
    scale = 1.000 + ext
    x = RX * np.sin(a) * scale
    y = YC + RY * np.cos(a) * scale - 0.038 * side * g * (abs(t) ** 2)
    z = 0.016 + g * (0.052 + 0.020 * w) - 0.012 * side * g
    return np.array([x, y, z])
grid = np.zeros((len(ROWS), COLS + 1, 3))
for ri, r in enumerate(ROWS):
    for ci in range(COLS + 1):
        grid[ri, ci] = pt(-1 + 2 * ci / COLS, r)
# inner collar rows: fill radial gap behind the frill root (scale 0.86->1.0, z 0.042->0.016)
CROW = [0.86, 0.93, 1.0]
cgrid = np.zeros((len(CROW), COLS + 1, 3))
for ri, s0 in enumerate(CROW):
    for ci in range(COLS + 1):
        t = -1 + 2 * ci / COLS; a = t * AMAX; side = max(0.0, (abs(t) - 0.50) / 0.50) ** 1.6
        cgrid[ri, ci] = [RX * np.sin(a) * s0, YC + RY * np.cos(a) * s0 - 0.038 * side * (abs(t) ** 2), 0.016 + (s0 - 0.86) / 0.14 * 0.026]
cdu = np.gradient(cgrid, axis=1); cdv = np.gradient(cgrid, axis=0)
cNV = np.cross(cdu, cdv).reshape(-1, 3); cNV /= np.linalg.norm(cNV, axis=1, keepdims=True) + 1e-12
crad = cgrid.reshape(-1, 3) - np.array([0, YC, 0.0]); crad[:, 2] = 0.2
cflip = np.einsum("ij,ij->i", cNV, crad) < 0; cNV[cflip] *= -1
cidx = []
for ri in range(len(CROW) - 1):
    for ci in range(COLS):
        a0 = ri * (COLS + 1) + ci; b0 = a0 + 1; c0 = a0 + COLS + 1; d0 = c0 + 1
        cidx += [(a0, c0, b0), (b0, c0, d0)]
cidx = np.array(cidx, int)
v0, v1, v2 = cgrid.reshape(-1, 3)[cidx[:, 0]], cgrid.reshape(-1, 3)[cidx[:, 1]], cgrid.reshape(-1, 3)[cidx[:, 2]]
fn = np.cross(v1 - v0, v2 - v0); wn = cNV[cidx[:, 0]] + cNV[cidx[:, 1]] + cNV[cidx[:, 2]]
bad = np.einsum("ij,ij->i", fn, wn) < 0; cidx[bad] = cidx[bad][:, [0, 2, 1]]
# normals from grid tangents
du = np.gradient(grid, axis=1); dv = np.gradient(grid, axis=0)
NV = np.cross(du, dv).reshape(-1, 3); NV /= np.linalg.norm(NV, axis=1, keepdims=True) + 1e-12
# orient outward: away from arch center (0, YC, -0.0)
PV = grid.reshape(-1, 3); rad = PV - np.array([0, YC, 0.0]); rad[:, 2] = 0.2
flip = np.einsum("ij,ij->i", NV, rad) < 0; NV[flip] *= -1
idx = []
for ri in range(len(ROWS) - 1):
    for ci in range(COLS):
        a = ri * (COLS + 1) + ci; b2 = a + 1; c = a + COLS + 1; d = c + 1
        idx += [(a, c, b2), (b2, c, d)]
idx = np.array(idx, int)
# make winding match normals
v0, v1, v2 = PV[idx[:, 0]], PV[idx[:, 1]], PV[idx[:, 2]]
fn = np.cross(v1 - v0, v2 - v0); wn = NV[idx[:, 0]] + NV[idx[:, 1]] + NV[idx[:, 2]]
bad = np.einsum("ij,ij->i", fn, wn) < 0; idx[bad] = idx[bad][:, [0, 2, 1]]
nfr = len(PV); PV = np.concatenate([PV, cgrid.reshape(-1, 3)]); NV = np.concatenate([NV, cNV]); idx = np.concatenate([idx, cidx + nfr])
print("frill verts", len(PV), "tris", len(idx), "bbox", np.round(PV.min(0), 3), np.round(PV.max(0), 3))

base = len(P)
Pv = np.concatenate([P, PV]).astype("<f4"); Nv = np.concatenate([N, NV]).astype("<f4")
Uv = np.concatenate([U, np.tile(np.array([[0.09375, 0.5]], "<f4"), (len(PV), 1))]).astype("<f4")
Jv = np.concatenate([J, np.tile(np.array([[9, 0, 0, 0]], "<u2"), (len(PV), 1))]).astype("<u2")
Wv = np.concatenate([W, np.tile(np.array([[1.0, 0, 0, 0]], "<f4"), (len(PV), 1))]).astype("<f4")
Iv = np.concatenate([I.ravel(), (idx + base).ravel()]).astype("<u2")
at["POSITION"] = add_acc((Pv - t2).astype("<f4"), 5126, "VEC3", True)
at["NORMAL"] = add_acc(Nv, 5126, "VEC3")
at["TEXCOORD_0"] = add_acc(Uv, 5126, "VEC2")
at["JOINTS_0"] = add_acc(Jv, 5123, "VEC4")
at["WEIGHTS_0"] = add_acc(Wv, 5126, "VEC4")
pr["indices"] = add_acc(Iv, 5123, "SCALAR")
print("prim0 after:", len(Pv), "v", len(Iv) // 3, "tri")
j["buffers"][0]["byteLength"] = len(bn)
js = json.dumps(j, separators=(",", ":"), ensure_ascii=False).encode("utf-8"); js += b" " * ((4 - len(js) % 4) % 4)
tot = 12 + 8 + len(js) + 8 + len(bn)
open(DST, "wb").write(struct.pack("<4sII", b"glTF", 2, tot) + struct.pack("<I4s", len(js), b"JSON") + js + struct.pack("<I4s", len(bn), b"BIN\x00") + bytes(bn))
print("wrote", DST)


