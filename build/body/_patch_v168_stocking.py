# -*- coding: utf-8 -*-
"""v168 stocking: 重建白色长袜筒 (替换旧的 476v 粗锥管), 目标=白袜不露腿皮.

诊断链 (本轮实测, 只保留被验证的结论):
  1. v167 腿部近景小腿后侧有"粉块". 调试材质把皮肤染品红、其余染绿后重渲染,
     粉块处实测为 (156,18,148) 品红 —— 确认是腿部皮肤从袜筒穿出, 与贴图/材质无关.
  2. 旧 mesh12 StockingsMesh 476v/896tri (左右各 238v/14 列), 半径踝 0.046 单调增到大腿 0.096,
     无小腿肚/脚踝转折, 且局部小于真实腿围.
  3. 试过三条路:
     A. 旧袜顶点用最近皮肤点收拢 _patch_v168_legwrap.py -> 皱褶/薄鳍, 弃.
     B. 重建 32 列椭圆筒 + 4~5mm 小余量 -> 大片漏皮: 腿皮肤单层包络比袜筒最大宽约 20mm, 小余量包不住.
     C. 把被袜遮住的腿皮肤径向缩 14% + 袜筒按原腿围 +4mm -> 侧/背视仍漏皮且袜筒与腿错位, 回退.
  4. 采用: ±35mm y 窗口椭圆包络 (cx/cz 中位数, rx/rz 该窗最大偏离) + 两轮 3 点平滑,
     半径取 max(平滑, 原始包络) + 20mm. 腿略粗, 但 0/35/90/180 四机位全部干净.
"""
import json, struct
import numpy as np
from scipy.spatial import cKDTree
from scipy.sparse import coo_matrix
from scipy.sparse.csgraph import connected_components

SRC = r"F:\WhaleGirlPet\3d\assets\models\whale_girl_b1_maid_v167_bibhem.vrm"
DST = r"F:\WhaleGirlPet\3d\assets\models\whale_girl_b1_maid_v168_stocking.vrm"
NCOL = 24
NROW = 30
Y0, Y1 = 0.100, 0.955
MARGIN = 0.0200

b = open(SRC, 'rb').read()
jl = struct.unpack_from('<I', b, 12)[0]
j = json.loads(b[20:20+jl])
bo = 20 + jl + 8
bl = struct.unpack_from('<I', b, 20+jl)[0]
bn = bytes(b[bo:bo+bl])
CT = {5126: '<f4', 5123: '<u2', 5121: 'u1', 5125: '<u4'}
NC = {'VEC3': 3, 'VEC2': 2, 'SCALAR': 1, 'VEC4': 4}


def acc(ai):
    a = j['accessors'][ai]
    bv = j['bufferViews'][a['bufferView']]
    n = NC[a['type']]
    o = bv.get('byteOffset', 0) + a.get('byteOffset', 0)
    return np.frombuffer(bn, dtype=CT[a['componentType']], count=a['count']*n, offset=o).reshape(a['count'], n)


def add_acc(arr, ctype, atype):
    global bn
    if len(bn) % 4:
        bn = bn + b'\x00'*(4-len(bn) % 4)
    off = len(bn)
    raw = arr.astype(CT[ctype]).tobytes()
    bn = bn + raw
    j['bufferViews'].append({'buffer': 0, 'byteOffset': off, 'byteLength': len(raw)})
    a = {'bufferView': len(j['bufferViews'])-1, 'componentType': ctype,
         'count': len(arr), 'type': atype}
    if atype in ('VEC3', 'VEC2'):
        a['min'] = [float(x) for x in arr.min(0)]
        a['max'] = [float(x) for x in arr.max(0)]
    j['accessors'].append(a)
    return len(j['accessors'])-1


# ---- 皮肤腿部 ----
prB = j['meshes'][0]['primitives'][0]
PB = acc(prB['attributes']['POSITION']).astype(np.float64)
JB = acc(prB['attributes']['JOINTS_0'])
WB = acc(prB['attributes']['WEIGHTS_0']).astype(np.float64)
IB = acc(prB['indices']).ravel().reshape(-1, 3)
gB = coo_matrix((np.ones(len(IB)*3), (np.concatenate([IB[:, 0], IB[:, 1], IB[:, 2]]),
                                      np.concatenate([IB[:, 1], IB[:, 2], IB[:, 0]]))), shape=(len(PB), len(PB)))
ncB, labB = connected_components(gB, directed=False)
LEG = np.isin(labB, [5, 7])   # 只取左右腿本体; 脚掌若计入会把踝部截面拉宽

