# -*- coding: utf-8 -*-
"""v134: v133 headdress rebuild + gold piping strip on the crown frill boundary.
Base: v132. mesh7 (HeaddressMesh) prim0 rebuilt as in v133 (solidify 5 comps + light blue-grey under-tier),
but rim strips of the crown frill (582v comp) get dedicated vertices with UV = MaidPalette cell2 gold (0.15625,0.5)."""
import json, struct
import numpy as np
from collections import defaultdict

SRC = r"F:\WhaleGirlPet\3d\assets\models\whale_girl_b1_maid_v132_tailfin.vrm"
DST = r"F:\WhaleGirlPet\3d\assets\models\whale_girl_b1_maid_v134_headdress_trim.vrm"
TH = {582: 0.008, 325: 0.006, 291: 0.010, 192: 0.008}
GOLD = np.array([0.15625, 0.5])
TIER_SCALE = 1.055
TIER_SHIFT = np.array([0.0, -0.010, -0.014])
TIER_ANCHOR = np.array([0.0, 1.70, 0.05])
TIER_TH = 0.006
TIER_UV = (0.84, 0.5)

FB = open(SRC, "rb").read(); off = 12
jl = struct.unpack_from("<I", FB, off)[0]; j = json.loads(FB[off + 8: off + 8 + jl]); bo = off + 8 + jl
bl = struct.unpack_from("<I", FB, bo)[0]; bn = bytearray(FB[bo + 8: bo + 8 + bl])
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


pr = j["meshes"][7]["primitives"][0]; at = pr["attributes"]
assert set(at) == {"POSITION", "NORMAL", "TEXCOORD_0", "JOINTS_0", "WEIGHTS_0"} and "targets" not in pr
P = acc(at["POSITION"]).astype(float); N = acc(at["NORMAL"]).astype(float).copy()
U = acc(at["TEXCOORD_0"]).astype(float); J = acc(at["JOINTS_0"]); W = acc(at["WEIGHTS_0"])
I = acc(pr["indices"]).ravel().reshape(-1, 3).astype(int)
n0 = len(P); assert n0 == 1715 and len(I) == 2656

par = list(range(n0))
def find(x):
    while par[x] != x: par[x] = par[par[x]]; x = par[x]
    return x
for t in I:
    a, b_, c = find(t[0]), find(t[1]), find(t[2]); par[b_] = a; par[c] = a
comp = defaultdict(list)
for i in range(n0): comp[find(i)].append(i)
comps = sorted([sorted(v) for v in comp.values()], key=len, reverse=True)
sizes = [len(v) for v in comps]; print("component sizes", sizes)
assert sizes == [582, 325, 325, 291, 192]

Pn = [P]; Nn = [N]; Un = [U]; Jn = [J]; Wn = [W]; In = [I.copy()]
cur = n0
tris_add = []

# pre-allocate gold copies for the crown comp (front & back layer) lazily
gold_dup = {}

def gold_copy(v, layer):
    """layer 0 = front (P,N), 1 = back (P-N*t). returns new index"""
    global cur
    key = (v, layer)
    if key in gold_dup: return gold_dup[key]
    t = TH[582]
    if layer == 0:
        Pn.append(P[[v]]); Nn.append(N[[v]])
    else:
        Pn.append(P[[v]] - N[[v]] * t); Nn.append(-N[[v]])
    Un.append(GOLD.reshape(1, 2)); Jn.append(J[[v]]); Wn.append(W[[v]])
    gold_dup[key] = cur; cur += 1
    return cur - 1


def solidify(vlist, t, gold_rim=False):
    global cur, tris_add
    vset = set(vlist); dup = {v: cur + k for k, v in enumerate(vlist)}; cur += len(vlist)
    vs = np.array(vlist)
    Pn.append(P[vs] - N[vs] * t); Nn.append(-N[vs]); Un.append(U[vs]); Jn.append(J[vs]); Wn.append(W[vs])
    mask = np.array([all(x in vset for x in t_) for t_ in I])
    ct = I[mask]
    tris_add.append(np.array([[dup[c], dup[b], dup[a]] for a, b, c in ct], dtype=np.int64))
    ed = defaultdict(list)
    for a, b, c in ct:
        for u_, v_ in ((a, b), (b, c), (c, a)): ed[(min(u_, v_), max(u_, v_))].append((u_, v_))
    rim = []
    for k, lst in ed.items():
        if len(lst) == 1:
            u_, v_ = lst[0]
            if gold_rim:
                fu, fv, bu, bv = gold_copy(u_, 0), gold_copy(v_, 0), gold_copy(u_, 1), gold_copy(v_, 1)
                rim.append([fu, bu, bv]); rim.append([fu, bv, fv])
            else:
                rim.append([u_, dup[u_], dup[v_]]); rim.append([u_, dup[v_], v_])
    nb = sum(1 for lst in ed.values() if len(lst) == 1)
    tris_add.append(np.array(rim, dtype=np.int64))
    print("  solidify n=%d t=%.3f boundary=%d rim_tris=%d gold=%s" % (len(vlist), t, nb, len(rim), gold_rim))
    return dup


