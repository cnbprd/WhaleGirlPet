# -*- coding: utf-8 -*-
"""v128: add 4 procedural spiral curl ringlets (2 front-side + 2 back-side) to Hair001 mesh5 prim0,
skinned to existing hair spring chains (24-27 / 30-33 / 34-37 / 38-41) so springs animate them."""
import json, struct, sys
import numpy as np

SRC = r"F:\WhaleGirlPet\3d\assets\models\whale_girl_b1_maid_v126_haircurl.vrm"
DST = r"F:\WhaleGirlPet\3d\assets\models\whale_girl_b1_maid_v128_hairringlet.vrm"
TR = np.array([0, -0.0014426539521596544, 0])

# ---- knobs ----
TURNS = 3.25
R_MAX = 0.030      # helix radius (ringlet overall diameter ~ 2*(R+r))
TUBE_R = 0.0175
PHASE = 0.0
SEG = 72
CSEG = 8

# chain joint world y (descending) from v126
CHAIN_Y = {
    24: [1.5408, 1.4515, 1.3742, 1.2963],
    30: [1.5533, 1.4513, 1.3657, 1.2813],
    34: [1.5409, 1.4517, 1.3742, 1.2963],
    38: [1.5403, 1.4435, 1.3632, 1.2831],
}

# each ringlet: chain first joint, side sign, top point, knots (y fraction, cx, cz)
# centerline x(z) absolute for right side; mirror x for left.
def make_center(knots, s):
    ks = np.array([k[0] for k in knots]); kx = np.array([k[1] for k in knots]); kz = np.array([k[2] for k in knots])
    return np.interp(s, ks, kx), np.interp(s, ks, kz)

RINGS = [
    # front side pair (frames the face/shoulder like the reference)
    dict(name="frontR", chain=24, side=+1,
         knots=[(0.0, 0.150, 0.004), (0.25, 0.182, 0.030), (0.55, 0.166, 0.046), (0.80, 0.150, 0.050), (1.0, 0.136, 0.044)],
         ytop=1.470, ybot=1.030, phase=0.0, turns=TURNS),
    dict(name="frontL", chain=34, side=-1,
         knots=[(0.0, 0.150, 0.004), (0.25, 0.182, 0.030), (0.55, 0.166, 0.046), (0.80, 0.150, 0.050), (1.0, 0.136, 0.044)],
         ytop=1.470, ybot=1.030, phase=np.pi, turns=TURNS),
    # back/side pair (adds curl to silhouette)
    dict(name="backR", chain=30, side=+1, r=0.024, t=0.016,
         knots=[(0.0, 0.188, -0.082), (0.35, 0.228, -0.100), (0.70, 0.222, -0.112), (1.0, 0.205, -0.102)],
         ytop=1.455, ybot=1.015, phase=1.1, turns=TURNS - 0.25),
    dict(name="backL", chain=38, side=-1, r=0.024, t=0.016,
         knots=[(0.0, 0.188, -0.082), (0.35, 0.226, -0.104), (0.70, 0.218, -0.115), (1.0, 0.202, -0.104)],
         ytop=1.455, ybot=1.015, phase=1.1 + np.pi, turns=TURNS - 0.25),
]


def weights_for(y, chain0):
    ys = CHAIN_Y[chain0]; js = [chain0, chain0 + 1, chain0 + 2, chain0 + 3]
    w = np.zeros(4)
    if y >= ys[0]:
        w[0] = 1.0
    elif y <= ys[-1]:
        w[3] = 1.0
    else:
        for k in range(3):
            if ys[k] >= y >= ys[k + 1]:
                t = (ys[k] - y) / (ys[k] - ys[k + 1])
                w[k] = 1 - t; w[k + 1] = t
                break
    return js, w


