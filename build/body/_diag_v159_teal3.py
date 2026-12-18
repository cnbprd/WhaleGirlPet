# -*- coding: utf-8 -*-
"""v159 probe3: Hair001 triangles around crown-back whose normals point inward (potential bright back-face patches)."""
import json, struct
import numpy as np
SRC = r"F:\WhaleGirlPet\3d\assets\models\whale_girl_b1_maid_v158_shoeclip.vrm"
b = open(SRC, "rb").read()
jl = struct.unpack_from("<I", b, 12)[0]
j = json.loads(b[20:20 + jl]); bo = 20 + jl + 8; bn = b[bo:]
CT = {5126: '<f4', 5123: '<u2', 5121: 'u1', 5125: '<u4'}; NC = {'VEC3': 3, 'VEC2': 2, 'SCALAR': 1, 'VEC4': 4}
def acc(ai):
    a = j['accessors'][ai]; bv = j['bufferViews'][a['bufferView']]
    n = NC[a['type']]; o = bv.get('byteOffset', 0) + a.get('byteOffset', 0)
    return np.frombuffer(bn, dtype=CT[a['componentType']], count=a['count'] * n, offset=o).reshape(a['count'], n)
pr = j['meshes'][5]['primitives'][0]
P = acc(pr['attributes']['POSITION']).astype(float); N = acc(pr['attributes']['NORMAL']).astype(float)
I = acc(pr['indices']).ravel().reshape(-1, 3).astype(int)
Z = P[:, 2]; Y = P[:, 1]
fac = (P[I] - 0.0)
fn = np.cross(P[I[:, 1]] - P[I[:, 0]], P[I[:, 2]] - P[I[:, 0]])
fn /= (np.linalg.norm(fn, axis=1, keepdims=True) + 1e-12)
cen = P[I].mean(1)
vn = N[I].mean(1); vn /= (np.linalg.norm(vn, axis=1, keepdims=True) + 1e-12)
inreg = (np.abs(cen[:, 0]) < 0.14) & (cen[:, 1] > 1.66) & (cen[:, 1] < 1.82) & (cen[:, 2] > -0.16) & (cen[:, 2] < -0.02)
match = (fn * vn).sum(1) < 0  # geometric winding opposite to vertex normal
print('tris total', len(I), 'in crown-back region', int(inreg.sum()), 'winding-vs-normal mismatch region', int((inreg & match).sum()), 'global mismatch', int(match.sum()))
# which direction do region tris face? compare toward head centre axis (0, y, -0.05)
ax = np.stack([cen[:, 0], np.zeros(len(cen)), cen[:, 2] + 0.05], 1)
ax /= (np.linalg.norm(ax, axis=1, keepdims=True) + 1e-12)
out_f = (fn * ax).sum(1); out_v = (vn * ax).sum(1)
print('region: fn outward>0:', int((inreg & (out_f > 0.2)).sum()), 'fn inward<-0.2:', int((inreg & (out_f < -0.2)).sum()))
print('region: vn outward>0.2:', int((inreg & (out_v > 0.2)).sum()), 'vn inward<-0.2:', int((inreg & (out_v < -0.2)).sum()))
# bright teal patch regions: inspect triangles whose centroid close to the patch (x ±0.06, y 1.70..1.76, z -0.10..-0.04) and fn inward
sel = inreg & (out_f < -0.1)
if sel.sum():
    c = cen[sel]
    print('inward-facing (by winding) tris:', int(sel.sum()), 'bbox', c.min(0).round(3), c.max(0).round(3))
    # their vertex normals outward?
    print('  of those, vertex-normal outward>0:', int((out_v[sel] > 0).sum()), ' area sum %.1f cm2' % (0.5 * np.linalg.norm(np.cross(P[I[sel, 1]] - P[I[sel, 0]], P[I[sel, 2]] - P[I[sel, 0]]), axis=1).sum() * 1e4))