# -*- coding: utf-8 -*-
"""v157 chest probe 2: apron prim1 profile by y, normals; mesh13 bbox; prim0 front vertices near chest."""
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
    P = acc(p['attributes']['POSITION']).astype(float); N = acc(p['attributes']['NORMAL']).astype(float)
    U = acc(p['attributes']['TEXCOORD_0']).astype(float); I = acc(p['indices']).ravel().astype(int)
    return P, N, U, I
for mi in (12, 13, 14, 9):
    m = j['meshes'][mi]
    for pi, p in enumerate(m['primitives']):
        P = acc(p['attributes']['POSITION']).astype(float)
        print(f"mesh{mi} {m['name']} p{pi} nv={len(P)} bbox=({P.min(0).round(3)} .. {P.max(0).round(3)})")
P, N, U, I = prim(6, 1)
print('--- apron prim1: y slices (front z>0.1)')
ys = P[:, 1]
for lo in np.arange(1.18, 1.32, 0.01):
    s = (ys >= lo) & (ys < lo + 0.01) & (P[:, 2] > 0.1)
    if s.sum():
        print(f" y {lo:.2f}-{lo+0.01:.2f} n={s.sum():4d} z {P[s,2].min():.3f}..{P[s,2].max():.3f} |n|mean={np.linalg.norm(N[s],axis=1).mean():.2f} nz mean={N[s,2].mean():+.2f} ny mean={N[s,1].mean():+.2f} x {P[s,0].min():.3f}..{P[s,0].max():.3f}")
print('--- apron prim1: nz sign by y band')
for lo in np.arange(0.78, 1.32, 0.04):
    s = (ys >= lo) & (ys < lo + 0.04) & (P[:, 2] > 0.1)
    if s.sum():
        nz = N[s, 2]
        print(f" y {lo:.2f}: n={s.sum():4d} nz<0: {(nz<0).sum():4d} zmin {P[s,2].min():.3f} zmax {P[s,2].max():.3f}")
print('--- bodice prim0 front chest verts by y (z>0.12)')
P0, N0, U0, I0 = prim(6, 0)
c = np.floor(U0[:, 0] * 16).astype(int)
for lo in np.arange(1.16, 1.40, 0.02):
    s = (P0[:, 1] >= lo) & (P0[:, 1] < lo + 0.02) & (P0[:, 2] > 0.12)
    if s.sum():
        print(f" y {lo:.2f}: n={s.sum():4d} zmax {P0[s,2].max():.3f} x {P0[s,0].min():.3f}..{P0[s,0].max():.3f} cells {sorted(set(c[s]))}")
print('--- prim7 profile (hem ruffle)')
P7, N7, U7, I7 = prim(6, 7)
print(' y', P7[:,1].min().round(3), P7[:,1].max().round(3), 'z', P7[:,2].min().round(3), P7[:,2].max().round(3))
print('--- collar bow mesh10 cells bbox')
P10, N10, U10, I10 = prim(10, 0)
c10 = np.floor(U10[:, 0] * 16).astype(int)
for cc in sorted(set(c10)):
    s = c10 == cc
    print(f" cell{cc} n={s.sum()} x {P10[s,0].min():.3f}..{P10[s,0].max():.3f} y {P10[s,1].min():.3f}..{P10[s,1].max():.3f} z {P10[s,2].min():.3f}..{P10[s,2].max():.3f}")
print(' mesh10 joints', list(j['meshes'][10]['primitives'][0]['attributes'].keys()))