def build_ringlet(defn):
    s = np.linspace(0, 1, SEG + 1)
    cx, cz = make_center(defn["knots"], s)
    cy = defn["ytop"] + (defn["ybot"] - defn["ytop"]) * s
    th = 2 * np.pi * defn["turns"] * s + defn["phase"]
    Re = defn.get("r", R_MAX) * (0.35 + 0.65 * np.sin(np.pi * np.clip(s, 0, 1)) ** 0.5)
    P = np.stack([defn["side"] * (cx + Re * np.cos(th)), cy, cz + Re * np.sin(th)], 1)
    T = np.gradient(P, axis=0); T /= np.linalg.norm(T, axis=1, keepdims=True)
    ref = np.array([0.0, 1.0, 0.0])
    A = np.cross(T, ref); A /= np.linalg.norm(A, axis=1, keepdims=True)
    B = np.cross(T, A)
    rt = defn.get("t", TUBE_R) * (0.35 + 0.65 * np.sin(np.pi * s) ** 0.5)
    psi = np.linspace(0, 2 * np.pi, CSEG, endpoint=False)
    vs = []; ns = []; ws = []; js_all = []; uvs = []; tris = []
    for i in range(SEG + 1):
        for k in range(CSEG):
            d = np.cos(psi[k]) * A[i] + np.sin(psi[k]) * B[i]
            vs.append(P[i] + rt[i] * d); ns.append(d)
            js, w = weights_for(P[i, 1], defn["chain"]); js_all.append(js); ws.append(w)
            uvs.append([0.20 + 0.10 * (k / CSEG), 0.28 + 0.30 * s[i]])
    for i in range(SEG):
        for k in range(CSEG):
            a = i * CSEG + k; b = i * CSEG + (k + 1) % CSEG
            c = (i + 1) * CSEG + k; d = (i + 1) * CSEG + (k + 1) % CSEG
            tris.append([a, b, d]); tris.append([a, d, c])
    # caps
    top_c = len(vs); vs.append(P[0] + T[0] * 0.004); ns.append(-T[0]); uvs.append([0.25, 0.28])
    js, w = weights_for(P[0, 1], defn["chain"]); js_all.append(js); ws.append(w)
    bot_c = len(vs); vs.append(P[-1] - T[-1] * 0.010); ns.append(T[-1]); uvs.append([0.25, 0.58])
    js, w = weights_for(P[-1, 1], defn["chain"]); js_all.append(js); ws.append(w)
    for k in range(CSEG):
        a = k; b = (k + 1) % CSEG
        tris.append([top_c, a, b])
        a2 = SEG * CSEG + k; b2 = SEG * CSEG + (k + 1) % CSEG
        tris.append([bot_c, b2, a2])
    return np.array(vs), np.array(ns), np.array(js_all), np.array(ws), np.array(uvs), np.array(tris)


b = open(SRC, "rb").read(); off = 12
jl = struct.unpack_from("<I", b, off)[0]; j = json.loads(b[off + 8: off + 8 + jl]); bo = off + 8 + jl
bl = struct.unpack_from("<I", b, bo)[0]; bn = bytearray(b[bo + 8: bo + 8 + bl])
CT = {5126: "<f4", 5123: "<u2", 5121: "u1", 5125: "<u4"}; NC = {"VEC3": 3, "VEC2": 2, "SCALAR": 1, "VEC4": 4}


def acc(ai):
    a = j["accessors"][ai]; bv = j["bufferViews"][a["bufferView"]]; n = NC[a["type"]]
    o = bv.get("byteOffset", 0) + a.get("byteOffset", 0)
    return np.frombuffer(bytes(bn), dtype=CT[a["componentType"]], count=a["count"] * n, offset=o).reshape(a["count"], n).copy()


def add_acc(arr, ctype, atype, minmax=False):
    while len(bn) % 4: bn.append(0)
    o = len(bn); raw = arr.tobytes(); bn.extend(raw)
    j["bufferViews"].append({"buffer": 0, "byteOffset": o, "byteLength": len(raw)})
    a = {"bufferView": len(j["bufferViews"]) - 1, "componentType": ctype, "count": int(len(arr)), "type": atype}
    if minmax:
        a["min"] = arr.min(0).tolist(); a["max"] = arr.max(0).tolist()
    j["accessors"].append(a); return len(j["accessors"]) - 1


