# -*- coding: utf-8 -*-
"""v108: rebuild the white sleeve cuff frills (prim3, joints 50/69) as rounded 6-lobe scallops (32 seg, 6 rings)."""
import json, struct
import numpy as np

SRC = r"F:\WhaleGirlPet\3d\assets\models\whale_girl_b1_maid_v107_goldtrim.vrm"
DST = r"F:\WhaleGirlPet\3d\assets\models\whale_girl_b1_maid_v108_cuffscallop.vrm"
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

mi = 6; node = [n for n in j["nodes"] if n.get("mesh") == mi][0]; tr = np.array(node.get("translation", [0, 0, 0]), float)
pr3 = j["meshes"][mi]["primitives"][3]; at3 = pr3["attributes"]
P = acc(at3["POSITION"]).astype(float) + tr; N = acc(at3["NORMAL"]); U = acc(at3["TEXCOORD_0"]); Jt = acc(at3["JOINTS_0"]); W = acc(at3["WEIGHTS_0"])
I = acc(pr3["indices"]).ravel().reshape(-1, 3).astype(int)
print("prim3 before:", len(P), "v", len(I), "tri")
cuff = (Jt[:, 0] == 50) | (Jt[:, 0] == 69)
print("old cuff verts:", int(cuff.sum()))
keep = ~cuff; remap = -np.ones(len(P), int); remap[keep] = np.arange(int(keep.sum()))
tkeep = keep[I].all(1); I_new = remap[I[tkeep]].ravel()
print("kept tris:", int(tkeep.sum()), "dropped:", int((~tkeep).sum()))

# wrist frame from prim0 sleeve opening ring (same as v101)
pr0 = j["meshes"][mi]["primitives"][0]; P0 = acc(pr0["attributes"]["POSITION"]).astype(float) + tr; W0 = acc(pr0["attributes"]["WEIGHTS_0"])
r0 = (P0[:, 0] > 0.44) & (P0[:, 1] > 1.2) & (P0[:, 1] < 1.4) & (W0[:, 0] > 0.8)
C0 = P0[r0].mean(0); d = np.array([0.958, 0.159, -0.240]); d /= np.linalg.norm(d)
up = np.array([0.0, 1.0, 0.0]); u = np.cross(up, d); u /= np.linalg.norm(u); v = np.cross(d, u)
print("wrist center", C0.round(4), "ring verts", int(r0.sum()))

# (l, radius, radial_wave, axial_wave) ; 32 seg, 6 lobes -> smooth round scallops
RINGS_IN = [(-0.014, 0.026, 0.000, 0.000), (-0.002, 0.028, 0.000, 0.000), (0.010, 0.031, 0.0025, 0.0015),
            (0.022, 0.037, 0.0055, 0.0035), (0.034, 0.044, 0.0085, 0.0055), (0.046, 0.050, 0.0105, 0.0070)]
RINGS_OUT = [(-0.004, 0.027, 0.000, 0.000), (0.008, 0.030, 0.000, 0.000), (0.022, 0.034, 0.0025, 0.0015),
             (0.038, 0.041, 0.0065, 0.0040), (0.052, 0.050, 0.0105, 0.0065), (0.063, 0.056, 0.0130, 0.0085)]

