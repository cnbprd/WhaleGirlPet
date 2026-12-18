# -*- coding: utf-8 -*-
"""v159 probe6: inspect HeaddressMesh prim1 (the source of the teal crown patches) — geometry, UVs, joints."""
import json, struct, io
import numpy as np
from PIL import Image
SRC = r"F:\WhaleGirlPet\3d\assets\models\whale_girl_b1_maid_v158_shoeclip.vrm"
b = open(SRC, "rb").read()
jl = struct.unpack_from("<I", b, 12)[0]
j = json.loads(b[20:20 + jl]); bo = 20 + jl + 8; bn = b[bo:]
CT = {5126: '<f4', 5123: '<u2', 5121: 'u1', 5125: '<u4'}; NC = {'VEC3': 3, 'VEC2': 2, 'SCALAR': 1, 'VEC4': 4}
def acc(ai):
    a = j['accessors'][ai]; bv = j['bufferViews'][a['bufferView']]
    n = NC[a['type']]; o = bv.get('byteOffset', 0) + a.get('byteOffset', 0)
    return np.frombuffer(bn, dtype=CT[a['componentType']], count=a['count'] * n, offset=o).reshape(a['count'], n)
pr = j['meshes'][7]['primitives'][1]; at = pr['attributes']
P = acc(at['POSITION']).astype(float); N = acc(at['NORMAL']).astype(float); U = acc(at['TEXCOORD_0']).astype(float)
J = acc(at['JOINTS_0']).astype(int); W = acc(at['WEIGHTS_0']).astype(float); I = acc(pr['indices']).ravel().reshape(-1, 3).astype(int)
print('HeaddressMesh p1 verts', len(P), 'tris', len(I), 'bbox', P.min(0).round(3), P.max(0).round(3))
print('uv x %.3f..%.3f y %.3f..%.3f' % (U[:, 0].min(), U[:, 0].max(), U[:, 1].min(), U[:, 1].max()))
print('joints', sorted(set(J[:, 0].tolist()))[:12], 'normals mean', N.mean(0).round(2), 'nz<0', int((N[:, 2] < 0).sum()))
# palette image pixels nearest the UV cluster centres
tex = j['textures'][j['materials'][6]['pbrMetallicRoughness']['baseColorTexture']['index']]; im = j['images'][tex['source']]; bv = j['bufferViews'][im['bufferView']]
raw = bn[bv.get('byteOffset', 0): bv.get('byteOffset', 0) + bv['byteLength']]
A = np.asarray(Image.open(io.BytesIO(raw)).convert('RGB')); H, Wd = A.shape[:2]; print('palette img', Wd, H)
px = np.clip((U[:, 0] % 1) * Wd, 0, Wd - 1).astype(int); py = np.clip((1 - (U[:, 1] % 1)) * H, 0, H - 1).astype(int)
cols = A[py, px]
uc, cnt = np.unique(np.round(U, 3), axis=0, return_counts=True)
print('unique uv clusters', len(uc))
for k in range(min(len(uc), 25)):
    i = np.argmin(np.abs(U - uc[k]).sum(1))
    print('  uv', uc[k], 'n', int(cnt[k]), 'rgb', A[int((1 - (uc[k][1] % 1)) * H) % H, int((uc[k][0] % 1) * Wd) % Wd].tolist(), 'pos', P[i].round(3))
# per-triangle centroid and average sampled colour
print('tri colour histogram:')
tc = cols[I].mean(1)
for c, n in zip(*np.unique(np.round(tc).astype(int), axis=0, return_counts=True)):
    print('  ', c.tolist(), int(n))
print('tri centroids bbox', P[I].reshape(-1, 3).min(0).round(3), P[I].reshape(-1, 3).max(0).round(3))