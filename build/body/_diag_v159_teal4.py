# -*- coding: utf-8 -*-
"""v159 probe4: rasterize HairBack UV usage — crown-back tris vs other tris, check UV overlap before texture darkening."""
import json, struct
import numpy as np
from PIL import Image, ImageDraw
SRC = r"F:\WhaleGirlPet\3d\assets\models\whale_girl_b1_maid_v158_shoeclip.vrm"
b = open(SRC, "rb").read()
jl = struct.unpack_from("<I", b, 12)[0]
j = json.loads(b[20:20 + jl]); bo = 20 + jl + 8; bn = b[bo:]
CT = {5126: '<f4', 5123: '<u2', 5121: 'u1', 5125: '<u4'}; NC = {'VEC3': 3, 'VEC2': 2, 'SCALAR': 1, 'VEC4': 4}
def acc(ai):
    a = j['accessors'][ai]; bv = j['bufferViews'][a['bufferView']]
    n = NC[a['type']]; o = bv.get('byteOffset', 0) + a.get('byteOffset', 0)
    return np.frombuffer(bn, dtype=CT[a['componentType']], count=a['count'] * n, offset=o).reshape(a['count'], n)
pr = j['meshes'][0]['primitives'][1]
P = acc(pr['attributes']['POSITION']).astype(float); U = acc(pr['attributes']['TEXCOORD_0']).astype(float)
I = acc(pr['indices']).ravel().reshape(-1, 3).astype(int)
W = H = 1024
def mask_of(sel):
    m = Image.new('L', (W, H), 0); d = ImageDraw.Draw(m)
    for t in I[sel]:
        pts = [(float(U[i, 0]) * W, (1 - float(U[i, 1])) * H) for i in t]
        d.polygon(pts, fill=255)
    return np.asarray(m) > 0
cy = P[I][:, :, 1]; cz = P[I][:, :, 2]; cx = P[I][:, :, 0]
crown = (cy.min(1) > 1.655) & (cz.max(1) < -0.005)
Mc = mask_of(crown); Mo = mask_of(~crown)
print('tris', len(I), 'crown tris', int(crown.sum()), 'crown uv px', int(Mc.sum()), 'other uv px', int(Mo.sum()), 'overlap px', int((Mc & Mo).sum()), 'ratio %.3f' % ((Mc & Mo).sum() / max(1, Mc.sum())))
print('tris with any non-crown vert but mostly crown? mixed tris', int(((cy.min(0) > 0) & True).sum()) if False else '')
# tri classification detail
ys = P[I][:, :, 1]
anyc = (ys.min(1) <= 1.655) & (ys.max(1) > 1.62)
print('tris straddling y1.655:', int(anyc.sum()))