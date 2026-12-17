# -*- coding: utf-8 -*-
"""v118: rebuild mesh13 ApronFrillMesh prim0 at higher resolution (96 segs, 12 lobes, 6 rings x 2 layers) for smooth scallops."""
import json, struct
import numpy as np

SRC = r"F:\WhaleGirlPet\3d\assets\models\whale_girl_b1_maid_v117_hemruffle.vrm"
DST = r"F:\WhaleGirlPet\3d\assets\models\whale_girl_b1_maid_v118_frillfine.vrm"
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

mi = 13; node = [n for n in j["nodes"] if n.get("mesh") == mi][0]; tr = np.array(node.get("translation", [0, 0, 0]), float)
pr = j["meshes"][mi]["primitives"][0]; at = pr["attributes"]
print("old", len(acc(at["POSITION"])), "v", len(acc(pr["indices"]).ravel()) // 3, "tri; J dt", j["accessors"][at["JOINTS_0"]]["componentType"], "idx dt", j["accessors"][pr["indices"]]["componentType"])
Z0 = 0.030; SEG = 96; L = 12; T0, T1 = np.radians(-84.0), np.radians(84.0)
TH = np.linspace(T0, T1, SEG); NR = 6
def s_ramp(t): return t ** 1.6
LAYERS = [
    # y0, y1, R0, R1, rw, yw, phase
    (0.765, 0.681, 0.256, 0.320, 0.0135, 0.0095, 0.0),
    (0.764, 0.670, 0.250, 0.308, 0.0140, 0.0105, np.pi),
]
P = []; N = []; U = []; I = []
for (y0, y1, R0, R1, rw, yw, ph) in LAYERS:
    grid = []
    for r in range(NR):
        t = r / (NR - 1); s = s_ramp(t); row = []
        for si, th in enumerate(TH):
            u = (th - T0) / (T1 - T0)
            lobe = 0.5 + 0.5 * np.cos(2 * np.pi * L * u + ph)
            rr = R0 + (R1 - R0) * t + rw * s * lobe
            yy = y0 + (y1 - y0) * t - yw * s * lobe
            x = rr * np.sin(th); z = Z0 + rr * np.cos(th)
            row.append(len(P)); P.append([x, yy, z]); N.append([0, 0, 0]); U.append([0.09375, 0.5])
        grid.append(row)
    for r in range(NR - 1):
        for si in range(SEG - 1):
            a = grid[r][si]; b_ = grid[r][si + 1]; c = grid[r + 1][si]; d_ = grid[r + 1][si + 1]
            I.append([a, c, b_]); I.append([b_, c, d_])
P = np.array(P); I = np.array(I, int); U = np.array(U, "<f4")
# normals from triangles
Nn = np.zeros_like(P); fn = np.cross(P[I[:, 1]] - P[I[:, 0]], P[I[:, 2]] - P[I[:, 0]])
for k in range(3): np.add.at(Nn, I[:, k], fn)
# orient outward: each vertex radial normal
rad = np.stack([(P[:, 0] - 0), np.zeros(len(P)), (P[:, 2] - Z0)], 1); rad /= (np.linalg.norm(rad, axis=1, keepdims=True) + 1e-9)
flip_tri = ((np.cross(P[I[:, 1]] - P[I[:, 0]], P[I[:, 2]] - P[I[:, 0]]) * rad[I[:, 0]]).sum(1) < 0)
I2 = I.copy(); I2[flip_tri] = I[flip_tri][:, [0, 2, 1]]
Nn = np.zeros_like(P); fn = np.cross(P[I2[:, 1]] - P[I2[:, 0]], P[I2[:, 2]] - P[I2[:, 0]])
for k in range(3): np.add.at(Nn, I2[:, k], fn)
ln = np.linalg.norm(Nn, axis=1); ln[ln == 0] = 1; Nn = Nn / ln[:, None]
print("new frill", len(P), "v", len(I2), "tri; y %.3f..%.3f x %.3f..%.3f z %.3f..%.3f; flipped", int(flip_tri.sum()), "r %.3f..%.3f" % (np.hypot(P[:, 0], P[:, 2] - Z0).min(), np.hypot(P[:, 0], P[:, 2] - Z0).max()))

Jv = np.zeros((len(P), 4), "<u1"); Wv = np.zeros((len(P), 4), "<f4"); Wv[:, 0] = 1.0
at["POSITION"] = add_acc((P - tr).astype("<f4"), 5126, "VEC3", True)
at["NORMAL"] = add_acc(Nn.astype("<f4"), 5126, "VEC3")
at["TEXCOORD_0"] = add_acc(U, 5126, "VEC2")
at["JOINTS_0"] = add_acc(Jv, 5121, "VEC4")
at["WEIGHTS_0"] = add_acc(Wv, 5126, "VEC4")
pr["indices"] = add_acc(I2.ravel().astype("<u2"), 5123, "SCALAR")
j["buffers"][0]["byteLength"] = len(bn)
js = json.dumps(j, separators=(",", ":"), ensure_ascii=False).encode("utf-8"); js += b" " * ((4 - len(js) % 4) % 4)
tot = 12 + 8 + len(js) + 8 + len(bn)
open(DST, "wb").write(struct.pack("<4sII", b"glTF", 2, tot) + struct.pack("<I4s", len(js), b"JSON") + js + struct.pack("<I4s", len(bn), b"BIN\x00") + bytes(bn))
print("wrote", DST)