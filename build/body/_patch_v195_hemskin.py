# -*- coding: utf-8 -*-
"""v195 hemskin: 围裙下摆白带 m6 p7（1308v/1690tri，全 joint 0 随根骨不动 → 遗留⑫）改为跟随裙摆骨。
做法：p1 荷叶下摆 + p7 白带 双层联合平滑权重场：
  1) 节点 = p1(y<0.90 的下摆区) + p7；边 = 各自网格边 + p7 每个顶点到最近 2 个 p1 顶点的跨层边；
  2) 初值：p1 用原权重，p7 拷最近 p1 顶点权重；
  3) 联合 Laplacian 平滑 15 轮（0.5 自 + 0.5 邻均）→ 两层的权重场收敛到同一平滑场，位移一致不再相对滑动；
  4) 剪枝 top4、归一化；写回 p7 全部行 + p1 下摆区被改动的行。
只改 p1/p7 的 JOINTS_0 / WEIGHTS_0 accessor，不动位置/拓扑。"""
import json, struct
from collections import defaultdict
import numpy as np

SRC = r"F:\WhaleGirlPet\3d\assets\models\whale_girl_b1_maid_v194_soletab.vrm"
DST = r"F:\WhaleGirlPet\3d\assets\models\whale_girl_b1_maid_v195_hemskin.vrm"
YN = 0.90
ITERS = 15

b = open(SRC, 'rb').read()
jl = struct.unpack_from('<I', b, 12)[0]
j = json.loads(b[20:20+jl])
B0 = b[20+jl+8:20+jl+8+struct.unpack_from('<I', b, 20+jl)[0]]
CT = {5126: '<f4', 5123: '<u2', 5121: 'u1', 5125: '<u4'}
NC = {'VEC3': 3, 'VEC2': 2, 'SCALAR': 1, 'VEC4': 4}


def acc(ai):
    a = j['accessors'][ai]; bv = j['bufferViews'][a['bufferView']]
    o = bv.get('byteOffset', 0) + a.get('byteOffset', 0)
    return np.frombuffer(B0, dtype=CT[a['componentType']], count=a['count'] * NC[a['type']], offset=o).reshape(a['count'], -1)


m6 = j['meshes'][6]['primitives']
p7 = m6[7]; p1 = m6[1]
P7 = acc(p7['attributes']['POSITION']).astype(np.float64)
T7 = acc(p7['indices']).ravel().reshape(-1, 3).astype(np.int64)
P1 = acc(p1['attributes']['POSITION']).astype(np.float64)
J1 = acc(p1['attributes']['JOINTS_0']).astype(np.int64)
W1 = acc(p1['attributes']['WEIGHTS_0']).astype(np.float64)
T1 = acc(p1['indices']).ravel().reshape(-1, 3).astype(np.int64)
n7 = len(P7); n1 = len(P1)

sel = np.where(P1[:, 1] < YN)[0]
S1 = P1[sel]
ns = len(sel); N = ns + n7
print('p1 total %d, p1 hem-zone %d, p7 %d, nodes %d' % (n1, ns, n7, N))

W = np.zeros((N, 188), np.float64)
for k, gi in enumerate(sel):
    for c in range(4):
        if W1[gi, c] > 0:
            W[gi_idx := k, J1[gi, c]] += W1[gi, c]
for i in range(n7):
    d2 = ((S1 - P7[i]) ** 2).sum(1); k = int(np.argmin(d2))
    for c in range(4):
        if W1[sel[k], c] > 0:
            W[ns + i, J1[sel[k], c]] += W1[sel[k], c]
W /= W.sum(1, keepdims=True)

adj = [set() for _ in range(N)]
idx1 = {int(g): k for k, g in enumerate(sel)}
for a_, b_, c_ in T1:
    a_, b_, c_ = idx1.get(int(a_)), idx1.get(int(b_)), idx1.get(int(c_))
    if a_ is not None and b_ is not None and c_ is not None:
        adj[a_].update((b_, c_)); adj[b_].update((a_, c_)); adj[c_].update((a_, b_))
