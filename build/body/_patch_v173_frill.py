# -*- coding: utf-8 -*-
"""v173 frill: 给 ApronFrill (mesh13, 1152v) 从裙摆转移蒙皮权重, 让白色荷叶边裙摆跟裙骨/SpringBone 摆动.

v172 实测: mesh13 全部 1152 顶点只绑 J_Bip_C_Hips (权重 1) -> 整片白色裙摆刚性跟胯,
走路时上方的褶边 (mesh6 p3, 已绑 J_Sec_*_Skirt* 骨) 在摆、下面这片白裙摆不动, 且与裙摆弹簧骨脱节.
本版: 参考点云 = mesh6 p0 + p3 中「裙骨网格权重合计 > 0.3」的顶点 (957 + 480 中的子集),
对 mesh13 每个顶点取最近 4 个参考点做反距离加权平均 (k=4, 1/(d+1e-4)), 合并同关节 -> 取前 4 大 -> 归一化,
写回 mesh13 p0 的 JOINTS_0 / WEIGHTS_0 (就地覆写, 不改顶点/索引/UV).
"""
import json, struct
import numpy as np
from scipy.spatial import cKDTree

SRC = r"F:\WhaleGirlPet\3d\assets\models\whale_girl_b1_maid_v172_skin.vrm"
DST = r"F:\WhaleGirlPet\3d\assets\models\whale_girl_b1_maid_v173_frill.vrm"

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
SK = set(list(range(87, 96)) + list(range(100, 109)))   # J_Sec_{L,R}_Skirt{Front,Side,Back}_01 + _end_01 + _end_01_end

# ---- reference cloud: skirt-weighted verts from mesh6 p0 / p3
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
    print(f'ref mesh6 p{pi}: skirt-weighted verts {int(sel.sum())}')
refP = np.vstack(refP); refJ = np.vstack(refJ); refW = np.vstack(refW)
tree = cKDTree(refP)

# ---- target: mesh13 p0
pr13 = j['meshes'][13]['primitives'][0]
PT = acc(pr13['attributes']['POSITION']).astype(np.float64)
d, idx = tree.query(PT, k=4)
print('kNN dist: max %.3f mean %.3f' % (d[:, 0].max(), d[:, 0].mean()))

newJ = np.zeros((len(PT), 4), dtype=np.int32)
newW = np.zeros((len(PT), 4), dtype=np.float64)
for i in range(len(PT)):
    acc_w = {}
    for k in range(4):
        w = 1.0 / (d[i, k] + 1e-4)
        rj, rw = refJ[idx[i, k]], refW[idx[i, k]]
        for a_, b_ in zip(rj, rw):
            if b_ > 1e-4:
                acc_w[int(a_)] = acc_w.get(int(a_), 0.0) + w * b_
    top = sorted(acc_w.items(), key=lambda kv: -kv[1])[:4]
    s = sum(v for _, v in top)
    for k, (ji, v) in enumerate(top):
        newJ[i, k] = ji; newW[i, k] = v / s
    # pad
    for k in range(len(top), 4):
        newJ[i, k] = 0; newW[i, k] = 0.0

# ---- write back in place
a, o = acc_off(pr13['attributes']['JOINTS_0']); assert a['componentType'] == 5121 and a['type'] == 'VEC4' and a['count'] == len(PT)
bn[o:o + newJ.size] = newJ.astype(np.uint8).tobytes()
a, o = acc_off(pr13['attributes']['WEIGHTS_0']); assert a['componentType'] == 5126 and a['type'] == 'VEC4' and a['count'] == len(PT)
bn[o:o + newW.size*4] = newW.astype('<f4').tobytes()

js2 = json.dumps(j, separators=(',', ':'), ensure_ascii=False).encode('utf-8')
js2 += b' ' * ((4 - len(js2) % 4) % 4)
bn2 = bytes(bn) + b'\x00' * ((4 - len(bn) % 4) % 4)
tot = 12 + 8 + len(js2) + 8 + len(bn2)
out = struct.pack('<4sII', b'glTF', 2, tot) + struct.pack('<I4s', len(js2), b'JSON') + js2 + struct.pack('<I4s', len(bn2), b'BIN\x00') + bn2
open(DST, 'wb').write(out)

# ---- report
from collections import Counter
c = Counter()
for i in range(len(PT)):
    for k in range(4):
        if newW[i, k] > 0.01:
            c[int(newJ[i, k])] += newW[i, k]
print('joint usage (sum weights):', {names[jn[k]]: round(float(v), 1) for k, v in c.most_common()})
print('weights sum range', newW.sum(1).min(), newW.sum(1).max())
print('wrote', DST, len(out), 'bytes')