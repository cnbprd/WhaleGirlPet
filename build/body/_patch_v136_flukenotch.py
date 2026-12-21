# -*- coding: utf-8 -*-
"""v136: reshape FinTail fluke (mesh4 prim0, 76v/148tri closed double-shell component) in its own SVD plane:
widen lateral spread x1.08, deepen central V-notch (+NOTCH toward root at mid-span), extend both lobe tips (-LOBE).
Only fluke vertex positions/normals change; tri count / skinning / UV / material untouched."""
import json, struct
import numpy as np
from collections import defaultdict

SRC = r"F:\WhaleGirlPet\3d\assets\models\whale_girl_b1_maid_v135_earpal.vrm"
DST = r"F:\WhaleGirlPet\3d\assets\models\whale_girl_b1_maid_v136_flukenotch.vrm"
tr = np.array([0.0, -0.0014426539521596544, 0.0])
WIDEN = 1.08
NOTCH = 0.045
LOBE = 0.030
NOTCH_W = 0.38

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


pr = j["meshes"][4]["primitives"][0]; at = pr["attributes"]
P0 = acc(at["POSITION"]).astype(float); P = P0 + tr
N = acc(at["NORMAL"]).astype(float)
I = acc(pr["indices"]).ravel().reshape(-1, 3).astype(int)
assert len(P) == 475 and len(I) == 856

# --- components over used verts ---
par = list(range(len(P)))
def find(x):
    while par[x] != x: par[x] = par[par[x]]; x = par[x]
    return x
for t in I:
    a, b_, c = find(t[0]), find(t[1]), find(t[2]); par[b_] = a; par[c] = a
comp = defaultdict(list)
for i in np.unique(I): comp[find(i)].append(int(i))
sizes = sorted(len(v) for v in comp.values())
print("used components:", sizes)
fl = [sorted(v) for v in comp.values() if len(v) == 76][0]
st = [sorted(v) for v in comp.values() if len(v) == 361][0]
fmask = np.zeros(len(P), bool); fmask[fl] = True

# --- SVD frame identical to v135 diag ---
Q = P[fl]; cen = Q.mean(0); X = Q - cen
sv, U = np.linalg.svd(X, full_matrices=False)[1:]
u_ax, w_ax, n_ax = U[0], U[1], U[2]
a_s = X @ u_ax; b_s = X @ w_ax; c_s = X @ n_ax
# root side: fluke vertex nearest to the stalk
S = P[st]; d = np.linalg.norm(S[:, None, :] - Q[None, :, :], axis=2); dmin = d.min()
R = S[np.unravel_index(d.argmin(), d.shape)[0]]
b_root = (R - cen) @ w_ax
sgn = 1.0 if b_root > 0 else -1.0
bb = b_s * sgn  # root side positive
amax = np.abs(a_s).max()
s = a_s / amax
print("root b=%.3f sgn=%+.0f amax=%.3f bb[%.3f,%.3f]" % (b_root, sgn, amax, bb.min(), bb.max()))

a_new = a_s * WIDEN
bb_new = bb + NOTCH * np.exp(-(s / NOTCH_W) ** 2) - LOBE * np.abs(s) ** 1.8
b_new = bb_new * sgn
Qn = cen + np.outer(a_new, u_ax) + np.outer(b_new, w_ax) + np.outer(c_s, n_ax)
print("fluke old bbox x[%.3f,%.3f] y[%.3f,%.3f] z[%.3f,%.3f]" % (Q[:, 0].min(), Q[:, 0].max(), Q[:, 1].min(), Q[:, 1].max(), Q[:, 2].min(), Q[:, 2].max()))
print("fluke new bbox x[%.3f,%.3f] y[%.3f,%.3f] z[%.3f,%.3f]" % (Qn[:, 0].min(), Qn[:, 0].max(), Qn[:, 1].min(), Qn[:, 1].max(), Qn[:, 2].min(), Qn[:, 2].max()))

# --- apply: only fluke verts move; normals re-derived from layer side (+n / -n) ---
Pn = P.copy(); Pn[fl] = Qn
Nn = N.copy()
side = np.sign(N[fl] @ n_ax); side[side == 0] = 1.0
Nn[fl] = np.outer(side, n_ax)
# keep stalk-stalk edges distance sanity
d_after = np.linalg.norm(Pn[fl][:, None, :] - Pn[st][None, :, :], axis=2).min()
print("min fluke-stalk gap before %.4f after %.4f" % (dmin, d_after))

at["POSITION"] = add_acc(Pn.astype("<f4"), 5126, "VEC3", True)
at["NORMAL"] = add_acc(Nn.astype("<f4"), 5126, "VEC3")
j["buffers"][0]["byteLength"] = len(bn)
js = json.dumps(j, separators=(",", ":"), ensure_ascii=False).encode("utf-8"); js += b" " * ((4 - len(js) % 4) % 4)
tot = 12 + 8 + len(js) + 8 + len(bn)
open(DST, "wb").write(struct.pack("<4sII", b"glTF", 2, tot) + struct.pack("<I4s", len(js), b"JSON") + js + struct.pack("<I4s", len(bn), b"BIN\x00") + bytes(bn))
print("wrote", DST, "tris", len(I))