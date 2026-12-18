# -*- coding: utf-8 -*-
import json, struct
import numpy as np

for SRC, tag in ((r"F:\WhaleGirlPet\3d\assets\models\whale_girl_b1_maid_v151_collarbow.vrm", 'v151'), (r"F:\WhaleGirlPet\3d\assets\models\whale_girl_b1_maid_v152_cuff.vrm", 'v152')):
    b = open(SRC, "rb").read()
    jl = struct.unpack_from("<I", b, 12)[0]
    j = json.loads(b[20:20 + jl]); bo = 20 + jl + 8; bn = b[bo:]
    CT = {5126: '<f4', 5123: '<u2', 5121: 'u1', 5125: '<u4'}; NC = {'VEC3': 3, 'VEC2': 2, 'SCALAR': 1, 'VEC4': 4}
    def acc(ai):
        a = j['accessors'][ai]; bv = j['bufferViews'][a['bufferView']]
        n = NC[a['type']]; o = bv.get('byteOffset', 0) + a.get('byteOffset', 0)
        return np.frombuffer(bn, dtype=CT[a['componentType']], count=a['count'] * n, offset=o).reshape(a['count'], n)
    pr = j['meshes'][6]['primitives'][0]; at = pr['attributes']
    P = acc(at['POSITION']).astype(float); U = acc(at['TEXCOORD_0']); cells = np.round(U[:, 0] * 16 - 0.5).astype(int)
    print(tag, 'prim0 cell2 verts total', int((cells == 2).sum()), 'with |x|>0.28:', int(((cells == 2) & (np.abs(P[:, 0]) > 0.28)).sum()))
    g = P[(cells == 2)]
    print('  all cell2 bbox', g.min(0).round(3), g.max(0).round(3))
    for nm, k in (('left(-x) |x|>0.28 cell2', (cells == 2) & (P[:, 0] < -0.28)), ('right(+x) |x|>0.28 cell2', (cells == 2) & (P[:, 0] > 0.28))):
        q = P[k]
        if len(q):
            print('  %s n=%d bbox %s %s' % (nm, len(q), q.min(0).round(3), q.max(0).round(3)))
            for lo in np.arange(q[:, 1].min(), q[:, 1].max() + 1e-6, 0.04):
                kk = (q[:, 1] >= lo) & (q[:, 1] < lo + 0.04)
                if kk.sum(): print('     y[%.2f) n=%d x %.3f..%.3f z %.3f..%.3f' % (lo, kk.sum(), q[kk, 0].min(), q[kk, 0].max(), q[kk, 2].min(), q[kk, 2].max()))
    # other prims cell2 near arms?
    for pi in (1, 2, 3, 4, 5, 6, 7):
        p2 = j['meshes'][6]['primitives'][pi]; a2 = p2['attributes']
        Q = acc(a2['POSITION']).astype(float); Du = acc(a2['TEXCOORD_0']); c2 = np.round(Du[:, 0] * 16 - 0.5).astype(int)
        k = (c2 == 2) & (np.abs(Q[:, 0]) > 0.28) & (Q[:, 1] > 1.15) & (Q[:, 1] < 1.45)
        if k.sum(): print('  prim%d cell2 in arm zone: n=%d bbox %s %s' % (pi, k.sum(), Q[k].min(0).round(3), Q[k].max(0).round(3)))