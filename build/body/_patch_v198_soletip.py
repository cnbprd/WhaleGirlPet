# -*- coding: utf-8 -*-
"""v194 soletab: 鞋底从「外扩斜裙」（v178 线性斜坡）改成真搁板 — 在鞋壳外追加一圈独立「鞋底台」几何：
竖直外壁（y 0.015 → Y_W(z)）→ 在 Y_W 高度水平折出一圈底沿 ledge → 向内插进鞋壳 1.5mm；底面 y=0.0149 平封。
Y_W(z)：z ≤ −0.036 → 0.050（跟块），z ≥ −0.020 → 0.038（前掌），之间线性（足弓过渡）。
外壁外扩 WMM=3.5mm 于鞋壳在 y∈[0.015, Y_W+4mm] 的横向包络（rmax/rmin）。
周边轮廓：+r 侧 24 段 + 鞋尖半圆弧 6 段 + −r 侧 24 段 + 鞋跟半圆弧 6 段 = 60 周边点（线性插值于 20 站包络 + 端帽圆弧收圆）。
每周边点 5 顶点（A ledge内 / Bt ledge外 / Bw 壁顶 / Cw 壁底 / D 底内），段间 3 quad（ledge / wall / bottom）= 6 tri。
每侧 60×5=300v、60×6=360tri → 两侧 +600v / +720tri。UV 全 cell4 (0.28125,0.5)；法线解析；JOINTS 97(x>0)/110(x<0) 权重 1。"""
import json, struct
import numpy as np

SRC = r"F:\WhaleGirlPet\3d\assets\models\whale_girl_b1_maid_v197_morphzero.vrm"
DST = r"F:\WhaleGirlPet\3d\assets\models\whale_girl_b1_maid_v198_soletip.vrm"
U_CELL4 = (4 + 0.5) / 16.0
V_PAL = 0.5
WMM = 0.0035
Y_FLOOR = 0.015
Y_BOT = 0.0149
LEDGE_IN = 0.0015
BOT_IN = 0.0020
B_CAP = 0.0060  # 跟端帽沿 z 的鼓出深度
B_CAP_T = 0.0022  # 鞋尖端帽沿 z 的鼓出深度
NS = 26   # 每侧直线段
NA = 10   # 每端圆弧段
Z_MIN, Z_MAX = -0.0915, 0.1570


def yw(z):
    if z <= -0.036:
        return 0.044
    if z >= -0.020:
        return 0.038
    return 0.044 + (0.038 - 0.044) * (z + 0.036) / 0.016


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


pr = j['meshes'][6]['primitives'][5]
P = acc(pr['attributes']['POSITION']).astype(np.float64)
N = acc(pr['attributes']['NORMAL']).astype(np.float64)
U = acc(pr['attributes']['TEXCOORD_0']).astype(np.float64)
J0 = acc(pr['attributes']['JOINTS_0']).astype(np.uint8)
W0 = acc(pr['attributes']['WEIGHTS_0']).astype(np.float64)
T = acc(pr['indices']).ravel().reshape(-1, 3).astype(np.int64)
n0 = len(P)
print('p5 verts', n0, 'tris', len(T))

newP = []; newN = []; newU = []; newJ = []; newW = []
newT = []
info = {}

