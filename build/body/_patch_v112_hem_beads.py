# -*- coding: utf-8 -*-
"""v112: add small gold beads along the hem midline between the 14 diamonds (prim0, gold cell2)."""
import json, struct
import numpy as np

SRC = r"F:\WhaleGirlPet\3d\assets\models\whale_girl_b1_maid_v111_sleeve_gold.vrm"
DST = r"F:\WhaleGirlPet\3d\assets\models\whale_girl_b1_maid_v112_hem_beads.vrm"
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

tr = np.array([0, -0.0014426539521596544, 0]); pr = j["meshes"][6]["primitives"][0]; at = pr["attributes"]
P = acc(at["POSITION"]).astype(float) + tr; U = acc(at["TEXCOORD_0"]); Jt = acc(at["JOINTS_0"]); W = acc(at["WEIGHTS_0"]).astype("<f4")
I = acc(pr["indices"]).ravel().reshape(-1, 3).astype(int)
jd = j["accessors"][at["JOINTS_0"]]["componentType"]; idd = j["accessors"][pr["indices"]]["componentType"]
nj = 1 if jd == 5121 else 2; assert idd == 5123
Jarr = Jt.reshape(-1, nj)

gold = (np.abs(U[:, 0] - 0.15625) < 0.005) & (P[:, 1] > 0.735) & (P[:, 1] < 0.792)
hem = P[gold]
cx = (hem[:, 0].min() + hem[:, 0].max()) / 2; cz = (hem[:, 2].min() + hem[:, 2].max()) / 2
Rx = (hem[:, 0].max() - hem[:, 0].min()) / 2 + 0.0025; Rz = (hem[:, 2].max() - hem[:, 2].min()) / 2 + 0.0025 - (hem[:, 2].max() - hem[:, 2].min()) / 2  # placeholder
# use upper (narrower) band dimensions for midline surface + 3mm offset
up = P[gold & (P[:, 1] > 0.772)]; lo = P[gold & (P[:, 1] < 0.752)]
ux = (up[:, 0].max() - up[:, 0].min()) / 2; uz = (up[:, 2].max() - up[:, 2].min()) / 2
lx = (lo[:, 0].max() - lo[:, 0].min()) / 2; lz = (lo[:, 2].max() - lo[:, 2].min()) / 2
# bands are separate surfaces (upper/lower tight to cloth); midline y=0.7628 has cloth radius between them
Rx = (ux + lx) / 2 + 0.004; Rz = (uz + lz) / 2 + 0.004
print("ellipse center %.4f %.4f Rx %.4f Rz %.4f" % (cx, cz, Rx, Rz))

# diamond center angles: gold verts with y in 0.755..0.771 come in pairs (two side tips)
tip = P[gold & (P[:, 1] > 0.755) & (P[:, 1] < 0.771)]
ta = np.sort(np.degrees(np.arctan2(tip[:, 0] - cx, tip[:, 2] - cz)))
pairs = ta.reshape(-1, 2); dangs = pairs.mean(1); dangs = np.sort(dangs)
dangs = np.concatenate([dangs, [dangs[0] + 360]])
print("diamonds", len(dangs) - 1, np.round(dangs, 1))
beads = []
for k in range(len(dangs) - 1):
    a0, a1 = dangs[k], dangs[k + 1]; gap = a1 - a0
    m = max(1, int(round(gap / 15.0)))
    for q in range(1, m + 1):
        beads.append(a0 + gap * q / (m + 1))
beads = np.array(beads); print("beads", len(beads))
assert 12 <= len(beads) <= 40

SEG = 10; R = 0.0060; Y = 0.7628
newP = []; newN = []; newJ = []; newW = []; newI = []
base = len(P)
for bi, deg in enumerate(beads):
    th = np.radians(deg); st, ct = np.sin(th), np.cos(th)
    O = np.array([cx + Rx * st, Y, cz + Rz * ct])
    t = np.array([Rx * ct, 0, -Rz * st]); t /= np.linalg.norm(t)
    n = np.array([st / Rx, 0, ct / Rz]); n /= np.linalg.norm(n)
    yv = np.array([0, 1, 0])
    # nearest gold hem vertex for skin weights
    d2 = ((hem - O) ** 2).sum(1); vi = np.where(gold)[0][np.argmin(d2)]
    ring = []
    for s in range(SEG):
        ph = 2 * np.pi * s / SEG
        ring.append(O + R * (np.cos(ph) * t + np.sin(ph) * yv))
    # check winding
    v0 = ring[0] - O; v1 = ring[1] - O
    flip = np.cross(v0, v1) @ n < 0
    cidx = base + len(newP); newP.append(O); newN.append(n); newJ.append(Jarr[vi].copy()); newW.append(W[vi].copy())
    ridx = base + len(newP)
    for s in range(SEG):
        newP.append(ring[s]); newN.append(n); newJ.append(Jarr[vi].copy()); newW.append(W[vi].copy())
    for s in range(SEG):
        a = ridx + s; b2 = ridx + (s + 1) % SEG
        newI.append([cidx, b2, a] if flip else [cidx, a, b2])

newP = np.array(newP); newN = np.array(newN); newJ = np.array(newJ); newW = np.array(newW); newI = np.array(newI, int) + 0
print("bead verts", len(newP), "tris", len(newI), "z range %.3f..%.3f x %.3f..%.3f" % (newP[:, 2].min(), newP[:, 2].max(), newP[:, 0].min(), newP[:, 0].max()))

Pv = np.concatenate([P, newP]).astype("<f4"); Nv = np.concatenate([acc(at["NORMAL"]).astype(float), newN]).astype("<f4")
Uv = np.concatenate([U, np.tile(np.array([[0.15625, 0.5]], "<f4"), (len(newP), 1))]).astype("<f4")
Jv = np.concatenate([Jarr, newJ]).astype("u1" if nj == 1 else "<u2")
Wv = np.concatenate([W, newW]).astype("<f4")
Iv = np.concatenate([I.ravel(), newI.ravel()]).astype("<u2")
at["POSITION"] = add_acc((Pv - tr).astype("<f4"), 5126, "VEC3", True)
at["NORMAL"] = add_acc(Nv, 5126, "VEC3")
at["TEXCOORD_0"] = add_acc(Uv, 5126, "VEC2")
at["JOINTS_0"] = add_acc(Jv, 5121 if nj == 1 else 5123, "VEC4")
at["WEIGHTS_0"] = add_acc(Wv, 5126, "VEC4")
pr["indices"] = add_acc(Iv.ravel(), 5123, "SCALAR")
print("prim0 after:", len(Pv), "v", len(Iv) // 3, "tri")

j["buffers"][0]["byteLength"] = len(bn)
js = json.dumps(j, separators=(",", ":"), ensure_ascii=False).encode("utf-8"); js += b" " * ((4 - len(js) % 4) % 4)
tot = 12 + 8 + len(js) + 8 + len(bn)
open(DST, "wb").write(struct.pack("<4sII", b"glTF", 2, tot) + struct.pack("<I4s", len(js), b"JSON") + js + struct.pack("<I4s", len(bn), b"BIN\x00") + bytes(bn))
print("wrote", DST)