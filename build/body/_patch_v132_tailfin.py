# -*- coding: utf-8 -*-
"""v132: rebuild FinTail fluke (mesh4 prim0, 38-vert ribbon component) into a thicker, wider two-layer fin:
widen across ribbon plane x1.85, lengthen x1.06, extrude +/-0.0085m along ribbon normal, closed rim.
Stalk geometry (361v) untouched; skinning copied from original fluke verts; same material/UV."""
import json, struct
import numpy as np

SRC = r"F:\WhaleGirlPet\3d\assets\models\whale_girl_b1_maid_v131_brow.vrm"
DST = r"F:\WhaleGirlPet\3d\assets\models\whale_girl_b1_maid_v132_tailfin.vrm"
tr = np.array([0.0, -0.0014426539521596544, 0.0])
WIDEN = 1.85
LENGTHEN = 1.06
THICK = 0.0085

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
N = acc(at["NORMAL"]).astype(float); U = acc(at["TEXCOORD_0"]).astype(float)
J = acc(at["JOINTS_0"]).astype("<u2"); W = acc(at["WEIGHTS_0"]).astype("<f4")
I = acc(pr["indices"]).ravel().reshape(-1, 3).astype(int)
assert len(P) == 399 and len(I) == 744

# --- find the small (fluke) component ---
par = list(range(len(P)))
def find(x):
    while par[x] != x: par[x] = par[par[x]]; x = par[x]
    return x
for t in I:
    a, b_, c = find(t[0]), find(t[1]), find(t[2]); par[b_] = a; par[c] = a
from collections import defaultdict
comp = defaultdict(list)
for i in range(len(P)): comp[find(i)].append(i)
small = [sorted(v) for v in comp.values() if len(v) == 38][0]
smask = np.zeros(len(P), bool); smask[small] = True
fl_tris = I[smask[I].all(axis=1)]
other_tris = I[~smask[I].all(axis=1)]
print("fluke verts", len(small), "tris", len(fl_tris), "| stalk tris", len(other_tris))

# --- local frame ---
Q = P[smask]; cen = Q.mean(0)
X = Q - cen
C = X.T @ X / len(X)
evals, evecs = np.linalg.eigh(C)
order = np.argsort(evals)[::-1]
u_ax = evecs[:, order[0]]; w_ax = evecs[:, order[1]]; n_ax = evecs[:, order[2]]
# orient normal toward average vertex normal (outer face)
if n_ax @ N[smask].mean(0) < 0: n_ax = -n_ax
# make width axis point roughly +y
if w_ax[1] < 0: w_ax = -w_ax
print("axes u", u_ax.round(3), "w", w_ax.round(3), "n", n_ax.round(3), "evals", evals.round(5))
a_s = X @ u_ax; b_s = X @ w_ax; c_s = X @ n_ax
a_root = a_s.min()
a_new = a_root + (a_s - a_root) * LENGTHEN
b_new = b_s * WIDEN
Qn = cen + np.outer(a_new, u_ax) + np.outer(b_new, w_ax) + np.outer(c_s, n_ax)
print("fluke old bbox x[%.3f,%.3f] y[%.3f,%.3f] z[%.3f,%.3f]" % (Q[:,0].min(), Q[:,0].max(), Q[:,1].min(), Q[:,1].max(), Q[:,2].min(), Q[:,2].max()))
print("fluke new bbox x[%.3f,%.3f] y[%.3f,%.3f] z[%.3f,%.3f]" % (Qn[:,0].min(), Qn[:,0].max(), Qn[:,1].min(), Qn[:,1].max(), Qn[:,2].min(), Qn[:,2].max()))

# --- winding check against outward normal ---
def tri_normal(pts, tri):
    e1 = pts[tri[:, 1]] - pts[tri[:, 0]]; e2 = pts[tri[:, 2]] - pts[tri[:, 0]]
    return np.cross(e1, e2)

idmap = {g: k for k, g in enumerate(small)}
fl_local = np.array([[idmap[v] for v in t] for t in fl_tris])
gn = tri_normal(Qn, fl_local)
dots = np.einsum("ij,j->i", gn, n_ax)
flip = dots.mean() < 0
print("fluke tri winding flip:", flip, "mean dot", dots.mean())
if flip:
    fl_local = fl_local[:, [0, 2, 1]]
    fl_tris = fl_tris[:, [0, 2, 1]]
    gn = -gn

# --- boundary edges (undirected) for rim ---
from collections import Counter
ec = Counter()
for t in fl_local:
    for a_, b_ in ((t[0], t[1]), (t[1], t[2]), (t[2], t[0])):
        ec[tuple(sorted((a_, b_)))] += 1
bedges = [e for e, c in ec.items() if c == 1]
print("boundary edges", len(bedges))

# --- build new vertices (front +n*THICK, back -n*THICK) ---
base = len(P)
nf = base; nb = base + 38
Padd = np.vstack([Qn + n_ax * THICK, Qn - n_ax * THICK])
Nadd = np.vstack([np.tile(n_ax, (38, 1)), np.tile(-n_ax, (38, 1))])
Uadd = np.tile(np.array([[0.78125, 0.5]], float), (76, 1))  # MaidPalette cell12 deep grey-blue like tail tube
Jadd = np.vstack([J[smask], J[smask]]).astype("<u2")
Wadd = np.vstack([W[smask], W[smask]]).astype("<f4")
newI = []
for t in fl_local:
    newI.append([nf + t[0], nf + t[1], nf + t[2]])
    newI.append([nb + t[2], nb + t[1], nb + t[0]])
# rim: for each boundary edge (a,b), connect nf+a -> nf+b with nb
for a_, b_ in bedges:
    # orientation: find direction as used in the single triangle
    # choose order so that quad outward normal points away from slab
    newI.append([nf + a_, nb + a_, nb + b_])
    newI.append([nf + a_, nb + b_, nf + b_])
newI = np.array(newI, int)
# fix rim winding if inverted: check rim normal vs outward radial from centroid
rim_pts = np.vstack([P, Padd])
for k in range(len(newI) - len(bedges) * 2, len(newI)):
    t = newI[k]
    nrm = np.cross(rim_pts[t[1]] - rim_pts[t[0]], rim_pts[t[2]] - rim_pts[t[0]])
    mid = rim_pts[t].mean(0)
    radial = mid - cen; radial -= (radial @ n_ax) * n_ax
    if nrm @ radial < 0:
        newI[k] = t[[0, 2, 1]]

Pv = np.vstack([P, Padd]) - tr
Nv = np.vstack([N, Nadd]); Uv = np.vstack([U, Uadd]); Jv = np.vstack([J, Jadd]); Wv = np.vstack([W, Wadd])
Iv = np.vstack([other_tris, newI]).astype("<u2")
print("after: verts", len(Pv), "tris", len(Iv), "bbox x[%.3f,%.3f] y[%.3f,%.3f] z[%.3f,%.3f]" % (Pv[:,0].min(), Pv[:,0].max(), Pv[:,1].min(), Pv[:,1].max(), Pv[:,2].min(), Pv[:,2].max()))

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