for s, jid in ((1, 97), (-1, 110)):
    m = (P[:, 0] * s) > 0.01
    Q = P[m].copy(); Q[:, 0] = Q[:, 0] * s
    # ---- 20 个原始 z 站的包络 ----
    zs = np.array([-0.0915, -0.0745, -0.0576, -0.0406, -0.0236, -0.0067, 0.0103, 0.0272, 0.0442, 0.0612, 0.0781, 0.0951, 0.1121, 0.1290, 0.1460, 0.1490, 0.1520, 0.1550, 0.1570])
    rmax_t = []; rmin_t = []; rbmax_t = []; rbmin_t = []; zb_t = []; ytop_t = []
    for z in zs:
        win = Q[np.abs(Q[:, 2] - z) < (0.0012 if z >= 0.144 else 0.0030)]
        e = win[(win[:, 1] >= 0.014) & (win[:, 1] <= yw(z) + 0.004)]
        rmax_t.append(e[:, 0].max()); rmin_t.append(e[:, 0].min())
        ytop_t.append(win[:, 1].max())
        bot = win[win[:, 1] < 0.0175]
        if len(bot):
            zb_t.append(z); rbmax_t.append(bot[:, 0].max()); rbmin_t.append(bot[:, 0].min())
    zs = np.array(zs); rmax_t = np.array(rmax_t); rmin_t = np.array(rmin_t)
    zb_t = np.array(zb_t); rbmax_t = np.array(rbmax_t); rbmin_t = np.array(rbmin_t)
    ywt = np.minimum([yw(z) for z in zs], np.array(ytop_t) - 0.0045)
    ywt = np.maximum(ywt, 0.0185)
    print('  ywt:', ' '.join('%.3f:%.4f' % (a, b_) for a, b_ in zip(zs[-8:], ywt[-8:])))
    ywf = lambda z: float(np.interp(z, zs, ywt))
    f = lambda arr, z: float(np.interp(z, zs, arr))
    fb = lambda arr, z: float(np.interp(z, zb_t, arr))

    zt0 = zs.max(); zh0 = zs.min()
    rc_t = 0.5 * (f(rmax_t, zt0) + f(rmin_t, zt0)); rad_t = max(0.5 * (f(rmax_t, zt0) - f(rmin_t, zt0)) + WMM, 0.0018)
    rc_h = 0.5 * (f(rmax_t, zh0) + f(rmin_t, zh0)); rad_h = 0.5 * (f(rmax_t, zh0) - f(rmin_t, zh0)) + WMM
    print('side', s, 'z stations', len(zs), 'toe cap rc %.4f rad %.4f | heel cap rc %.4f rad %.4f' % (rc_t, rad_t, rc_h, rad_h))

    perim = []
    # +r 侧：heel→toe
    for z in np.linspace(zh0, zt0, NS + 1)[:-1]:
        perim.append(dict(ro=f(rmax_t, z) + WMM, rl=f(rmax_t, z) - LEDGE_IN, rb=fb(rbmax_t, z) - BOT_IN, z=z, yw=ywf(z), nr=1.0, nz=0.0))
    # toe arc（沿 +z 鼓出）
    for a in np.linspace(90, -90, NA + 1)[:-1]:
        ar = np.radians(a)
        z = zt0 + B_CAP_T * np.cos(ar)
        nt_ = np.hypot(np.sin(ar) / rad_t, np.cos(ar) / B_CAP_T)
        nr_t, nz_t = float(np.sin(ar) / rad_t / nt_), float(np.cos(ar) / B_CAP_T / nt_)
        perim.append(dict(ro=rc_t + rad_t * np.sin(ar), rl=0.5 * (f(rmax_t, zt0) + f(rmin_t, zt0)) + (0.5 * (f(rmax_t, zt0) - f(rmin_t, zt0)) - LEDGE_IN) * np.sin(ar), rb=rc_t + (rad_t - 0.0012) * np.sin(ar), z=z, yw=ywf(zt0), nr=nr_t, nz=nz_t))
    # −r 侧：toe→heel
    for z in np.linspace(zt0, zh0, NS + 1)[1:]:
        perim.append(dict(ro=f(rmin_t, z) - WMM, rl=f(rmin_t, z) + LEDGE_IN, rb=fb(rbmin_t, z) + BOT_IN, z=z, yw=ywf(z), nr=-1.0, nz=0.0))
    # heel arc（沿 −z 鼓出）
    for a in np.linspace(-90, -270, NA + 1)[1:-1]:
        ar = np.radians(a)
        z = zh0 + B_CAP * np.cos(ar)
        nt_ = np.hypot(np.sin(ar) / rad_h, np.cos(ar) / B_CAP)
        nr_t, nz_t = float(np.sin(ar) / rad_h / nt_), float(np.cos(ar) / B_CAP / nt_)
        perim.append(dict(ro=rc_h + rad_h * np.sin(ar), rl=0.5 * (f(rmax_t, zh0) + f(rmin_t, zh0)) + (0.5 * (f(rmax_t, zh0) - f(rmin_t, zh0)) - LEDGE_IN) * np.sin(ar), rb=rc_h + (rad_h - 0.0012) * np.sin(ar), z=z, yw=ywf(zh0), nr=nr_t, nz=nz_t))
    for q in perim:
        if abs(q['nr']) > 0.99:
            if q['nr'] > 0:
                q['rb'] = min(q['rb'], q['ro'] - 0.0008); q['rl'] = max(q['rl'], q['ro'] - 0.020)
            else:
                q['rb'] = max(q['rb'], q['ro'] + 0.0008); q['rl'] = min(q['rl'], q['ro'] + 0.020)
    print('  perim pts', len(perim), 'nz range %.3f..%.3f' % (min(q['nz'] for q in perim), max(q['nz'] for q in perim)))
    info[s] = perim

    def add(r, y, z, n):
        gi = n0 + len(newP)
        newP.append([s * r, y, z]); newN.append([s * n[0], n[1], s * n[2]])
        newU.append([U_CELL4, V_PAL]); newJ.append([jid, 0, 0, 0]); newW.append([1.0, 0.0, 0.0, 0.0])
        return gi

    rings = []
    for q in perim:
        A = add(q['rl'], q['yw'] - 0.0002, q['z'], (0, 1, 0))
        Bt = add(q['ro'], q['yw'], q['z'], (0, 1, 0))
        Bw = add(q['ro'], q['yw'], q['z'], (q['nr'], 0, q['nz']))
        Cw = add(q['ro'], Y_FLOOR, q['z'], (q['nr'], 0, q['nz']))
        D = add(q['rb'], Y_BOT, q['z'], (0, -1, 0))
        rings.append((A, Bt, Bw, Cw, D))

    cv = add(float(np.mean([q['ro'] for q in perim])), Y_BOT, float(np.mean([q['z'] for q in perim])), (0, -1, 0))

    def _gp(v):
        return np.array(newP[v - n0])

    def quad(a, b, c, d, want):
        for (i, j_, k) in ((a, b, c), (a, c, d)):
            fn = np.cross(_gp(j_) - _gp(i), _gp(k) - _gp(i))
            if np.dot(fn, want) < 0:
                j_, k = k, j_
            newT.append((i, j_, k))

    nq = len(rings)
    for i in range(nq):
        r0 = rings[i]; r1 = rings[(i + 1) % nq]
        q0 = perim[i]; q1 = perim[(i + 1) % nq]
        quad(r0[0], r0[1], r1[1], r1[0], (0.0, 1.0, 0.0))
        nr = 0.5 * (q0['nr'] + q1['nr']); nz = 0.5 * (q0['nz'] + q1['nz'])
        quad(r0[2], r0[3], r1[3], r1[2], (s * nr, 0.0, s * nz))
        for (i_, j_) in ((r0[4], r1[4]),):
            fn = np.cross(_gp(j_) - _gp(i_), _gp(cv) - _gp(i_))
            if np.dot(fn, (0.0, -1.0, 0.0)) < 0:
                newT.append((i_, cv, j_))
            else:
                newT.append((i_, j_, cv))

