# -*- coding: utf-8 -*-
"""v191 rufflethick: 肩部白色荷叶边（v184 铺在肩顶的单面片，m6 p0 内 x>0 104v/150tri、x<0 104v/150tri，uv cell3 (0.21875,0.5)，joint 3 100%）
由「无厚度单面片」改为「有厚度双面壳」：每个荷叶边复制一层下表面（沿顶点法向 −2.5mm、反绕序）+ 沿 56 条边界边补侧壁（每边 2tri）。
不动原顶点/原三角；只在 m6 p0 末尾追加：每侧 104v + 150+112 tri；两侧 +208v / +524tri。"""
import json, struct
from collections import Counter
import numpy as np

SRC = r"F:\WhaleGirlPet\3d\assets\models\whale_girl_b1_maid_v190_pack.vrm"
DST = r"F:\WhaleGirlPet\3d\assets\models\whale_girl_b1_maid_v191_rufflethick.vrm"
TH = 0.0025  # 厚度 2.5mm

b = open(SRC, 'rb').read()
jl = struct.unpack_from('<I', b, 12)[0]
j = json.loads(b[20:20+jl])
B0 = b[20+jl+8:20+jl+8+struct.unpack_from('<I', b, 20+jl)[0]]
CT = {5126: '<f4', 5123: '<u2', 5121: 'u1', 5125: '<u4'}
NC = {'VEC3': 3, 'VEC2': 2, 'SCALAR': 1, 'VEC4': 4}


def acc(ai):
    a = j['accessors'][ai]; bv = j['bufferViews'][a['bufferView']]
    o = bv.get('byteOffset', 0) + a.get('byteOffset', 0)
    return np.frombuffer(B0, dtype=CT[a['componentType']], count=a['count']*NC[a['type']], offset=o).reshape(a['count'], -1)


pr = j['meshes'][6]['primitives'][0]
P = acc(pr['attributes']['POSITION']).astype(np.float64).copy()
N = acc(pr['attributes']['NORMAL']).astype(np.float64).copy()
U = acc(pr['attributes']['TEXCOORD_0']).astype(np.float64).copy()
J0 = acc(pr['attributes']['JOINTS_0']).astype(np.uint8).copy()
W0 = acc(pr['attributes']['WEIGHTS_0']).astype(np.float64).copy()
T = acc(pr['indices']).ravel().reshape(-1, 3).astype(np.int64).copy()
n0 = len(P)
print('m6 p0 verts', n0, 'tris', len(T))

newP = []; newN = []; newU = []; newJ = []; newW = []
newT = []
rim_by_side = {}

for side in (1, -1):
    m = ((np.abs(U[:, 0] - 0.21875) < 1e-4) & (np.abs(U[:, 1] - 0.5) < 1e-3) &
         (P[:, 0]*side > 0.05) & (P[:, 0]*side < 0.19) & (P[:, 2] > -0.09) & (P[:, 2] < 0.12) &
         (P[:, 1] > 1.30) & (P[:, 1] < 1.50))
    inS = np.zeros(n0, bool); inS[m] = True
    tm = inS[T].all(1)
    tri_idx = np.nonzero(tm)[0]
    rv = np.unique(T[tri_idx])
    assert len(rv) == 104 and len(tri_idx) == 150, (len(rv), len(tri_idx))
    # 局部映射：旧全局顶点 → 新（下表面）顶点
    loc = {int(v): i for i, v in enumerate(rv)}
    base = n0 + sum(len(x) for x in newP)  # 已追加的顶点总数（newP 是分块列表，不能用 len）
    bot = np.array([base + loc[int(v)] for v in rv])
    Pv = P[rv]; Nv = N[rv]
    newP.append(Pv - Nv*TH)
    newN.append(-Nv)
    newU.append(U[rv].copy())
    newJ.append(J0[rv].copy())
    newW.append(W0[rv].copy())
    # 下表面：原三角反绕序
    for t in tri_idx:
        a, b2, c = T[t]
        newT.append((int(bot[loc[int(a)]]), int(bot[loc[int(c)]]), int(bot[loc[int(b2)]])))  # 反绕序 → 朝下
    # 边界：按原三角绕序取有向边
    E = Counter()
    for t in tri_idx:
        a, b2, c = T[t]
        for e in ((a, b2), (b2, c), (c, a)):
            E[tuple(sorted((int(e[0]), int(e[1]))))] += 1
    bd = {e for e, cnt in E.items() if cnt == 1}
    assert len(bd) == 56
    # 记录有向边（按三角绕序）
    ded = []
    for t in tri_idx:
        a, b2, c = T[t]
        for (x, y) in ((a, b2), (b2, c), (c, a)):
            if tuple(sorted((int(x), int(y)))) in bd:
                ded.append((int(x), int(y)))
    assert len(ded) == 56
    rim_by_side[side] = []
    for (a, b2) in ded:
        A = int(a); B = int(b2)
        A2 = int(bot[loc[A]]); B2 = int(bot[loc[B]])
        # 侧壁：外法向 = (a'−a)×(b'−b) 方向（见台账 205 推导）
        rim_by_side[side].append(len(newT)); newT.append((A, A2, B2))
        rim_by_side[side].append(len(newT)); newT.append((A, B2, B))
    print('side', side, 'rv', len(rv), 'tris', len(tri_idx), 'rim edges', len(ded), 'new tris', len(tri_idx)+2*len(ded),
          'x %.3f..%.3f y %.3f..%.3f z %.3f..%.3f' % (Pv[:, 0].min(), Pv[:, 0].max(), Pv[:, 1].min(), Pv[:, 1].max(), Pv[:, 2].min(), Pv[:, 2].max()))