for vs in comps:
    solidify(vs, TH[len(vs)], gold_rim=(len(vs) == 582))

# under-tier ruffle (copy of crown, light blue-grey, solid 6mm)
c0 = comps[0]
vs = np.array(c0)
Q = TIER_ANCHOR + (P[vs] - TIER_ANCHOR) * TIER_SCALE + TIER_SHIFT
f0 = cur; cur += len(vs)
Pn.append(Q); Nn.append(N[vs].copy()); Un.append(np.tile(np.array(TIER_UV), (len(vs), 1))); Jn.append(J[vs]); Wn.append(W[vs])
b0 = cur; cur += len(vs)
Pn.append(Q - N[vs] * TIER_TH); Nn.append(-N[vs]); Un.append(np.tile(np.array(TIER_UV), (len(vs), 1))); Jn.append(J[vs]); Wn.append(W[vs])
loc = {v: k for k, v in enumerate(c0)}
vset = set(c0)
mask = np.array([all(x in vset for x in t_) for t_ in I])
ct = I[mask]
ftris = np.array([[f0 + loc[a], f0 + loc[b], f0 + loc[c]] for a, b, c in ct], dtype=np.int64)
btris = np.array([[b0 + loc[c], b0 + loc[b], b0 + loc[a]] for a, b, c in ct], dtype=np.int64)
ed = defaultdict(list)
for a, b, c in ct:
    for u_, v_ in ((a, b), (b, c), (c, a)): ed[(min(u_, v_), max(u_, v_))].append((u_, v_))
rim = []
for k, lst in ed.items():
    if len(lst) == 1:
        u_, v_ = lst[0]
        rim.append([f0 + loc[u_], b0 + loc[u_], b0 + loc[v_]]); rim.append([f0 + loc[u_], b0 + loc[v_], f0 + loc[v_]])
tris_add += [ftris, btris, np.array(rim, dtype=np.int64)]
print("  tier n=%d front=%d back=%d rim_tris=%d" % (len(vs), f0, b0, len(rim)))

P_all = np.concatenate(Pn).astype("<f4"); N_all = np.concatenate(Nn).astype("<f4"); U_all = np.concatenate(Un).astype("<f4")
J_all = np.concatenate(Jn); W_all = np.concatenate(Wn).astype("<f4")
I_all = np.concatenate([In[0]] + tris_add).astype("<u2")
ln = np.linalg.norm(N_all, axis=1, keepdims=True); ln[ln == 0] = 1; N_all = (N_all / ln).astype("<f4")
print("verts", n0, "->", len(P_all), "tris", len(I), "->", len(I_all), "max index", I_all.max())
assert I_all.max() < 65535

pr["attributes"]["POSITION"] = add_acc(P_all, 5126, "VEC3", True)
pr["attributes"]["NORMAL"] = add_acc(N_all, 5126, "VEC3")
pr["attributes"]["TEXCOORD_0"] = add_acc(U_all, 5126, "VEC2")
pr["attributes"]["JOINTS_0"] = add_acc(J_all, 5123, "VEC4")
pr["attributes"]["WEIGHTS_0"] = add_acc(W_all, 5126, "VEC4")
pr["indices"] = add_acc(I_all.reshape(-1), 5123, "SCALAR")
while len(bn) % 4: bn.append(0)

jb = json.dumps(j, separators=(",", ":"), ensure_ascii=False).encode("utf-8")
while len(jb) % 4: jb += b" "
out = FB[:12] + struct.pack("<I", len(jb)) + b"JSON" + jb + struct.pack("<I", len(bn)) + b"BIN\x00" + bytes(bn)
open(DST, "wb").write(out)
print("wrote", DST, len(out))