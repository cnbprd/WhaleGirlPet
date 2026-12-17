# -*- coding: utf-8 -*-
"""v105: replace the six flat gold bars on the white bib (prim4) with round navy shirt buttons."""
import json, struct
from collections import defaultdict
import numpy as np

SRC = r"F:\WhaleGirlPet\3d\assets\models\whale_girl_b1_maid_v104_bow.vrm"
DST = r"F:\WhaleGirlPet\3d\assets\models\whale_girl_b1_maid_v105_buttons.vrm"
b = open(SRC, "rb").read(); off = 12
jl, jt = struct.unpack_from("<I4s", b, off); j = json.loads(b[off + 8: off + 8 + jl]); bo = off + 8 + jl
bl, bt = struct.unpack_from("<I4s", b, bo); bn = bytearray(b[bo + 8: bo + 8 + bl])
CT = {5126: "<f4", 5123: "<u2", 5121: "u1", 5125: "<u4"}; NC = {"VEC3": 3, "VEC2": 2, "SCALAR": 1, "VEC4": 4}

def acc(ai):
    a = j["accessors"][ai]; bv = j["bufferViews"][a["bufferView"]]; n = NC[a["type"]]; o = bv.get("byteOffset", 0) + a.get("byteOffset", 0)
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
pr = j["meshes"][mi]["primitives"][4]
P = acc(pr["attributes"]["POSITION"]).astype(float) + tr
J = acc(pr["attributes"]["JOINTS_0"]); W = acc(pr["attributes"]["WEIGHTS_0"])
I = acc(pr["indices"]).ravel().reshape(-1, 3)
assert j["accessors"][pr["attributes"]["JOINTS_0"]]["componentType"] == 5121
assert j["accessors"][pr["indices"]]["componentType"] == 5123

# find the 6 horizontal bar components
n = len(P); par = list(range(n))
def find(x):
    while par[x] != x: par[x] = par[par[x]]; x = par[x]
    return x
for a, b_, c in I:
    par[find(b_)] = find(a); par[find(c)] = find(a)
comp = defaultdict(list)
for i in range(n): comp[find(i)].append(i)
bars = []
for r, vs in comp.items():
    Q = P[vs]
    if (Q[:, 0].max() - Q[:, 0].min()) > 0.04 and (Q[:, 2].min() > 0.17):  # wide front bar
        bars.append(vs)
bars.sort(key=lambda vs: P[vs, 1].mean())
print("bars found:", len(bars), "n each:", [len(v) for v in bars])

NS = 14; RAD = 0.0085; ZOFF = 0.0035
Pw = []; Nw = []; Jw = []; Ww = []; tris = []
base = 0
for vs in bars:
    Q = P[vs]
    cx = float(Q[:, 0].mean()); cy = float(Q[:, 1].mean()); cz = float(Q[:, 2].mean()) + ZOFF
    # take skinning from the bar vertex nearest the button center
    vi = vs[int(np.argmin(np.linalg.norm(Q - np.array([cx, cy, cz - ZOFF]), axis=1)))]
    Pw.append([cx, cy, cz]); Nw.append([0.0, 0.0, 1.0]); Jw.append(J[vi]); Ww.append(W[vi])
    for k in range(NS):
        th = 2 * np.pi * k / NS
        Pw.append([cx + RAD * np.cos(th), cy + RAD * np.sin(th), cz]); Nw.append([0.0, 0.0, 1.0]); Jw.append(J[vi]); Ww.append(W[vi])
        tris += [base, base + 1 + k, base + 1 + (k + 1) % NS]
    base += 1 + NS
Pw = np.array(Pw, float); Nw = np.array(Nw, "<f4"); Jw = np.array(Jw, "<u1"); Ww = np.array(Ww, "<f4")
Uw = np.tile(np.array([[0.03125, 0.5]], "<f4"), (len(Pw), 1))  # cell0 navy
Iw = np.array(tris, "<u2")
print("buttons:", len(bars), "verts", len(Pw), "tris", len(Iw) // 3, "y centers", sorted(np.round(Pw[::1 + NS, 1], 3).tolist()))

pr["attributes"]["POSITION"] = add_acc((Pw - tr).astype("<f4"), 5126, "VEC3", True)
pr["attributes"]["NORMAL"] = add_acc(Nw, 5126, "VEC3")
pr["attributes"]["TEXCOORD_0"] = add_acc(Uw, 5126, "VEC2")
pr["attributes"]["JOINTS_0"] = add_acc(Jw, 5121, "VEC4")
pr["attributes"]["WEIGHTS_0"] = add_acc(Ww, 5126, "VEC4")
pr["indices"] = add_acc(Iw, 5123, "SCALAR")

j["buffers"][0]["byteLength"] = len(bn)
js = json.dumps(j, separators=(",", ":"), ensure_ascii=False).encode("utf-8"); js += b" " * ((4 - len(js) % 4) % 4)
tot = 12 + 8 + len(js) + 8 + len(bn)
out = struct.pack("<4sII", b"glTF", 2, tot) + struct.pack("<I4s", len(js), b"JSON") + js + struct.pack("<I4s", len(bn), b"BIN\x00") + bytes(bn)
open(DST, "wb").write(out)
print("wrote", DST, len(out))