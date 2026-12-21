# -*- coding: utf-8 -*-
"""v159 probe2: sample texture colours for Hair001 / HairBack verts in the crown-back region; report teal-ish hits."""
import json, struct, sys, io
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
def img(tex_idx):
    t = j['textures'][tex_idx]; im = j['images'][t['source']]
    bv = j['bufferViews'][im['bufferView']]
    raw = bn[bv.get('byteOffset', 0): bv.get('byteOffset', 0) + bv['byteLength']]
    return Image.open(io.BytesIO(raw)).convert('RGB')
for mi, pi, label in [(5, 0, 'Hair001'), (0, 1, 'HairBack')]:
    pr = j['meshes'][mi]['primitives'][pi]
    P = acc(pr['attributes']['POSITION']).astype(float); U = acc(pr['attributes']['TEXCOORD_0']).astype(float)
    N = acc(pr['attributes']['NORMAL']).astype(float)
    mat = j['materials'][pr['material']]
    I = img(mat['pbrMetallicRoughness']['baseColorTexture']['index']); W, H = I.size; A = np.asarray(I)
    s = (np.abs(P[:, 0]) < 0.12) & (P[:, 1] > 1.70) & (P[:, 1] < 1.80) & (P[:, 2] > -0.16) & (P[:, 2] < -0.03)
    u = np.clip((U[s, 0] % 1.0) * W, 0, W - 1).astype(int); v = np.clip((U[s, 1] % 1.0) * H, 0, H - 1).astype(int)
    cols = A[v, u]
    teal = (cols[:, 1].astype(int) > cols[:, 0].astype(int) + 30) & (cols[:, 2].astype(int) > cols[:, 0].astype(int) + 40)
    print(label, 'img', I.size, 'verts in region', int(s.sum()), 'teal tex samples', int(teal.sum()))
    if s.sum():
        print('  mean tex colour', cols.mean(0).round(0), 'nz mean %.2f' % N[s, 2].mean(), 'ny mean %.2f' % N[s, 1].mean(), 'z range %.3f..%.3f' % (P[s, 2].min(), P[s, 2].max()))
        if teal.sum():
            print('  teal sample colours', cols[teal][:5].tolist(), 'at pos', P[s][teal][:3].round(3).tolist())