# -*- coding: utf-8 -*-
"""v139: v138 fluke re-oriented — plate normal turned toward rear [0.55,0.05,-0.83], outline scale 1.16, root stays on stalk end.
Old 76v/148tri fluke tris are dropped (verts stay as unreferenced history); new 226v/448tri closed shell:
sagittal-leaning plane (normal ~[0.80,0.05,-0.60]) so side & 3/4 cameras read the two-lobe + V-notch outline,
tapered thickness (edge 4mm -> belly 10mm), skin weights copied from nearest old fluke vert, UV = MaidPalette cell12."""
import json, struct
import numpy as np
from collections import defaultdict
from scipy.interpolate import CubicSpline

SRC = r"F:\WhaleGirlPet\3d\assets\models\whale_girl_b1_maid_v136_flukenotch.vrm"
DST = r"F:\WhaleGirlPet\3d\assets\models\whale_girl_b1_maid_v139_flukeyaw.vrm"
tr = np.array([0.0, -0.0014426539521596544, 0.0])
N_HAT = np.array([0.55, 0.05, -0.83]); N_HAT /= np.linalg.norm(N_HAT)
K = 28            # boundary samples around
T = 4             # radial rings
T_EDGE = 0.0025
T_BELLY = 0.0105
C2 = np.array([0.0, 0.155])  # 2D centre of radial grid (q,p)
SCALE = 1.16
ROOT_EMBED = 0.012

# right-half outline (q, p) bottom-centre -> up outer edge -> lobe tip -> notch centre
half = [(0.000, 0.000), (0.040, 0.022), (0.115, 0.075), (0.175, 0.155), (0.194, 0.250),
        (0.190, 0.318), (0.204, 0.376), (0.212, 0.428), (0.182, 0.406), (0.150, 0.372),
        (0.112, 0.346), (0.056, 0.318), (0.022, 0.262), (0.000, 0.215)]
pts = half + [(-q, p) for q, p in reversed(half[1:-1])]
pts = np.array(pts) * SCALE
seg = np.linalg.norm(np.diff(np.vstack([pts, pts[:1]]), axis=0), axis=1)
u = np.concatenate([[0], np.cumsum(seg)])
cs_q = CubicSpline(u, np.concatenate([pts[:, 0], pts[:1, 0]]), bc_type="periodic")
cs_p = CubicSpline(u, np.concatenate([pts[:, 1], pts[:1, 1]]), bc_type="periodic")
uu = np.linspace(0, u[-1], K, endpoint=False)
B = np.stack([cs_q(uu), cs_p(uu)], axis=1)           # (K,2) boundary CCW
out2 = B - C2; out2 /= np.linalg.norm(out2, axis=1, keepdims=True)

# plane frame
P_AX = np.array([0.0, 1.0, 0.0]); P_AX = P_AX - (P_AX @ N_HAT) * N_HAT; P_AX /= np.linalg.norm(P_AX)
Q_AX = np.cross(P_AX, N_HAT)
Q_AX /= np.linalg.norm(Q_AX)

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
J = acc(at["JOINTS_0"]).astype(np.uint8); W = acc(at["WEIGHTS_0"]).astype("<f4")
I = acc(pr["indices"]).ravel().reshape(-1, 3).astype(int)
assert len(P) == 475 and len(I) == 856
print("JOINTS accessor ctype", j["accessors"][at["JOINTS_0"]]["componentType"], "idx", j["accessors"][pr["indices"]]["componentType"])

par = list(range(len(P)))
def find(x):
    while par[x] != x: par[x] = par[par[x]]; x = par[x]
    return x
for t in I:
    a, b_, c = find(t[0]), find(t[1]), find(t[2]); par[b_] = a; par[c] = a
comp = defaultdict(list)
for i in np.unique(I): comp[find(i)].append(int(i))
fl = sorted([sorted(v) for v in comp.values() if len(v) == 76][0])
st = sorted([sorted(v) for v in comp.values() if len(v) == 361][0])
fmask = np.zeros(len(P), bool); fmask[fl] = True
keep_tris = I[~fmask[I].all(axis=1)]
fl_tris = I[fmask[I].all(axis=1)]
print("drop fluke tris", len(fl_tris), "keep", len(keep_tris))