for a_, b_, c_ in T7:
    a_, b_, c_ = ns + a_, ns + b_, ns + c_
    adj[a_].update((b_, c_)); adj[b_].update((a_, c_)); adj[c_].update((a_, b_))
for i in range(n7):
    d2 = ((S1 - P7[i]) ** 2).sum(1); kk = np.argsort(d2)[:2]
    for k in kk:
        adj[ns + i].add(int(k)); adj[int(k)].add(ns + i)
deg = np.array([len(s) for s in adj]); assert deg.min() > 0
nbr_l = [np.array(sorted(s)) for s in adj]

for it in range(ITERS):
    Wn = np.array([W[nbr_l[i]].mean(0) for i in range(N)])
    W = 0.5 * W + 0.5 * Wn
    W /= W.sum(1, keepdims=True)
print('joints used (>1% mean):', [(int(u), round(float(W[:, u].mean()), 3)) for u in np.where(W.max(0) > 0.01)[0]])

Jf = np.zeros((N, 4), np.uint8); Wf = np.zeros((N, 4), np.float32)
for i in range(N):
    w = W[i].copy(); w[w < 0.02] = 0
    top = np.argsort(-w)[:4]; ww = w[top]; ww /= ww.sum()
    Jf[i] = top.astype(np.uint8); Wf[i] = ww
print('root(0) mean weight: p1hem %.3f p7 %.3f' % (Wf[:ns, 0][Jf[:ns, 0] == 0].mean() if (Jf[:ns, 0] == 0).any() else 0, Wf[ns:, 0][Jf[ns:, 0] == 0].mean()))
print('p7 j0 dist:', sorted([(int(u), int(c)) for u, c in zip(*np.unique(Jf[ns:, 0], return_counts=True))], key=lambda t: -t[1]))

J1n = J1.astype(np.uint8).copy(); W1n = W1.astype(np.float32).copy()
J1n[sel] = Jf[:ns]; W1n[sel] = Wf[:ns]
J7n = Jf[ns:]; W7n = Wf[ns:]
chg = int((np.abs(W1n[sel].astype(np.float64) - np.array([[W1[g, c] for c in range(4)] for g in sel])).max(1) > 1e-4).sum())
print('p1 hem rows changed:', chg, '/', ns, ' wsum', float(W1n.sum(1).min()), float(W7n.sum(1).min()), float(W7n.sum(1).max()))

bn = bytearray(B0)


def add_acc(arr, ctype, atype):
    global bn
    if len(bn) % 4:
        bn = bn + b'\x00' * (4 - len(bn) % 4)
    off = len(bn); raw = np.ascontiguousarray(arr).astype(CT[ctype]).tobytes(); bn = bn + raw
    j['bufferViews'].append({'buffer': 0, 'byteOffset': off, 'byteLength': len(raw)})
    a = {'bufferView': len(j['bufferViews']) - 1, 'componentType': ctype, 'count': len(arr), 'type': atype}
    j['accessors'].append(a)
    return len(j['accessors']) - 1


p7['attributes']['JOINTS_0'] = add_acc(J7n, 5121, 'VEC4')
p7['attributes']['WEIGHTS_0'] = add_acc(W7n, 5126, 'VEC4')
p1['attributes']['JOINTS_0'] = add_acc(J1n, 5121, 'VEC4')
p1['attributes']['WEIGHTS_0'] = add_acc(W1n, 5126, 'VEC4')
js2 = json.dumps(j, separators=(',', ':')).encode('utf-8'); js2 += b' ' * ((4 - len(js2) % 4) % 4)
bn2 = bytes(bn); bn2 += b'\x00' * ((4 - len(bn2) % 4) % 4)
tot = 12 + 8 + len(js2) + 8 + len(bn2)
open(DST, 'wb').write(struct.pack('<4sII', b'glTF', 2, tot) + struct.pack('<I4s', len(js2), b'JSON') + js2 + struct.pack('<I4s', len(bn2), b'BIN\x00') + bn2)
print('wrote', DST)