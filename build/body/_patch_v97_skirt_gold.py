# -*- coding: utf-8 -*-
"""v97: gold braid along the apron lower edge, merged into prim7 (apron lace, material6, joint0)."""
import json, struct
import numpy as np

SRC = r"F:\WhaleGirlPet\3d\assets\models\whale_girl_b1_maid_v96_hair_curl.vrm"
DST = r"F:\WhaleGirlPet\3d\assets\models\whale_girl_b1_maid_v97_apron_gold.vrm"

b = open(SRC, "rb").read()
off = 12
jl, jt = struct.unpack_from("<I4s", b, off)
j = json.loads(b[off + 8: off + 8 + jl])
bo = off + 8 + jl
bl, bt = struct.unpack_from("<I4s", b, bo)
bn = bytearray(b[bo + 8: bo + 8 + bl])
CT = {5126: "<f4", 5123: "<u2", 5121: "u1", 5125: "<u4"}
NC = {"VEC3": 3, "VEC2": 2, "SCALAR": 1, "VEC4": 4}


def acc(ai):
    a = j["accessors"][ai]; bv = j["bufferViews"][a["bufferView"]]
    n = NC[a["type"]]; o = bv.get("byteOffset", 0) + a.get("byteOffset", 0)
    return np.frombuffer(bytes(bn), dtype=CT[a["componentType"]], count=a["count"] * n, offset=o).reshape(a["count"], n).copy()


def add_acc(arr, ctype, atype, minmax=False):
    while len(bn) % 4:
        bn.append(0)
    o = len(bn); raw = arr.tobytes(); bn.extend(raw)
    j["bufferViews"].append({"buffer": 0, "byteOffset": o, "byteLength": len(raw)})
    a = {"bufferView": len(j["bufferViews"]) - 1, "componentType": ctype, "count": int(len(arr)), "type": atype}
    if minmax:
        a["min"] = arr.min(0).tolist(); a["max"] = arr.max(0).tolist()
    j["accessors"].append(a); return len(j["accessors"]) - 1


mi = 6
node = [n for n in j["nodes"] if n.get("mesh") == mi][0]
tr = np.array(node.get("translation", [0, 0, 0]), float)
pr1 = j["meshes"][mi]["primitives"][1]
P_ap = acc(pr1["attributes"]["POSITION"]) + tr
E = P_ap[(P_ap[:, 1] < 0.778) & (P_ap[:, 2] > 0.04)]
coef = np.polyfit(E[:, 0], E[:, 2], 4)


def zpoly(x):
    return np.polyval(coef, x)


def ribbon(rows, NS=121, xspan=0.236):
    # rows: list of (y, extra_z)
    R = len(rows)
    P = np.zeros((NS, R, 3))
    for i in range(NS):
        s = -1.0 + 2.0 * i / (NS - 1)
        x = xspan * s
        for r, (yy, dz) in enumerate(rows):
            P[i, r] = [x, yy, zpoly(x) + dz]
    Nr = np.zeros_like(P)
    for i in range(NS):
        for r in range(R):
            di = P[min(i + 1, NS - 1), r] - P[max(i - 1, 0), r]
            dr = P[i, min(r + 1, R - 1)] - P[i, max(r - 1, 0)]
            n = np.cross(di, dr)
            l = np.linalg.norm(n)
            if l < 1e-12:
                continue
            n = n / l
            if n[2] < 0:
                n = -n
            Nr[i, r] = n
    tris = []
    for i in range(NS - 1):
        for r in range(R - 1):
            a = i * R + r; b_ = (i + 1) * R + r; c = (i + 1) * R + r + 1; d = i * R + r + 1
            tris += [a, b_, c, a, c, d]
    return P.reshape(-1, 3), Nr.reshape(-1, 3), np.array(tris, "<u2")


# gold braid: main band (4 rows, slight bulge) + thin companion line, on apron just above the lace top (0.790)
P1, N1, I1 = ribbon([(0.800, 0.009), (0.808, 0.012), (0.817, 0.012), (0.825, 0.009)])
P2, N2, I2 = ribbon([(0.831, 0.008), (0.836, 0.008)])
Pw = np.concatenate([P1, P2]); Nw = np.concatenate([N1, N2]); Iw = np.concatenate([I1, I2 + len(P1)]).astype("<u2")
nV = len(Pw)
UV = np.tile(np.array([[0.15625, 0.5]], "<f4"), (nV, 1))  # cell2 gold
print("gold ribbon", nV, "verts", len(Iw) // 3, "tri; y", Pw[:, 1].min().round(3), Pw[:, 1].max().round(3), "z", Pw[:, 2].min().round(3), Pw[:, 2].max().round(3))

pr7 = j["meshes"][mi]["primitives"][7]
opos = acc(pr7["attributes"]["POSITION"]); onr = acc(pr7["attributes"]["NORMAL"])
ouv = acc(pr7["attributes"]["TEXCOORD_0"]); ojj = acc(pr7["attributes"]["JOINTS_0"]); oww = acc(pr7["attributes"]["WEIGHTS_0"])
oidx = acc(pr7["indices"]).reshape(-1)
assert j["accessors"][pr7["attributes"]["JOINTS_0"]]["componentType"] == 5123
base = len(opos)
Pv = (Pw - tr).astype("<f4")
pr7["attributes"]["POSITION"] = add_acc(np.concatenate([opos, Pv]).astype("<f4"), 5126, "VEC3", True)
pr7["attributes"]["NORMAL"] = add_acc(np.concatenate([onr, Nw.astype("<f4")]), 5126, "VEC3")
pr7["attributes"]["TEXCOORD_0"] = add_acc(np.concatenate([ouv, UV]), 5126, "VEC2")
pr7["attributes"]["JOINTS_0"] = add_acc(np.concatenate([ojj, np.zeros((nV, 4), "<u2")]).astype("<u2"), 5123, "VEC4")
pr7["attributes"]["WEIGHTS_0"] = add_acc(np.concatenate([oww, np.tile(np.array([[1, 0, 0, 0]], "<f4"), (nV, 1))]), 5126, "VEC4")
pr7["indices"] = add_acc(np.concatenate([oidx, Iw.astype("<u2") + base]).astype("<u2"), 5123, "SCALAR")
print("merged into prim7:", base, "+", nV, "verts; prims", len(j["meshes"][mi]["primitives"]))

j["buffers"][0]["byteLength"] = len(bn)
js = json.dumps(j, separators=(",", ":"), ensure_ascii=False).encode("utf-8")
js += b" " * ((4 - len(js) % 4) % 4)
tot = 12 + 8 + len(js) + 8 + len(bn)
out = struct.pack("<4sII", b"glTF", 2, tot) + struct.pack("<I4s", len(js), b"JSON") + js + struct.pack("<I4s", len(bn), b"BIN\x00") + bytes(bn)
open(DST, "wb").write(out)
print("wrote", DST, len(out))