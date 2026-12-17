# -*- coding: utf-8 -*-
"""v127: spiral-curl the 4 big hair spring chains (07/09/10/11) by twisting ribbon geometry around each chain's own centroid axis."""
import json, struct
import numpy as np

SRC = r"F:\WhaleGirlPet\3d\assets\models\whale_girl_b1_maid_v126_haircurl.vrm"
DST = r"F:\WhaleGirlPet\3d\assets\models\whale_girl_b1_maid_v127_hairdrill.vrm"
K = 5.0  # rad per meter of drop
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

tr = np.array([0, -0.0014426539521596544, 0]); t2 = tr + np.array([0, -0.0014426539521596544, 0])
pr = j["meshes"][5]["primitives"][0]; at = pr["attributes"]
P0 = acc(at["POSITION"]).astype(float) + t2; J = acc(at["JOINTS_0"]); W = acc(at["WEIGHTS_0"]).astype(float)
P = P0.copy()
CHAINS = [([24, 25, 26, 27], +1), ([30, 31, 32, 33], +1), ([34, 35, 36, 37], -1), ([38, 39, 40, 41], -1)]
for ids, sign in CHAINS:
    wc = np.where(np.isin(J, ids), W, 0).sum(1)
    m = wc > 0.4
    Q = P[m]; wm = wc[m]
    ytop = Q[:, 1].max(); ybot = Q[:, 1].min()
    nb = int(np.ceil((ytop - ybot) / 0.025)) + 1
    yc = np.linspace(ybot, ytop, nb); cx = np.zeros(nb); cz = np.zeros(nb); cnt = np.zeros(nb)
    bi = np.clip(((Q[:, 1] - ybot) / 0.025).astype(int), 0, nb - 1)
    for k in range(nb):
        s = bi == k
        if s.sum() >= 2: cx[k] = Q[s, 0].mean(); cz[k] = Q[s, 2].mean(); cnt[k] = 1
    idx = np.arange(nb); good = cnt > 0
    cx = np.interp(idx, idx[good], cx[good]); cz = np.interp(idx, idx[good], cz[good])
    ker = np.array([0.25, 0.5, 0.25])
    cx = np.convolve(np.pad(cx, 1, mode="edge"), ker, "valid"); cz = np.convolve(np.pad(cz, 1, mode="edge"), ker, "valid")
    vy = Q[:, 1]; vcx = np.interp(vy, yc, cx); vcz = np.interp(vy, yc, cz)
    # tangent along descending chain (from y+ toward y-)
    d = 0.03; cx1 = np.interp(np.minimum(vy + d, ytop), yc, cx); cz1 = np.interp(np.minimum(vy + d, ytop), yc, cz)
    cx2 = np.interp(np.maximum(vy - d, ybot), yc, cx); cz2 = np.interp(np.maximum(vy - d, ybot), yc, cz)
    ax = np.stack([(cx2 - cx1), (np.maximum(vy - d, ybot) - np.minimum(vy + d, ytop)), (cz2 - cz1)], 1)
    ax /= np.linalg.norm(ax, axis=1, keepdims=True) + 1e-12
    theta = sign * K * np.clip(ytop - vy, 0, None) * np.clip((wm - 0.4) / 0.3, 0, 1)
    v = np.stack([Q[:, 0] - vcx, np.zeros(len(Q)), Q[:, 2] - vcz], 1)   # horizontal offset from centroid line (y component zero)
    c, s_ = np.cos(theta), np.sin(theta)
    dot = (v * ax).sum(1); cr = np.cross(ax, v)
    rot = v * c[:, None] + cr * s_[:, None] + ax * (dot * (1 - c))[:, None]
    P[m] = np.stack([vcx + rot[:, 0], Q[:, 1] + rot[:, 1], vcz + rot[:, 2]], 1)
    print("chain", ids, "verts", int(m.sum()), "y %.3f..%.3f" % (ybot, ytop), "max rot %.1f deg" % np.degrees(np.abs(theta)).max())
print("bbox", np.round(P.min(0), 3), np.round(P.max(0), 3))
at["POSITION"] = add_acc((P - t2).astype("<f4"), 5126, "VEC3", True)
j["buffers"][0]["byteLength"] = len(bn)
js = json.dumps(j, separators=(",", ":"), ensure_ascii=False).encode("utf-8"); js += b" " * ((4 - len(js) % 4) % 4)
tot = 12 + 8 + len(js) + 8 + len(bn)
open(DST, "wb").write(struct.pack("<4sII", b"glTF", 2, tot) + struct.pack("<I4s", len(js), b"JSON") + js + struct.pack("<I4s", len(bn), b"BIN\x00") + bytes(bn))
print("wrote", DST)
