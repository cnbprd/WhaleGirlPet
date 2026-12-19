# -*- coding: utf-8 -*-
"""v193 bowtrim: v189 的两个藏青底金边小蝴蝶结「金边偏粗」→ 在每个环的 内环(0.60 缩放, 藏青) 与 外环(1.00 缩放, 金) 之间插入一圈 0.92 缩放的藏青中环，
把原来的 10 个环带三角（内→外，顶点色从藏青渐变到金，金色占满整条环带）拆成 内→中(纯藏青) + 中→外(藏青→金渐变)，金色只占环带外 20% 宽。
- 定位：v192(打包后顶点已重排) m6 p0 中，同侧 |x| 0.06..0.16 / y 0.755..0.835 / z 0.268..0.328 且 uv 为藏青(0.03125,0.5)或金(0.15625,0.5) 的顶点——每侧 43v / 46tri = 5 个连通块（环×2 各 11v、垂尾×2 各 6v、结心 9v）；
- 环内：6 藏青 = 1 心（邻点全藏青）+ 5 内环；5 金 = 外环；环带三角中 (藏青,金,金) 型给出 内环点 p ↔ 外环点 P 的一一对应；
- 新增：每环 5 个中环顶点 M = lerp(p, P, 0.80)，法向 normalize(lerp(N)), uv 藏青，权重/joint 拷贝自 p；
- 索引：原 (p,P,Q)+(p,Q,q) → (p,M_p,M_q)+(p,M_q,q)+(M_p,P,Q)+(M_p,Q,M_q)；
- 每环 +5v/+10tri → 每结 +10v/+20tri → 两侧 +20v/+40tri：118591 → 118631。"""
import json, struct
from collections import defaultdict
import numpy as np

SRC = r"F:\WhaleGirlPet\3d\assets\models\whale_girl_b1_maid_v192_pack.vrm"
DST = r"F:\WhaleGirlPet\3d\assets\models\whale_girl_b1_maid_v193_bowtrim.vrm"
U_NAVY = (0 + 0.5) / 16.0
U_GOLD = (2 + 0.5) / 16.0
V_PAL = 0.5
T_MID = 0.80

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

navy = np.abs(U[:, 0] - U_NAVY) < 1e-4
gold = np.abs(U[:, 0] - U_GOLD) < 1e-4
inr = (np.abs(P[:, 0]) > 0.06) & (np.abs(P[:, 0]) < 0.16) & (P[:, 1] > 0.755) & (P[:, 1] < 0.835) & (P[:, 2] > 0.268) & (P[:, 2] < 0.328)
bowm = inr & (navy | gold)
bowv = np.nonzero(bowm)[0]
tmask = np.isin(T, bowv).all(1)
bowT = T[tmask]
print('bow verts', len(bowv), 'tris', len(bowT))
assert len(bowv) == 86 and len(bowT) == 92

# ---- 连通块：每结 5 块（环×2 各 11v、垂尾×2 各 6v、结心 9v）；只在 11v 的环块里操作 ----
adj = defaultdict(set)
for t in bowT:
    for a in range(3):
        adj[int(t[a])].add(int(t[(a+1) % 3])); adj[int(t[(a+1) % 3])].add(int(t[a]))
seen = set(); comps = []
for v in bowv:
    v = int(v)
    if v in seen: continue
    st = [v]; seen.add(v); c = []
    while st:
        x = st.pop(); c.append(x)
        for y2 in adj[x]:
            if y2 not in seen: seen.add(y2); st.append(y2)
    comps.append(c)
print('components', sorted(len(c) for c in comps))
loops = [c for c in comps if len(c) == 11]
assert len(loops) == 4

bowT_rows = np.nonzero(tmask)[0]
newP = []; newN = []; newU = []; newJ = []; newW = []
replace_map = {}  # 旧三角行号 -> 新三角列表