print('new verts', len(newP), 'new tris', len(newT))

allP = np.concatenate([P, np.array(newP)], 0)
allN = np.concatenate([N, np.array(newN)], 0)
allU = np.concatenate([U, np.array(newU)], 0)
allJ = np.concatenate([J0, np.array(newJ)], 0)
allW = np.concatenate([W0, np.array(newW)], 0)
allT = np.concatenate([T, np.array(newT, np.int64)], 0)

newP_arr = allP[n0:]
print('new bbox x[%.4f,%.4f] y[%.4f,%.4f] z[%.4f,%.4f]' % (newP_arr[:, 0].min(), newP_arr[:, 0].max(), newP_arr[:, 1].min(), newP_arr[:, 1].max(), newP_arr[:, 2].min(), newP_arr[:, 2].max()))
newT_arr = np.array(newT)
V0 = allP[newT_arr[:, 0]]; V1 = allP[newT_arr[:, 1]]; V2 = allP[newT_arr[:, 2]]
fn = np.cross(V1 - V0, V2 - V0)
print('new tris degenerate', int((np.linalg.norm(fn, axis=1) < 1e-14).sum()), 'flipped-vs-desired check skipped')

newI = allT.ravel().astype(np.uint16)
bn = bytearray(B0)


def add_acc(arr, ctype, atype, minmax=False):
    global bn
    if len(bn) % 4:
        bn = bn + b'\x00' * (4 - len(bn) % 4)
    off = len(bn); raw = np.ascontiguousarray(arr).astype(CT[ctype]).tobytes(); bn = bn + raw
    j['bufferViews'].append({'buffer': 0, 'byteOffset': off, 'byteLength': len(raw)})
    a = {'bufferView': len(j['bufferViews']) - 1, 'componentType': ctype, 'count': len(arr), 'type': atype}
    if minmax:
        a['min'] = [float(x) for x in arr.min(0)]; a['max'] = [float(x) for x in arr.max(0)]
    j['accessors'].append(a)
    return len(j['accessors']) - 1


pr['attributes']['POSITION'] = add_acc(allP, 5126, 'VEC3', True)
pr['attributes']['NORMAL'] = add_acc(allN, 5126, 'VEC3')
pr['attributes']['TEXCOORD_0'] = add_acc(allU, 5126, 'VEC2')
pr['attributes']['JOINTS_0'] = add_acc(allJ, 5121, 'VEC4')
pr['attributes']['WEIGHTS_0'] = add_acc(allW, 5126, 'VEC4')
pr['indices'] = add_acc(newI, 5123, 'SCALAR')

js2 = json.dumps(j, separators=(',', ':')).encode('utf-8'); js2 += b' ' * ((4 - len(js2) % 4) % 4)
bn2 = bytes(bn); bn2 += b'\x00' * ((4 - len(bn2) % 4) % 4)
tot = 12 + 8 + len(js2) + 8 + len(bn2)
open(DST, 'wb').write(struct.pack('<4sII', b'glTF', 2, tot) + struct.pack('<I4s', len(js2), b'JSON') + js2 + struct.pack('<I4s', len(bn2), b'BIN\x00') + bn2)
print('wrote', DST)