newP = np.concatenate(newP, 0); newN = np.concatenate(newN, 0); newU = np.concatenate(newU, 0)
newJ = np.concatenate(newJ, 0); newW = np.concatenate(newW, 0); newT = np.array(newT, np.int64)
print('appended verts', len(newP), 'tris', len(newT))

# 侧壁法向自检：侧壁三角面法向的水平分量应与「三角中点 − 该侧荷叶边形心」同向（朝外）
Va = np.concatenate([P, newP], 0)
for side in (1, -1):
    rt = newT[rim_by_side[side]]
    f = np.cross(Va[rt[:, 1]]-Va[rt[:, 0]], Va[rt[:, 2]]-Va[rt[:, 0]])
    mid = (Va[rt[:, 0]]+Va[rt[:, 1]]+Va[rt[:, 2]])/3.0
    m = ((np.abs(U[:, 0] - 0.21875) < 1e-4) & (np.abs(U[:, 1] - 0.5) < 1e-3) &
         (P[:, 0]*side > 0.05) & (P[:, 0]*side < 0.19) & (P[:, 2] > -0.09) & (P[:, 2] < 0.12) &
         (P[:, 1] > 1.30) & (P[:, 1] < 1.50))
    inS = np.zeros(n0, bool); inS[m] = True
    cen = P[np.unique(T[inS[T].all(1)])].mean(0)
    h = np.stack([f[:, 0], np.zeros(len(f)), f[:, 2]], 1)
    hz = mid - cen; hz[:, 1] = 0
    hn = np.linalg.norm(h, axis=1); zn = np.linalg.norm(hz, axis=1)
    ok = (hn > 1e-12) & (zn > 1e-12)
    dots = (h[ok]/hn[ok, None] * hz[ok]/zn[ok, None]).sum(1)
    print('  side', side, 'rim tris', len(rt), 'outward frac %.3f' % float((dots > 0).mean()), 'mean dot %.3f' % dots.mean())

allP = np.concatenate([P, newP], 0)
allN = np.concatenate([N, newN], 0)
allU = np.concatenate([U, newU], 0)
allJ = np.concatenate([J0, newJ], 0)
allW = np.concatenate([W0, newW], 0)
newI = np.concatenate([T.ravel(), newT.ravel()]).astype(np.uint16)
print('final m6 p0 verts', len(allP), 'tris', len(newI)//3, 'maxidx', newI.max())
assert newI.max() < len(allP) and len(allP) < 65536

bn = bytearray(B0)


def add_acc(arr, ctype, atype, minmax=False):
    global bn
    if len(bn) % 4:
        bn = bn + b'\x00'*(4-len(bn) % 4)
    off = len(bn); raw = np.ascontiguousarray(arr).astype(CT[ctype]).tobytes(); bn = bn + raw
    j['bufferViews'].append({'buffer': 0, 'byteOffset': off, 'byteLength': len(raw)})
    a = {'bufferView': len(j['bufferViews'])-1, 'componentType': ctype, 'count': len(arr), 'type': atype}
    if minmax:
        a['min'] = [float(x) for x in arr.min(0)]; a['max'] = [float(x) for x in arr.max(0)]
    j['accessors'].append(a)
    return len(j['accessors'])-1


pr['attributes']['POSITION'] = add_acc(allP, 5126, 'VEC3', True)
pr['attributes']['NORMAL'] = add_acc(allN, 5126, 'VEC3')
pr['attributes']['TEXCOORD_0'] = add_acc(allU, 5126, 'VEC2')
pr['attributes']['JOINTS_0'] = add_acc(allJ, 5121, 'VEC4')
pr['attributes']['WEIGHTS_0'] = add_acc(allW, 5126, 'VEC4')
pr['indices'] = add_acc(newI, 5123, 'SCALAR')

js2 = json.dumps(j, separators=(',', ':')).encode('utf-8'); js2 += b' '*((4-len(js2) % 4) % 4)
bn2 = bytes(bn); bn2 += b'\x00'*((4-len(bn2) % 4) % 4)
tot = 12+8+len(js2)+8+len(bn2)
out_bytes = struct.pack('<4sII', b'glTF', 2, tot)+struct.pack('<I4s', len(js2), b'JSON')+js2+struct.pack('<I4s', len(bn2), b'BIN\x00')+bn2
open(DST, 'wb').write(out_bytes)
print('wrote', DST, len(out_bytes))