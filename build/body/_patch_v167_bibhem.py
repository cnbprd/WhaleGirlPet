# -*- coding: utf-8 -*-
"""v167 bibhem: 围裙胸片上缘悬空薄片归位 + 上角圆化.

问题:
  1. p1 comp2 (50v, 25 列 x -0.108..0.108, 2 行 y1.270/1.294) 是围裙胸片上缘的"折边",
     其 z 恒为 0.2130..0.2152, 而 bib 面在 x>0.09 处 z 只有 0.199..0.205,
     导致折边在胸片两角处向前浮起约 1cm, 正视/俯视表现为一道跨过布面的细亮线.
  2. bib 上角是直角(x 0.081..0.106, y 1.252..1.283), 与立绘的圆角围裙不符.

做法:
  A. bib: 以 (±0.0830, 1.2570) 为圆心 r=0.0225 把角部顶点拉回圆弧, z 由 bib 曲面
     线性插值重采样, 避免只改 xy 产生折痕.
  B. c2: 顶行 y 由 1.294 压到 1.288 (只探出 5mm), 两行 z 全部改为"贴合 bib 曲面 + 偏移",
     并同样做圆角裁剪, 使折边沿布面走而不是悬空.
  C. 只对 bib+c2 两个连通分量的三角重算法线(面积加权), 不动 v166 的荷叶褶法线.
"""
import json, struct, sys
import numpy as np
from scipy.sparse import coo_matrix
from scipy.sparse.csgraph import connected_components
from scipy.interpolate import LinearNDInterpolator

SRC = r"F:\WhaleGirlPet\3d\assets\models\whale_girl_b1_maid_v166_apronfrill.vrm"
DST = r"F:\WhaleGirlPet\3d\assets\models\whale_girl_b1_maid_v167_bibhem.vrm"

b = open(SRC, 'rb').read()
jl = struct.unpack_from('<I', b, 12)[0]
js = b[20:20+jl]
j = json.loads(js)
bo = 20 + jl + 8
bl = struct.unpack_from('<I', b, 20+jl)[0]
bn = bytearray(b[bo:bo+bl])

CT = {5126: '<f4', 5123: '<u2', 5121: 'u1', 5125: '<u4'}
NC = {'VEC3': 3, 'VEC2': 2, 'SCALAR': 1, 'VEC4': 4}


def acc(ai):
    a = j['accessors'][ai]
    bv = j['bufferViews'][a['bufferView']]
    n = NC[a['type']]
    o = bv.get('byteOffset', 0) + a.get('byteOffset', 0)
    return np.frombuffer(bn, dtype=CT[a['componentType']], count=a['count']*n, offset=o).reshape(a['count'], n)


pr = j['meshes'][6]['primitives'][1]
pa = pr['attributes']
P = acc(pa['POSITION']).astype(np.float64).copy()
N = acc(pa['NORMAL']).astype(np.float64).copy()
I = acc(pr['indices']).ravel().reshape(-1, 3).copy()
P0 = P.copy()

g = coo_matrix((np.ones(len(I)*3),
                (np.concatenate([I[:, 0], I[:, 1], I[:, 2]]),
                 np.concatenate([I[:, 1], I[:, 2], I[:, 0]]))),
               shape=(len(P), len(P)))
nc, lab = connected_components(g, directed=False)
BIB = np.where(lab == 1)[0]
HEM = np.where(lab == 2)[0]
print('bib %d  hem %d' % (len(BIB), len(HEM)))

# ---- bib 曲面插值 z=f(x,y) (只取 bib 上段, 避开下角斜坡) ----
m = BIB[(P[BIB, 1] > 1.128)]
fz = LinearNDInterpolator(P[m, :2], P[m, 2], fill_value=np.nan)

CX, CY, R = 0.0830, 1.2570, 0.0225
moved = 0
for sgn in (1, -1):
    sel = BIB[(sgn*P[BIB, 0] > CX) & (P[BIB, 1] > CY)]
    for k in sel:
        dx = abs(P[k, 0]) - CX
        dy = P[k, 1] - CY
        r = np.hypot(dx, dy)
        if r > R:
            s = R/r
            nx, ny = CX + dx*s, CY + dy*s
            z = fz(sgn*nx, ny)
            if np.isnan(z):
                z = P[k, 2]
            P[k, 0] = sgn*nx
            P[k, 1] = ny
            P[k, 2] = z
            moved += 1
