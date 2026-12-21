"""v157 chestclean — (A) drop the flipped-normal top-hem flap on the white apron bib (prim1, 168 tri at y1.286..1.314),
which rendered as a grey sawtooth band across the chest; (B) shrink the CollarBow loops (mesh10: gold ring + dark fill + knot,
components with zmax<0.14) about the knot centre (0,1.428,0.118) by (0.60,0.62,0.60) so the bow reads as a bowtie instead of
two oversized black ovals; hanging ribbon tails stay untouched.
"""
import json, struct
import numpy as np

SRC = r"F:\WhaleGirlPet\3d\assets\models\whale_girl_b1_maid_v156_cuffslim.vrm"
DST = r"F:\WhaleGirlPet\3d\assets\models\whale_girl_b1_maid_v157_chestclean.vrm"

b = open(SRC, "rb").read(); off = 12
jl = struct.unpack_from("<I", b, off)[0]; j = json.loads(b[off + 8: off + 8 + jl]); bo = off + 8 + jl
bl = struct.unpack_from("<I", b, bo)[0]; bn = bytearray(b[bo + 8: bo + 8 + bl])
CT = {5126: "<f4", 5123: "<u2", 5121: "u1", 5125: "<u4"}; NCc = {"VEC3": 3, "VEC2": 2, "SCALAR": 1, "VEC4": 4}


def acc(ai):
    a = j["accessors"][ai]; bv = j["bufferViews"][a["bufferView"]]; n = NCc[a["type"]]; o = bv.get("byteOffset", 0) + a.get("byteOffset", 0)
    return np.frombuffer(bytes(bn), dtype=CT[a["componentType"]], count=a["count"] * n, offset=o).reshape(a["count"], n).copy()


def add_acc(arr, ctype, atype, minmax=False):
    while len(bn) % 4: bn.append(0)
    o = len(bn); raw = arr.tobytes(); bn.extend(raw)
    j["bufferViews"].append({"buffer": 0, "byteOffset": o, "byteLength": len(raw)})
    a = {"bufferView": len(j["bufferViews"]) - 1, "componentType": ctype, "count": int(len(arr)), "type": atype}
    if minmax: a["min"] = arr.min(0).tolist(); a["max"] = arr.max(0).tolist()
    j["accessors"].append(a); return len(j["accessors"]) - 1


# ---- A) apron prim1: remove flipped-normal hem tris, compact verts ----
pr = j["meshes"][6]["primitives"][1]; at = pr["attributes"]
P = acc(at["POSITION"]).astype(float); N = acc(at["NORMAL"]).astype(float); U = acc(at["TEXCOORD_0"]).astype(float)
J = acc(at["JOINTS_0"]).astype(np.uint8); W = acc(at["WEIGHTS_0"]).astype("<f4"); I = acc(pr["indices"]).ravel().reshape(-1, 3).astype(int)
bad = (N[I][:, :, 2] < 0).all(1)
I2 = I[~bad]
used = np.unique(I2)
remap = -np.ones(len(P), int); remap[used] = np.arange(len(used))
I2 = remap[I2]
print("apron prim1: drop tris", int(bad.sum()), "verts", len(P), "->", len(used), "tris", len(I), "->", len(I2))
# lift the bib forward so the bodice bust (zmax 0.208 at y1.24..1.28) no longer pokes through the apron surface/rim
Pu = P[used].copy()
ramp = np.clip((Pu[:, 1] - 1.10) / 0.14, 0.0, 1.0)
dz = 0.0 * ramp * ramp
Pu[:, 2] += dz
print("apron bib lifted +%.3f..+%.3f m, zmax %.3f -> %.3f" % (dz.min(), dz.max(), P[used][:, 2].max(), Pu[:, 2].max()))
P[used] = Pu
at["POSITION"] = add_acc(P[used].astype("<f4"), 5126, "VEC3", True)
# also tuck the bodice bust front inward under the bib so it cannot intersect the apron lining (hidden zone only)
p0 = j["meshes"][6]["primitives"][0]; a0 = p0["attributes"]
P0 = acc(a0["POSITION"]).astype(float); N0 = acc(a0["NORMAL"]).astype(float); U0 = acc(a0["TEXCOORD_0"]).astype(float)
J0 = acc(a0["JOINTS_0"]).astype(np.uint8); W0 = acc(a0["WEIGHTS_0"]).astype("<f4")
w = np.clip((P0[:, 2] - 0.12) / 0.06, 0, 1) * np.clip((P0[:, 1] - 1.16) / 0.04, 0, 1) * np.clip((1.33 - P0[:, 1]) / 0.03, 0, 1) * np.clip((0.14 - np.abs(P0[:, 0])) / 0.02, 0, 1)
print("bodice tuck: verts touched", int((w > 0).sum()), "max dz -%.3f, zmax in band %.3f -> %.3f" % (0.014 * w.max(), P0[(P0[:,1]>1.2)&(P0[:,1]<1.3)&(np.abs(P0[:,0])<0.12), 2].max(), (P0[:, 2] - 0.014 * w)[(P0[:,1]>1.2)&(P0[:,1]<1.3)&(np.abs(P0[:,0])<0.12)].max()))
P0[:, 2] -= 0.014 * w
a0["POSITION"] = add_acc(P0.astype("<f4"), 5126, "VEC3", True)
a0["NORMAL"] = add_acc(N0.astype("<f4"), 5126, "VEC3")
a0["TEXCOORD_0"] = add_acc(U0.astype("<f4"), 5126, "VEC2")
a0["JOINTS_0"] = add_acc(J0.astype("<u1"), 5121, "VEC4")
a0["WEIGHTS_0"] = add_acc(W0.astype("<f4"), 5126, "VEC4")
p0["indices"] = add_acc(acc(p0["indices"]).ravel().astype("<u2"), 5123, "SCALAR")
at["NORMAL"] = add_acc(N[used].astype("<f4"), 5126, "VEC3")
at["TEXCOORD_0"] = add_acc(U[used].astype("<f4"), 5126, "VEC2")
at["JOINTS_0"] = add_acc(J[used].astype("<u1"), 5121, "VEC4")
at["WEIGHTS_0"] = add_acc(W[used].astype("<f4"), 5126, "VEC4")
pr["indices"] = add_acc(I2.ravel().astype("<u2"), 5123, "SCALAR")