pr = j["meshes"][5]["primitives"][0]; at = pr["attributes"]
P0 = acc(at["POSITION"]).astype(float) + TR; N0 = acc(at["NORMAL"]).astype(float); U0 = acc(at["TEXCOORD_0"])
J0 = acc(at["JOINTS_0"]); W0 = acc(at["WEIGHTS_0"]).astype("<f4"); I0 = acc(pr["indices"]).ravel().reshape(-1, 3).astype(int)
jd = j["accessors"][at["JOINTS_0"]]["componentType"]; idd = j["accessors"][pr["indices"]]["componentType"]
iw = 2 if idd == 5123 else 4
assert jd == 5121, jd
base = len(P0)

newP = []; newN = []; newJ = []; newW = []; newU = []; newI = []
for d in RINGS:
    vs, ns, js, ws, uvs, tris = build_ringlet(d)
    v0 = base + sum(len(x) for x in newP)
    newP.append(vs); newN.append(ns); newJ.append(js.astype(np.uint8)); newW.append(ws); newU.append(uvs)
    newI.append(tris + v0)
    print("%s verts=%d tris=%d x[%.3f..%.3f] y[%.3f..%.3f] z[%.3f..%.3f]" %
          (d["name"], len(vs), len(tris), vs[:, 0].min(), vs[:, 0].max(), vs[:, 1].min(), vs[:, 1].max(), vs[:, 2].min(), vs[:, 2].max()))

nP = np.concatenate(newP); nN = np.concatenate(newN); nJ = np.concatenate(newJ); nW = np.concatenate(newW)
nU = np.concatenate(newU); nI = np.concatenate(newI)
# orientation check using stored normals (first tri indices are global; offset back to nP space)
a, b2, c = nI[0] - base; tri_n = np.cross(nP[b2] - nP[a], nP[c] - nP[a])
if tri_n @ nN[a] < 0:
    print("flip winding"); nI = nI[:, [0, 2, 1]]
    a, b2, c = nI[0] - base; assert np.cross(nP[b2] - nP[a], nP[c] - nP[a]) @ nN[a] > 0

Pv = np.concatenate([P0, nP]).astype("<f4"); Nv = np.concatenate([N0, nN]).astype("<f4")
Uv = np.concatenate([U0, nU]).astype("<f4"); Jv = np.concatenate([J0, nJ]).astype(np.uint8)
Wv = np.concatenate([W0, nW]).astype("<f4")
Iv = np.concatenate([I0.ravel(), nI.ravel()]).astype("<u2" if iw == 2 else "<u4")
at["POSITION"] = add_acc((Pv - TR).astype("<f4"), 5126, "VEC3", True)
at["NORMAL"] = add_acc(Nv, 5126, "VEC3")
at["TEXCOORD_0"] = add_acc(Uv, 5126, "VEC2")
at["JOINTS_0"] = add_acc(Jv, 5121, "VEC4")
at["WEIGHTS_0"] = add_acc(Wv, 5126, "VEC4")
pr["indices"] = add_acc(Iv, 5123 if iw == 2 else 5125, "SCALAR")
print("prim0 after: %d v %d tri" % (len(Pv), len(Iv) // 3))
print("hair bbox x[%.3f..%.3f] y[%.3f..%.3f] z[%.3f..%.3f]" % (Pv[:, 0].min(), Pv[:, 0].max(), Pv[:, 1].min(), Pv[:, 1].max(), Pv[:, 2].min(), Pv[:, 2].max()))
print("weight row sums min/max: %.4f %.4f" % (Wv.sum(1).min(), Wv.sum(1).max()))
j["buffers"][0]["byteLength"] = len(bn)
js_ = json.dumps(j, separators=(",", ":"), ensure_ascii=False).encode("utf-8"); js_ += b" " * ((4 - len(js_) % 4) % 4)
tot = 12 + 8 + len(js_) + 8 + len(bn)
open(DST, "wb").write(struct.pack("<4sII", b"glTF", 2, tot) + struct.pack("<I4s", len(js_), b"JSON") + js_ + struct.pack("<I4s", len(bn), b"BIN\x00") + bytes(bn))
print("wrote", DST)