print('bib corner verts moved %d' % moved)

# ---- hem: 顶行压低 + 贴合 bib 曲面 ----
moved2 = 0
for k in HEM:
    x = P[k, 0]
    y = P[k, 1]
    sgn = 1 if x >= 0 else -1
    ax = abs(x)
    dx = ax - CX
    dy = min(y, 1.2830) - CY
    r = np.hypot(dx, dy)
    if r > R:                      # 圆角裁剪
        s = R/r
        ax = CX + dx*s
    y2 = 1.288 if y > 1.2830 else y
    off = 0.0015 if y <= 1.2830 else 0.0008
    z = fz(sgn*ax, min(y2, 1.2800))
    if np.isnan(z):
        z = P[k, 2]
    P[k, 0] = sgn*ax
    P[k, 1] = y2
    P[k, 2] = z + off
    moved2 += 1
print('hem verts refit %d' % moved2)

# ---- 法线: 保持原样, 只把"被移动过的顶点"法线做局部重算(几何位移很小, 全局重算会引入着色斑) ----
# 全局重算实测会在胸片上产生灰斑(面法线绕顶点叠加时正反面相消), 因此只处理位移顶点.
_moved_idx = np.where((np.abs(P[:, 0]-P0[:, 0])+np.abs(P[:, 1]-P0[:, 1])+np.abs(P[:, 2]-P0[:, 2])) > 1e-6)[0]
if len(_moved_idx):
    tgt = set(_moved_idx.tolist())
    tris = np.array([t for t in I if len(tgt & set(int(x) for x in t)) >= 2])
    acc_n = np.zeros_like(P)
    for t in tris:
        v0, v1, v2 = P[t[0]], P[t[1]], P[t[2]]
        fn = np.cross(v1-v0, v2-v0)
        if (fn*(N[t[0]]+N[t[1]]+N[t[2]])).sum() < 0:
            fn = -fn
        for x in t:
            acc_n[int(x)] += fn
    for k in _moved_idx:
        if np.linalg.norm(acc_n[k]) > 0:
            v = acc_n[k]/np.linalg.norm(acc_n[k])
            N[k] = 0.5*N[k] + 0.5*v
            N[k] /= np.linalg.norm(N[k])
print('normal touch %d verts' % len(_moved_idx))

# ---- 回写 ----
def wacc(ai, arr):
    a = j['accessors'][ai]
    bv = j['bufferViews'][a['bufferView']]
    n = NC[a['type']]
    o = bv.get('byteOffset', 0) + a.get('byteOffset', 0)
    dt = CT[a['componentType']]
    buf = arr.astype(dt).tobytes()
    assert len(buf) == a['count']*n*4, (len(buf), a['count'])
    bn[o:o+len(buf)] = buf


wacc(pa['POSITION'], P)
wacc(pa['NORMAL'], N)
j['accessors'][pa['POSITION']]['min'] = [float(v) for v in P.min(0)]
j['accessors'][pa['POSITION']]['max'] = [float(v) for v in P.max(0)]
j['accessors'][pa['NORMAL']]['min'] = [float(v) for v in N.min(0)]
j['accessors'][pa['NORMAL']]['max'] = [float(v) for v in N.max(0)]

js2 = json.dumps(j, separators=(',', ':')).encode('utf-8')
js2 += b' '*((4-len(js2) % 4) % 4)
bn2 = bytes(bn)
bn2 += b'\x00'*((4-len(bn2) % 4) % 4)
tot = 12+8+len(js2)+8+len(bn2)
out = struct.pack('<4sII', b'glTF', 2, tot) + struct.pack('<I4s', len(js2), b'JSON') + js2 + \
      struct.pack('<I4s', len(bn2), b'BIN\x00') + bn2
open(DST, 'wb').write(out)
print('wrote %s %d B' % (DST, len(out)))