levels = np.linspace(Y0, Y1, NROW)
P_new, N_new, UV_new, IDX = [], [], [], []
for side in (1, -1):
    Q = PB[LEG & ((PB[:, 0]*side) > 0)]
    prof = []
    for y in levels:
        m = Q[np.abs(Q[:, 1]-y) < 0.035]
        if len(m) < 5:
            m = Q[np.argsort(np.abs(Q[:, 1]-y))[:12]]
        cx, cz = np.median(m[:, 0]), np.median(m[:, 2])
        prof.append((cx, cz, np.abs(m[:, 0]-cx).max(), np.abs(m[:, 2]-cz).max()))
    prof = np.array(prof)
    raw = prof.copy()
    for c in range(4):
        k = np.array([1, 2, 1], dtype=float); k /= k.sum()
        prof[:, c] = np.convolve(np.pad(prof[:, c], 1, mode='edge'), k, mode='valid')
    prof[:, 2] = np.maximum(prof[:, 2], raw[:, 2]) + MARGIN
    prof[:, 3] = np.maximum(prof[:, 3], raw[:, 3]) + MARGIN

    base = len(P_new)
    for i, y in enumerate(levels):
        cx, cz, rx, rz = prof[i]
        for k in range(NCOL):
            th = 2*np.pi*k/NCOL
            P_new.append((cx + rx*np.cos(th), y, cz + rz*np.sin(th)))
            nx, nz = np.cos(th)/rx, np.sin(th)/rz
            ln = np.hypot(nx, nz)
            N_new.append((nx/ln, 0.0, nz/ln))
            UV_new.append((0.09375, 0.5))
    for i in range(NROW-1):
        for k in range(NCOL):
            a0 = base + i*NCOL + k
            a1 = base + i*NCOL + (k+1) % NCOL
            b0 = a0 + NCOL
            b1 = a1 + NCOL
            IDX.append((a0, b1, a1))
            IDX.append((a0, b0, b1))

P_new = np.array(P_new, dtype=np.float64)
N_new = np.array(N_new, dtype=np.float64)
UV_new = np.array(UV_new, dtype=np.float64)
IDX = np.array(IDX, dtype=np.uint32)

# 权重: 最近 4 个腿部皮肤顶点反距离混合 (单点直抄会在膝/踝跳变)
J_new = np.zeros((len(P_new), 4), dtype=np.uint8)
W_new = np.zeros((len(P_new), 4), dtype=np.float64)
for side in (1, -1):
    sel = np.where(np.sign(P_new[:, 0]) == side)[0]
    m = LEG & ((PB[:, 0]*side) > 0)
    tr = cKDTree(PB[m]); tj, tw = JB[m], WB[m]
    d, kk = tr.query(P_new[sel], k=4)
    w = 1.0/np.maximum(d, 2e-3)
    w /= w.sum(1, keepdims=True)
    for n, i in enumerate(sel):
        aw = {}
        for a in range(4):
            for c in range(4):
                jj = int(tj[kk[n, a], c])
                ww = tw[kk[n, a], c]*w[n, a]
                if ww > 1e-4:
                    aw[jj] = aw.get(jj, 0.0) + ww
        top = sorted(aw.items(), key=lambda kv: -kv[1])[:4]
        s = sum(v for _, v in top)
        for c, (jj, ww) in enumerate(top):
            J_new[i, c] = jj
            W_new[i, c] = ww/s

print('new verts %d tris %d' % (len(P_new), len(IDX)))

prS = j['meshes'][12]['primitives'][0]
prS['attributes']['POSITION'] = add_acc(P_new, 5126, 'VEC3')
prS['attributes']['NORMAL'] = add_acc(N_new, 5126, 'VEC3')
prS['attributes']['TEXCOORD_0'] = add_acc(UV_new, 5126, 'VEC2')
prS['attributes']['JOINTS_0'] = add_acc(J_new, 5121, 'VEC4')
prS['attributes']['WEIGHTS_0'] = add_acc(W_new, 5126, 'VEC4')
prS['indices'] = add_acc(IDX.ravel().astype(np.uint16), 5123, 'SCALAR')

js2 = json.dumps(j, separators=(',', ':')).encode('utf-8')
js2 += b' '*((4-len(js2) % 4) % 4)
bn2 = bytes(bn)
bn2 += b'\x00'*((4-len(bn2) % 4) % 4)
tot = 12+8+len(js2)+8+len(bn2)
out = struct.pack('<4sII', b'glTF', 2, tot)+struct.pack('<I4s', len(js2), b'JSON')+js2 + \
      struct.pack('<I4s', len(bn2), b'BIN\x00')+bn2
open(DST, 'wb').write(out)
print('wrote %s %d B' % (DST, len(out)))