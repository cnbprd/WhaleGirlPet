# -*- coding: utf-8 -*-
"""v174 apron: 围裙面板 (mesh6 p1) 下半段按高度渐进改绑裙骨, 承接 v173 frill 的裙摆摆动.

v173 实测: mesh6 p1 (1574v, x -0.172..0.191, y 0.773..1.288) 在 y<1.07 全部 100% J_Bip_C_Hips,
是挂在腰上的白色围裙面板 (下摆 y≈0.773); v173 把下面那圈荷叶边 (mesh13) 改绑了 Skirt 骨链,
面板若仍刚性跟胯, walk 幅度大时会与已摆动的荷叶边/褶边 (mesh6 p3) 错层.
本版: 对 p1 中 y < Y_TOP 的顶点做渐进混合:
    t = smoothstep( clamp((Y_TOP - y)/(Y_TOP - Y_BOT), 0, 1) )
    w = (1-t)*w_orig + t*w_transfer
  w_transfer = 同 v173 的 kNN(k=4, 反距离加权) 从 mesh6 p0/p3 裙骨权重>0.3 的参考点云转移.
  y >= Y_TOP 不动 (腰以上 Hips/Spine/Chest 原样).
"""
import json, struct
import numpy as np
from scipy.spatial import cKDTree

SRC = r"F:\WhaleGirlPet\3d\assets\models\whale_girl_b1_maid_v173_frill.vrm"
DST = r"F:\WhaleGirlPet\3d\assets\models\whale_girl_b1_maid_v174_apron.vrm"
Y_TOP, Y_BOT = 1.000, 0.800     # 过渡带: 1.00 以上不动, 0.80 以下 100% 转移
SK = set(list(range(87, 96)) + list(range(100, 109)))

b = open(SRC, 'rb').read()
jl = struct.unpack_from('<I', b, 12)[0]
j = json.loads(b[20:20+jl])
bl = struct.unpack_from('<I', b, 20+jl)[0]
bn = bytearray(b[20+jl+8:20+jl+8+bl])
CT = {5126: '<f4', 5123: '<u2', 5121: 'u1', 5125: '<u4'}
NC = {'VEC3': 3, 'VEC2': 2, 'SCALAR': 1, 'VEC4': 4}


def acc_off(ai):
    a = j['accessors'][ai]; bv = j['bufferViews'][a['bufferView']]
    return a, bv.get('byteOffset', 0) + a.get('byteOffset', 0)


def acc(ai):
    a = j['accessors'][ai]; bv = j['bufferViews'][a['bufferView']]
    o = bv.get('byteOffset', 0) + a.get('byteOffset', 0)
    return np.frombuffer(bn, dtype=CT[a['componentType']], count=a['count']*NC[a['type']], offset=o).reshape(a['count'], -1)


names = [n.get('name') for n in j['nodes']]
jn = j['skins'][0]['joints']

# ---- reference cloud (same as v173)
refP, refJ, refW = [], [], []
for pi in (0, 3):
    pr = j['meshes'][6]['primitives'][pi]
    P = acc(pr['attributes']['POSITION']).astype(np.float64)
    J = acc(pr['attributes']['JOINTS_0']).astype(np.int32)
    W = acc(pr['attributes']['WEIGHTS_0']).astype(np.float64)
    sw = np.zeros(len(P))
    for r in range(4):
        m = np.isin(J[:, r], list(SK)); sw[m] += W[m, r]
    sel = sw > 0.30
    refP.append(P[sel]); refJ.append(J[sel]); refW.append(W[sel])
refP = np.vstack(refP); refJ = np.vstack(refJ); refW = np.vstack(refW)
tree = cKDTree(refP)

# ---- target: mesh6 p1
pr = j['meshes'][6]['primitives'][1]
PT = acc(pr['attributes']['POSITION']).astype(np.float64)
JT = acc(pr['attributes']['JOINTS_0']).astype(np.int32).copy()
WT = acc(pr['attributes']['WEIGHTS_0']).astype(np.float64).copy()
n = len(PT)
sel = np.where(PT[:, 1] < Y_TOP)[0]
d, idx = tree.query(PT[sel], k=4)
print('affected verts', len(sel), 'of', n, '| kNN dist max %.3f mean %.3f' % (d[:, 0].max(), d[:, 0].mean()))

newJ = JT.copy(); newW = WT.copy()
for ii, i in enumerate(sel):
    t = np.clip((Y_TOP - PT[i, 1]) / (Y_TOP - Y_BOT), 0.0, 1.0)
    t = t * t * (3 - 2 * t)
    # transfer weights
    acc_w = {}
    for k in range(4):
        wk = 1.0 / (d[ii, k] + 1e-4)
        for a_, b_ in zip(refJ[idx[ii, k]], refW[idx[ii, k]]):
            if b_ > 1e-4:
                acc_w[int(a_)] = acc_w.get(int(a_), 0.0) + wk * b_
    s = sum(acc_w.values()); acc_t = {k: v / s for k, v in acc_w.items()}
    # blend original + transfer
    blend = {}
    for a_, b_ in zip(JT[i], WT[i]):
        if b_ > 1e-6: blend[int(a_)] = blend.get(int(a_), 0.0) + (1 - t) * b_
    for k, v in acc_t.items():
        blend[k] = blend.get(k, 0.0) + t * v
    top = sorted(blend.items(), key=lambda kv: -kv[1])[:4]
    s2 = sum(v for _, v in top)
    newJ[i, :] = 0; newW[i, :] = 0
    for k, (ji, v) in enumerate(top):
        newJ[i, k] = ji; newW[i, k] = v / s2

a, o = acc_off(pr['attributes']['JOINTS_0']); assert a['componentType'] == 5121 and a['type'] == 'VEC4' and a['count'] == n
bn[o:o + newJ.size] = newJ.astype(np.uint8).tobytes()
a, o = acc_off(pr['attributes']['WEIGHTS_0']); assert a['componentType'] == 5126 and a['type'] == 'VEC4' and a['count'] == n
bn[o:o + newW.size*4] = newW.astype('<f4').tobytes()

js2 = json.dumps(j, separators=(',', ':'), ensure_ascii=False).encode('utf-8')
js2 += b' ' * ((4 - len(js2) % 4) % 4)
bn2 = bytes(bn) + b'\x00' * ((4 - len(bn) % 4) % 4)
tot = 12 + 8 + len(js2) + 8 + len(bn2)
out = struct.pack('<4sII', b'glTF', 2, tot) + struct.pack('<I4s', len(js2), b'JSON') + js2 + struct.pack('<I4s', len(bn2), b'BIN\x00') + bn2
open(DST, 'wb').write(out)

# ---- report per y band
from collections import Counter
for y0 in np.arange(0.77, 1.14, 0.06):
    m = (PT[:, 1] >= y0) & (PT[:, 1] < y0 + 0.06)
    if m.sum() == 0: continue
    c = Counter()
    for r in range(4):
        for k, w in zip(newJ[m, r], newW[m, r]):
            if w > 0.05: c[names[jn[int(k)]]] += float(w)
    print(f' y[{y0:.2f},{y0+0.06:.2f}) n={int(m.sum()):3d} ->', {k: round(v, 1) for k, v in c.most_common(5)})
print('weights sum range', newW.sum(1).min(), newW.sum(1).max())
print('wrote', DST, len(out), 'bytes')