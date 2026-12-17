# -*- coding: utf-8 -*-
"""v109: rebuild the front white underskirt flounce (mesh13 ApronFrill) as a clean 2-layer scalloped ruffle."""
import json, struct
import numpy as np

SRC = r"F:\WhaleGirlPet\3d\assets\models\whale_girl_b1_maid_v108_cuffscallop.vrm"
DST = r"F:\WhaleGirlPet\3d\assets\models\whale_girl_b1_maid_v109_underscallop.vrm"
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
print("mesh13 node", node.get("name"), "tr", tr)
pr = j["meshes"][mi]["primitives"][0]; at = pr["attributes"]
P = acc(at["POSITION"]).astype(float) + tr
print("old: n", len(P), "tri", len(acc(pr["indices"]).ravel()) // 3, "x %.3f..%.3f y %.3f..%.3f z %.3f..%.3f" % (P[:, 0].min(), P[:, 0].max(), P[:, 1].min(), P[:, 1].max(), P[:, 2].min(), P[:, 2].max()))

CX, CZ = 0.0, 0.030
T0, T1 = np.radians(-84.0), np.radians(84.0)
NSEG = 48; KL = 24.0   # ~11 scallops across the arc
# (y, R, wave_radial, wave_y)
LAYERS = [
    # outer/upper layer
    [(0.766, 0.257, 0.000, 0.000), (0.748, 0.272, 0.000, 0.000), (0.726, 0.288, 0.0025, 0.0020),
     (0.702, 0.305, 0.0065, 0.0050), (0.681, 0.320, 0.0135, 0.0115)],
    # inner/lower layer (peeks below, phase-shifted)
    [(0.764, 0.251, 0.000, 0.000), (0.744, 0.266, 0.000, 0.000), (0.720, 0.281, 0.0025, 0.0020),
     (0.694, 0.296, 0.0065, 0.0050), (0.671, 0.310, 0.0140, 0.0125)],
]
PHASE = [0.0, np.pi]
Pw = []; Nw = []; tris = []; base = 0
for li, rr in enumerate(LAYERS):
    R = len(rr); G = np.zeros((R, NSEG + 1, 3)); Nn = np.zeros((R, NSEG + 1, 3))
    for ri, (y, rad, rr_, yy) in enumerate(rr):
        for si in range(NSEG + 1):
            th = T0 + (T1 - T0) * si / NSEG
            w = np.cos(KL * th + PHASE[li])
            r = rad + rr_ * w; yv = y + yy * w
            G[ri, si] = np.array([CX + r * np.sin(th), yv, CZ + r * np.cos(th)])
    for ri in range(R):
        for si in range(NSEG + 1):
            dl = G[min(ri + 1, R - 1), si] - G[max(ri - 1, 0), si]
            dt = G[ri, min(si + 1, NSEG)] - G[ri, max(si - 1, 0)]
            n = np.cross(dt, dl); ln = np.linalg.norm(n); n = n / ln if ln >= 1e-12 else np.array([0, 0, 1.0])
            radial = np.array([G[ri, si, 0] - CX, 0.0, G[ri, si, 2] - CZ])
            if np.dot(n, radial) < 0: n = -n
            Nn[ri, si] = n
    for ri in range(R - 1):
        for si in range(NSEG):
            a = base + ri * (NSEG + 1) + si; b_ = a + 1; c = b_ + (NSEG + 1); d = a + (NSEG + 1)
            tris += [a, b_, c, a, c, d]
    Pw.append(G.reshape(-1, 3)); Nw.append(Nn.reshape(-1, 3)); base += R * (NSEG + 1)

Pw = np.concatenate(Pw); Nw = np.concatenate(Nw)
Uw = np.tile(np.array([[0.09375, 0.5]], "<f4"), (len(Pw), 1))
Jw = np.zeros((len(Pw), 4), "<u1"); Jw[:, 0] = 0
Ww = np.tile(np.array([[1, 0, 0, 0]], "<f4"), (len(Pw), 1))
Iw = np.array(tris, "<u2")
print("new: n", len(Pw), "tri", len(Iw) // 3, "x %.3f..%.3f y %.3f..%.3f z %.3f..%.3f" % (Pw[:, 0].min(), Pw[:, 0].max(), Pw[:, 1].min(), Pw[:, 1].max(), Pw[:, 2].min(), Pw[:, 2].max()))

at["POSITION"] = add_acc((Pw - tr).astype("<f4"), 5126, "VEC3", True)
at["NORMAL"] = add_acc(Nw.astype("<f4"), 5126, "VEC3")
at["TEXCOORD_0"] = add_acc(Uw, 5126, "VEC2")
at["JOINTS_0"] = add_acc(Jw, 5121, "VEC4")
at["WEIGHTS_0"] = add_acc(Ww, 5126, "VEC4")
pr["indices"] = add_acc(Iw.ravel(), 5123, "SCALAR")

j["buffers"][0]["byteLength"] = len(bn)
js = json.dumps(j, separators=(",", ":"), ensure_ascii=False).encode("utf-8"); js += b" " * ((4 - len(js) % 4) % 4)
tot = 12 + 8 + len(js) + 8 + len(bn)
open(DST, "wb").write(struct.pack("<4sII", b"glTF", 2, tot) + struct.pack("<I4s", len(js), b"JSON") + js + struct.pack("<I4s", len(bn), b"BIN\x00") + bytes(bn))
print("wrote", DST)