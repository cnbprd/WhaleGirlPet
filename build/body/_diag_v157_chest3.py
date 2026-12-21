# -*- coding: utf-8 -*-
"""v157 probe3: connected components of CollarBowMesh (mesh10) and gold prim2 upper clusters; apron flipped band stats."""
import json, struct, sys
import numpy as np
SRC = sys.argv[1] if len(sys.argv) > 1 else r"F:\WhaleGirlPet\3d\assets\models\whale_girl_b1_maid_v156_cuffslim.vrm"
b = open(SRC, "rb").read()
jl = struct.unpack_from("<I", b, 12)[0]
j = json.loads(b[20:20 + jl]); bo = 20 + jl + 8; bn = b[bo:]
CT = {5126: '<f4', 5123: '<u2', 5121: 'u1', 5125: '<u4'}; NC = {'VEC3': 3, 'VEC2': 2, 'SCALAR': 1, 'VEC4': 4}
def acc(ai):
    a = j['accessors'][ai]; bv = j['bufferViews'][a['bufferView']]
    n = NC[a['type']]; o = bv.get('byteOffset', 0) + a.get('byteOffset', 0)
    return np.frombuffer(bn, dtype=CT[a['componentType']], count=a['count'] * n, offset=o).reshape(a['count'], n)
def prim(mi, pi):
    p = j['meshes'][mi]['primitives'][pi]
    return {k: acc(v) for k, v in p['attributes'].items()}, acc(p['indices']).ravel().astype(int)
def comps(P, I):
    par = list(range(len(P)))
    def f(x):
        while par[x] != x:
            par[x] = par[par[x]]; x = par[x]
        return x
    for t in I.reshape(-1, 3):
        a, b_, c = f(int(t[0])), f(int(t[1])), f(int(t[2]))
        par[b_] = a; par[c] = a
    lab = np.array([f(i) for i in range(len(P))])
    return lab
A, I = prim(10, 0)
P = A['POSITION'].astype(float); N = A['NORMAL'].astype(float); U = A['TEXCOORD_0'].astype(float)
cell = np.floor(U[:, 0] * 16).astype(int)
lab = comps(P, I)
print('mesh10 comps:')
for l in sorted(set(lab)):
    s = lab == l
    print(f"  n={s.sum():3d} cells={sorted(set(cell[s].tolist()))} x {P[s,0].min():+.3f}..{P[s,0].max():+.3f} y {P[s,1].min():.3f}..{P[s,1].max():.3f} z {P[s,2].min():.3f}..{P[s,2].max():.3f} nz_mean={N[s,2].mean():+.2f}")
A, I = prim(6, 2)
P = A['POSITION'].astype(float); U = A['TEXCOORD_0'].astype(float)
s = P[:, 1] > 1.15
print('prim2 gold verts y>1.15:', s.sum())
if s.sum():
    lab = comps(P, I)
    for l in sorted(set(lab.tolist())):
        ss = (lab == l) & (P[:, 1] > 1.15)
        if ss.sum() >= 3:
            print(f"  n={ss.sum():3d} x {P[ss,0].min():+.3f}..{P[ss,0].max():+.3f} y {P[ss,1].min():.3f}..{P[ss,1].max():.3f} z {P[ss,2].min():.3f}..{P[ss,2].max():.3f}")
A, I = prim(6, 1)
P = A['POSITION'].astype(float); N = A['NORMAL'].astype(float); U = A['TEXCOORD_0'].astype(float)
T = P[I.reshape(-1, 3)]; nz = N[I.reshape(-1, 3)][:, :, 2].mean(1)
bad = nz < 0
print('apron prim1 tris', len(T), 'flipped-normal tris', int(bad.sum()), 'bbox', T[bad].reshape(-1, 3).min(0).round(3), T[bad].reshape(-1, 3).max(0).round(3))
# tris using any flipped vertex
vf = N[:, 2] < 0
print('verts with nz<0:', int(vf.sum()), 'tris touching them:', int(vf[I.reshape(-1,3)].any(1).sum()))
allv = vf[I.reshape(-1, 3)].all(1)
print('tris all-3 flipped:', int(allv.sum()), 'bbox', T[allv].reshape(-1,3).min(0).round(3), T[allv].reshape(-1,3).max(0).round(3))