def build_cuff(C, joint_id, mirror=False):
    if mirror:
        C = C * np.array([-1.0, 1.0, 1.0]); dd = d * np.array([-1.0, 1.0, 1.0]); uu = u * np.array([-1.0, 1.0, 1.0]); vv = v * np.array([-1.0, 1.0, 1.0])
    else:
        dd, uu, vv = d, u, v
    nseg = 32; lobes = 6
    layers = [(RINGS_IN, 0.0), (RINGS_OUT, np.pi / 3)]
    Pw = []; Nw = []; tris = []; base = 0
    for rr, phase in layers:
        R = len(rr); G = np.zeros((R, nseg, 3)); Nn = np.zeros((R, nseg, 3))
        for ri, (l, rad, rw, aw) in enumerate(rr):
            for si in range(nseg):
                th = 2 * np.pi * si / nseg; w = np.cos(lobes * th + phase)
                r = rad + rw * w; ll = l + aw * w
                G[ri, si] = C + dd * ll + (uu * np.cos(th) + vv * np.sin(th)) * r
        for ri in range(R):
            for si in range(nseg):
                dl = G[min(ri + 1, R - 1), si] - G[max(ri - 1, 0), si]
                dt = G[ri, (si + 1) % nseg] - G[ri, (si - 1) % nseg]
                n = np.cross(dt, dl); ln = np.linalg.norm(n)
                n = n / ln if ln >= 1e-12 else np.array([0.0, 0.0, 1.0])
                rel = G[ri, si] - C; radial = rel - dd * np.dot(rel, dd)
                if np.dot(n, radial) < 0: n = -n
                Nn[ri, si] = n
        for ri in range(R - 1):
            for si in range(nseg):
                a = base + ri * nseg + si; b_ = base + ri * nseg + (si + 1) % nseg
                c = base + (ri + 1) * nseg + (si + 1) % nseg; dd2 = base + (ri + 1) * nseg + si
                tris += [a, b_, c, a, c, dd2]
        Pw.append(G.reshape(-1, 3)); Nw.append(Nn.reshape(-1, 3)); base += R * nseg
    Pw = np.concatenate(Pw); Nw = np.concatenate(Nw)
    Jz = np.zeros((len(Pw), 4), "<u1"); Jz[:, 0] = joint_id
    Wz = np.tile(np.array([[1, 0, 0, 0]], "<f4"), (len(Pw), 1))
    return Pw, Nw, np.array(tris, "<u2"), Jz, Wz

Pa, Na, Ia, Ja, Wa = build_cuff(C0, 50, False); Pb, Nb, Ib, Jb, Wb = build_cuff(C0, 69, True)
Pc = np.concatenate([Pa, Pb]); Nc = np.concatenate([Na, Nb]); Ic = np.concatenate([Ia, Ib + len(Pa)])
Jc = np.concatenate([Ja, Jb]); Wc = np.concatenate([Wa, Wb])
Uc = np.tile(np.array([[0.21875, 0.5]], "<f4"), (len(Pc), 1))
print("new cuff verts", len(Pc), "tris", len(Ic) // 3, "x %.3f..%.3f y %.3f..%.3f z %.3f..%.3f" % (Pc[:, 0].min(), Pc[:, 0].max(), Pc[:, 1].min(), Pc[:, 1].max(), Pc[:, 2].min(), Pc[:, 2].max()))

bk = int(keep.sum())
Pv = np.concatenate([P[keep], Pc]).astype("<f4"); Nv = np.concatenate([N[keep], Nc]).astype("<f4")
Uv = np.concatenate([U[keep], Uc]).astype("<f4"); Jv = np.concatenate([Jt[keep], Jc]).astype("<u1"); Wv = np.concatenate([W[keep], Wc]).astype("<f4")
Iv = np.concatenate([I_new, Ic.astype("<u2") + bk]).astype("<u2")
at3["POSITION"] = add_acc((Pv - tr).astype("<f4"), 5126, "VEC3", True)
at3["NORMAL"] = add_acc(Nv.astype("<f4"), 5126, "VEC3")
at3["TEXCOORD_0"] = add_acc(Uv.astype("<f4"), 5126, "VEC2")
at3["JOINTS_0"] = add_acc(Jv, 5121, "VEC4")
at3["WEIGHTS_0"] = add_acc(Wv.astype("<f4"), 5126, "VEC4")
pr3["indices"] = add_acc(Iv.ravel(), 5123, "SCALAR")
print("prim3 after:", len(Pv), "v", len(Iv) // 3, "tri (base", bk, "+ cuff", len(Pc), ") max idx", int(Iv.max()))
assert Iv.max() < 65535

j["buffers"][0]["byteLength"] = len(bn)
js = json.dumps(j, separators=(",", ":"), ensure_ascii=False).encode("utf-8"); js += b" " * ((4 - len(js) % 4) % 4)
tot = 12 + 8 + len(js) + 8 + len(bn)
open(DST, "wb").write(struct.pack("<4sII", b"glTF", 2, tot) + struct.pack("<I4s", len(js), b"JSON") + js + struct.pack("<I4s", len(bn), b"BIN\x00") + bytes(bn))
print("wrote", DST)