for c in loops:
    cs = set(c)
    rows = [int(ri) for ri in bowT_rows if int(T[ri][0]) in cs]
    # 环块内 藏青(6)=心+5内环；金(5)=外环
    navy_v = [v for v in c if navy[v]]
    gold_v = [v for v in c if gold[v]]
    assert len(navy_v) == 6 and len(gold_v) == 5
    band = [ri for ri in rows if any(gold[int(x)] for x in T[ri]) and any(navy[int(x)] for x in T[ri])]
    assert len(band) == 10, len(band)
    inner = sorted(set(int(x) for ri in band for x in T[ri] if navy[int(x)]))
    assert len(inner) == 5
    center = [v for v in navy_v if v not in inner]
    assert len(center) == 1
    center = [v for v in navy_v if v not in inner]
    assert len(center) == 1
    c0 = center[0]
    quad_info = {}
    for p in inner:
        t1 = [ri for ri in band if p in [int(x) for x in T[ri]] and sum(bool(gold[int(x)]) for x in T[ri]) == 2]
        assert len(t1) == 1, (p, t1)
        A = [int(x) for x in T[t1[0]] if gold[int(x)]]
        # 配对：外环点 P 与内环点 p 同向（P − c 与 p − c 平行，比例 1/0.6），与绕序/镜像无关
        dp = P[p] - P[c0]
        cs = [np.dot(P[g] - P[c0], dp) / (np.linalg.norm(P[g] - P[c0])*np.linalg.norm(dp)) for g in A]
        P_ = A[int(np.argmax(cs))]
        Q_ = A[1 - int(np.argmax(cs))]
        assert max(cs) > 0.99, cs
        t2 = [ri for ri in band if Q_ in [int(x) for x in T[ri]] and p in [int(x) for x in T[ri]] and sum(bool(gold[int(x)]) for x in T[ri]) == 1]
        assert len(t2) == 1, (p, Q_, t2)
        q = [int(x) for x in T[t2[0]] if navy[int(x)] and int(x) != p]
        assert len(q) == 1
        quad_info[p] = dict(P=P_, Q=Q_, q=q[0], row1=t1[0], row2=t2[0])
    # 新建中环顶点
    mid = {}
    for p, qi in quad_info.items():
        Pp = qi['P']
        M = P[p] + T_MID*(P[Pp] - P[p])
        Mn = N[p] + T_MID*(N[Pp] - N[p]); Mn = Mn / max(np.linalg.norm(Mn), 1e-12)
        gi = n0 + len(newP)
        newP.append(M); newN.append(Mn); newU.append(np.array([U_NAVY, V_PAL])); newJ.append(J0[p].copy()); newW.append(W0[p].copy())
        mid[p] = gi
    # 逐 quad 重写：row1=(p,P,Q) → (p,Mp,Mq)+(Mp,P,Q)；row2=(p,Q,q) → (p,Mq,q)+(Mp,Q,Mq)
    def _gp(v):
        return newP[v - n0] if v >= n0 else P[v]
    for p, qi in quad_info.items():
        P_, Q_, q, r1, r2 = qi['P'], qi['Q'], qi['q'], qi['row1'], qi['row2']
        Mp = mid[p]; Mq = mid[q]
        t0 = T[r1]
        nref = np.cross(P[t0[1]]-P[t0[0]], P[t0[2]]-P[t0[0]])   # 原环带 row1 的（向外）法向
        cand = [(p, Mp, Mq), (Mp, P_, Q_), (p, Mq, q), (Mp, Q_, Mq)]
        fixed = []
        for a, b_, c_ in cand:
            fn = np.cross(_gp(b_)-_gp(a), _gp(c_)-_gp(a))
            if np.dot(fn, nref) < 0:
                b_, c_ = c_, b_
            fixed.append((a, b_, c_))
        replace_map[r1] = fixed[:2]
        replace_map[r2] = fixed[2:]

outT = []
for ri, t in enumerate(T):
    if ri in replace_map:
        outT.extend(replace_map[ri])
    else:
        outT.append((int(t[0]), int(t[1]), int(t[2])))
outT = np.array(outT, np.int64)
print('new verts', len(newP), 'tris', len(T), '->', len(outT))

allP = np.concatenate([P, np.array(newP)], 0)
allN = np.concatenate([N, np.array(newN)], 0)
allU = np.concatenate([U, np.array(newU)], 0)
allJ = np.concatenate([J0, np.array(newJ)], 0)
allW = np.concatenate([W0, np.array(newW)], 0)
newI = outT.ravel().astype(np.uint16)

# 朝向自检：新中环带三角面法向应与原环带法向同向（取右结第一个 quad 原 row1 法向作参考，按 x 符号分别比）
newset = set(n0 + i for i in range(len(newP)))
okn = 0; tot = 0
for side in (1, -1):
    ref = None
    for ri, ts in replace_map.items():
        t0 = T[ri]
        if P[t0[0], 0]*side < 0: continue
        if ref is None:
            ref = np.cross(P[t0[1]]-P[t0[0]], P[t0[2]]-P[t0[0]])
    ref = ref / np.linalg.norm(ref)
    for ts in replace_map.values():
        for t in ts:
            if not any(v in newset for v in t): continue
            if allP[t[0], 0]*side < 0: continue
            f = np.cross(allP[t[1]]-allP[t[0]], allP[t[2]]-allP[t[0]])
            okn += int(np.dot(f, ref) > 0); tot += 1
print('new tris', tot, 'same-facing as original band frac %.3f' % (okn/tot))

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