# root origin: point on the stalk nearest to the old fluke
S = P[st]; Q = P[fl]
d = np.linalg.norm(S[:, None, :] - Q[None, :, :], axis=2)
ri = np.unravel_index(d.argmin(), d.shape)[0]
O = S[ri].copy()
near = S[np.linalg.norm(S - O, axis=1) < 0.03]
print("stalk end O", O.round(3), "stalk verts within 3cm:", len(near), "old fluke centroid", Q.mean(0).round(3))

def to_world(q, p, off_n):
    return O + q * Q_AX + (p - ROOT_EMBED) * P_AX + off_n * N_HAT

# ---- layers: front (+n) and back (-n) ----
V = []; VN = []
def build_layer(sign):
    start = len(V) - 0
    idx0 = len(V)
    V.append(to_world(C2[0], C2[1], sign * T_BELLY)); VN.append(sign * N_HAT)
    rings = {}
    for r in range(1, T + 1):
        f = r / T
        th = T_EDGE + (T_BELLY - T_EDGE) * (1 - f * f)
        for k in range(K):
            q2, p2 = C2 + f * out2[k] * np.linalg.norm(B[k] - C2)
            V.append(to_world(q2, p2, sign * th))
            nn = sign * (0.75 * N_HAT + 0.65 * (out2[k, 0] * Q_AX + out2[k, 1] * P_AX))
            VN.append(nn / np.linalg.norm(nn))
        rings[r] = idx0 + 1 + (r - 1) * K
    return idx0, rings

fi, fring = build_layer(+1.0)
bi, bring = build_layer(-1.0)
V = np.array(V); VN = np.array(VN)
tris = []
# centre fans
for k in range(K):
    k2 = (k + 1) % K
    tris.append([fi, fring[1] + k, fring[1] + k2])
    tris.append([bi, bring[1] + k2, bring[1] + k])
for r in range(1, T):
    for k in range(K):
        k2 = (k + 1) % K
        tris.append([fring[r] + k, fring[r + 1] + k, fring[r + 1] + k2])
        tris.append([fring[r] + k, fring[r + 1] + k2, fring[r] + k2])
        tris.append([bring[r] + k, bring[r + 1] + k2, bring[r + 1] + k])
        tris.append([bring[r] + k, bring[r] + k2, bring[r + 1] + k2])
for k in range(K):  # rim
    k2 = (k + 1) % K
    tris.append([fring[T] + k, bring[T] + k, bring[T] + k2])
    tris.append([fring[T] + k, bring[T] + k2, fring[T] + k2])
tris = np.array(tris, int)
# winding check: front tris normal should agree with +N_HAT
def tri_n(pts, t):
    return np.cross(pts[t[:, 1]] - pts[t[:, 0]], pts[t[:, 2]] - pts[t[:, 0]])
nv = len(V)
tn = tri_n(V, tris)
cen = V.mean(0)
area2 = np.linalg.norm(tn, axis=1)
flip = np.zeros(len(tris), bool)
# generic: constant orientation is fine if signed volume positive; use divergence test
vol = np.einsum("ij,ij->i", V[tris[:, 0]] - cen, tn).sum()
print("signed volume proxy %.6f" % vol)
if vol < 0:
    tris = tris[:, [0, 2, 1]]

# ---- skinning: copy from nearest old fluke vert (world-space) ----
d2 = ((V[:, None, :] - Q[None, :, :]) ** 2).sum(2)
nn_idx = d2.argmin(1)
Jadd = np.array([J[fl[k]] for k in nn_idx], dtype=np.uint8)
Wadd = np.array([W[fl[k]] for k in nn_idx], dtype="<f4")
Uadd = np.tile(np.array([[0.78125, 0.5]], float), (nv, 1))

Pv = np.vstack([P, V]) - tr
Nv = np.vstack([N, VN]); Uv = np.vstack([U, Uadd]); Jv = np.vstack([J, Jadd]); Wv = np.vstack([W, Wadd])
Iv = np.vstack([keep_tris, tris]).astype("<u2")
assert len(Iv) < 65536
print("new fluke bbox x[%.3f,%.3f] y[%.3f,%.3f] z[%.3f,%.3f]" % (V[:, 0].min(), V[:, 0].max(), V[:, 1].min(), V[:, 1].max(), V[:, 2].min(), V[:, 2].max()))
print("after: verts", len(Pv), "tris", len(Iv))
print("Q_AX", Q_AX.round(3), "P_AX", P_AX.round(3), "N", N_HAT.round(3))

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