# ---- A2) clean white seam band bridging the apron top boundary (y1.272 -> ~1.300), white cell1, joint3 UpperChest ----
nu = 24; Vb = []; Fb = []
for i in range(nu + 1):
    t = -1.0 + 2.0 * i / nu; x = 0.108 * t
    zb = 0.218 - 0.004 * t * t
    yt = 1.300 - 0.006 * t * t
    Vb.append([x, 1.270, zb]); Vb.append([x, yt, zb - 0.001])
for i in range(nu):
    a0 = 2 * i; a1 = 2 * i + 2
    Fb.append([a0, a0 + 1, a1 + 1]); Fb.append([a0, a1 + 1, a1])
Vb = np.array(Vb); Fb = np.array(Fb)
P2 = np.vstack([P[used], Vb]); N2 = np.vstack([N[used], np.tile(np.array([[0.0, 0.0, 1.0]]), (len(Vb), 1))])
U2 = np.vstack([U[used], np.tile(np.array([[(1 + 0.5) / 16.0, 0.5]]), (len(Vb), 1))])
J2 = np.vstack([J[used], np.tile(np.array([[3, 0, 0, 0]], np.uint8), (len(Vb), 1))])
W2 = np.vstack([W[used], np.tile(np.array([[1.0, 0, 0, 0]], "<f4"), (len(Vb), 1))])
I2 = np.vstack([I2, Fb + len(P[used])]).astype("<u2")
print("apron seam band: +%d verts +%d tris, bbox %s..%s" % (len(Vb), len(Fb), Vb.min(0).round(3), Vb.max(0).round(3)))
at["POSITION"] = add_acc(P2.astype("<f4"), 5126, "VEC3", True)
at["NORMAL"] = add_acc(N2.astype("<f4"), 5126, "VEC3")
at["TEXCOORD_0"] = add_acc(U2.astype("<f4"), 5126, "VEC2")
at["JOINTS_0"] = add_acc(J2.astype("<u1"), 5121, "VEC4")
at["WEIGHTS_0"] = add_acc(W2.astype("<f4"), 5126, "VEC4")
pr["indices"] = add_acc(I2.ravel(), 5123, "SCALAR")

# ---- B) collar bow loops shrink ----
pr = j["meshes"][10]["primitives"][0]; at = pr["attributes"]
P = acc(at["POSITION"]).astype(float); N = acc(at["NORMAL"]).astype(float); U = acc(at["TEXCOORD_0"]).astype(float)
J = acc(at["JOINTS_0"]).astype(np.uint8); W = acc(at["WEIGHTS_0"]).astype("<f4"); I = acc(pr["indices"]).ravel().reshape(-1, 3).astype(int)
par = list(range(len(P)))
def f(x):
    while par[x] != x:
        par[x] = par[par[x]]; x = par[x]
    return x
for t in I:
    a_, b_, c_ = f(int(t[0])), f(int(t[1])), f(int(t[2]))
    par[b_] = a_; par[c_] = a_
lab = np.array([f(i) for i in range(len(P))])
C = np.array([0.0, 1.428, 0.118]); S = np.array([0.60, 0.62, 0.60])
nsel = 0
for l in sorted(set(lab.tolist())):
    s = lab == l
    if P[s, 2].max() < 0.14:  # loops / fills / knot
        P[s] = C + (P[s] - C) * S; nsel += int(s.sum())
# ribbons: pull slightly inward in x so tails stay tucked under the smaller loops
rib = ~np.isin(lab, [l for l in set(lab.tolist()) if P[lab == l, 2].max() < 0.14])
P[rib, 0] *= 0.86
print("bow loops verts scaled", nsel, "ribbon verts", int(rib.sum()), "new bbox", P.min(0).round(3), P.max(0).round(3))
at["POSITION"] = add_acc(P.astype("<f4"), 5126, "VEC3", True)
at["NORMAL"] = add_acc(N.astype("<f4"), 5126, "VEC3")
at["TEXCOORD_0"] = add_acc(U.astype("<f4"), 5126, "VEC2")
at["JOINTS_0"] = add_acc(J.astype("<u1"), 5121, "VEC4")
at["WEIGHTS_0"] = add_acc(W.astype("<f4"), 5126, "VEC4")
pr["indices"] = add_acc(I.ravel().astype("<u2"), 5123, "SCALAR")

j["buffers"][0]["byteLength"] = len(bn)
# accessor bounds for any other accessors referencing old views are untouched; original views remain in buffer
js = json.dumps(j, separators=(",", ":"), ensure_ascii=False).encode("utf-8"); js += b" " * ((4 - len(js) % 4) % 4)
tot = 12 + 8 + len(js) + 8 + len(bn)
open(DST, "wb").write(struct.pack("<4sII", b"glTF", 2, tot) + struct.pack("<I4s", len(js), b"JSON") + js + struct.pack("<I4s", len(bn), b"BIN\x00") + bytes(bn))
print("wrote", DST)