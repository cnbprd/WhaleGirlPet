# -*- coding: utf-8 -*-
"""v171 shoe2: 鞋型收敛 + 鞋底沿色带 + 重建玛丽珍横带(沿鞋面环8弧线).

起点 (读 v170 vrm 实测):
  - 鞋壳 = 15 站 x 36 列 + 3 圆顶环 + 2 封口顶点 = 650v/侧 (1300v/2520tri), 纯藏青(cell5)无分层,
    无横带(旧横带 y0.098..0.107 悬空成耳片被弃).
  - ring8 (z=0.0442, 唯一在鞋口区之外最近的一圈) 顶 y=0.0873, 脚背皮肤该处顶 y=0.0776.
本版:
  A. 收鞋头: z>0.075 起按 kx(z)=1-0.20*t (t=(z-0.075)/0.071) 绕环心收窄 x (Z1 处 0.80).
  B. 鞋底沿(welt): 环点 y<0.030 按 w(y)=2.5mm*clip((0.030-y)/0.012,0,1) 水平外扩 -> 侧视出现一圈底沿.
  C. 色带: 鞋壳顶点 y<0.0300 用 MagePalette cell4 (25,29,36) 浅一档, 其余 cell5 (13,16,22) -> 鞋底分层线.
  D. 玛丽珍横带: 沿 ring8 (z=0.0442) 顶部弧段(列 13..23, y 0.05..0.087 的过鞋面弧) 建扁平矩形管:
     内面 +1.2mm / 外面 +5.2mm (径向), z 0.0397..0.0487 (9mm 宽), 两端封口; 自动定向面绕序(按参考法向翻);
     UV cell4 (25,29,36); JOINTS 同鞋壳(97/110), 权重 1.
"""
import json, struct
import numpy as np
from scipy.sparse import coo_matrix
from scipy.sparse.csgraph import connected_components

SRC = r"F:\WhaleGirlPet\3d\assets\models\whale_girl_b1_maid_v170_shoe.vrm"
DST = r"F:\WhaleGirlPet\3d\assets\models\whale_girl_b1_maid_v171_shoe2.vrm"
OFF = 0.0070
YFLOOR = 0.015
NST = 15
MCOL = 36
Z0, Z1 = -0.0915, 0.146
DOME_S = (0.80, 0.56, 0.28)
DOME_DZ = (0.0030, 0.0030, 0.0030)
TOE_NARROW = 0.00        # z 0.075..0.146 收窄比例
TOE_Z0 = 0.075
WELT_Y = 0.030
WELT_W = 0.0000
STRAP_Z = 0.0442
STRAP_HW = 0.0045        # z 半宽
STRAP_RIN, STRAP_ROUT = 0.0012, 0.0052
STRAP_COLS = (13, 23)    # 含首含尾的 ring8 列区间
STRAP_ON = False         # v171b: 横带在侧视只成一个小凸块, 观感不增益 -> 暂关

b = open(SRC, 'rb').read()
jl = struct.unpack_from('<I', b, 12)[0]
j = json.loads(b[20:20+jl])
bl = struct.unpack_from('<I', b, 20+jl)[0]
bn = bytes(b[20+jl+8:20+jl+8+bl])
CT = {5126: '<f4', 5123: '<u2', 5121: 'u1', 5125: '<u4'}
NC = {'VEC3': 3, 'VEC2': 2, 'SCALAR': 1, 'VEC4': 4}


def acc(ai):
    a = j['accessors'][ai]; bv = j['bufferViews'][a['bufferView']]
    o = bv.get('byteOffset', 0) + a.get('byteOffset', 0)
    return np.frombuffer(bn, dtype=CT[a['componentType']], count=a['count']*NC[a['type']], offset=o).reshape(a['count'], -1)


def add_acc(arr, ctype, atype):
    global bn
    if len(bn) % 4:
        bn = bn + b'\x00'*(4-len(bn) % 4)
    off = len(bn)
    raw = np.ascontiguousarray(arr).astype(CT[ctype]).tobytes()
    bn = bn + raw
    j['bufferViews'].append({'buffer': 0, 'byteOffset': off, 'byteLength': len(raw)})
    a = {'bufferView': len(j['bufferViews'])-1, 'componentType': ctype, 'count': len(arr), 'type': atype}
    if atype in ('VEC3', 'VEC2'):
        a['min'] = [float(x) for x in arr.min(0)]
        a['max'] = [float(x) for x in arr.max(0)]
    j['accessors'].append(a)
    return len(j['accessors'])-1


p0 = j['meshes'][0]['primitives'][0]
PB = acc(p0['attributes']['POSITION']).astype(np.float64)
IB = acc(p0['indices']).ravel().reshape(-1, 3)
gB = coo_matrix((np.ones(len(IB)*3), (np.concatenate([IB[:, 0], IB[:, 1], IB[:, 2]]),
                                      np.concatenate([IB[:, 1], IB[:, 2], IB[:, 0]]))), shape=(len(PB), len(PB)))
ncB, labB = connected_components(gB, directed=False)
FOOT = np.isin(labB, [10, 11, 12, 13])
FT = PB[IB[FOOT[IB].all(1)]]
TH = np.linspace(0, 2*np.pi, 360, endpoint=False)
CTH, STH = np.cos(TH), np.sin(TH)
stations = np.linspace(Z0, Z1, NST)


def sect_z(tris, z0):
    zs = tris[:, :, 2]
    sel = tris[(zs.min(1) <= z0) & (zs.max(1) >= z0)]
    pts = []
    for a in range(3):
        p = sel[:, a]; q = sel[:, (a+1) % 3]
        da = p[:, 2]-z0; dq = q[:, 2]-z0
        cr = da*dq < 0
        if cr.any():
            t = (da[cr]/(da[cr]-dq[cr]))[:, None]
            pts.append(p[cr] + t*(q[cr]-p[cr]))
        on = np.abs(da) < 1e-9
        if on.any():
            pts.append(p[on])
    return np.concatenate(pts, 0) if pts else np.zeros((0, 3))


def rim_y(z):
    if z < -0.045:
        return 0.094
    if z < 0.030:
        return 0.086
    return None


def build_side(side):
    Ts = FT[FT[:, :, 0].mean(1)*side > 0]
    cs = np.zeros((NST, 2)); rs = np.zeros((NST, 360))
    for i, z in enumerate(stations):
        pts = sect_z(Ts, z)
        c = pts[:, :2].mean(0)
        d = pts[:, :2] - c
        cs[i] = c
        rs[i] = (d[:, 0:1]*CTH[None, :] + d[:, 1:2]*STH[None, :]).max(0) + OFF
    for _ in range(2):
        rs[1:-1] = 0.25*rs[:-2] + 0.5*rs[1:-1] + 0.25*rs[2:]
    rings = []
    for i, z in enumerate(stations):
        c = cs[i]; r = rs[i]
        ry = c[1] + r*STH
        rim = rim_y(z)
        if rim is None or ry.max() <= rim:
            a0, a1 = 270.0, 270.0 + 360.0
        else:
            ex = ry > rim
            a = 90
            while ex[a % 360]: a -= 1
            bq = 90
            while ex[bq % 360]: bq += 1
            a0 = (bq % 360); a1 = (a % 360) + 360.0
            if a1 <= a0: a1 += 360.0
        ang = np.linspace(np.deg2rad(a0), np.deg2rad(a1), MCOL)
        rr = np.interp(np.mod(ang, 2*np.pi), TH, r, period=2*np.pi)
        x = c[0] + rr*np.cos(ang); y = c[1] + rr*np.sin(ang)
        y = np.maximum(y, YFLOOR)
        # A. 收鞋头
        t = np.clip((z - TOE_Z0)/(Z1 - TOE_Z0), 0, 1)
        kx = 1.0 - TOE_NARROW*t
        x = c[0] + (x - c[0])*kx
        # B. 鞋底沿
        w = WELT_W*np.clip((WELT_Y - y)/(WELT_Y - YFLOOR), 0, 1)
        x = x + np.sign(x - c[0])*w
        rings.append(np.stack([x, y, np.full(MCOL, z)], 1))
    # 鞋头圆顶
    last = rings[-1]
    hlast = last[:, 1].max() - YFLOOR
    anchor = np.array([last[:, 0].mean(), YFLOOR + 0.45*hlast])   # v171b: 锚点抬到中高, 圆顶同时收底 -> 鞋尖圆收不锯齿
    zz = Z1
    for s, dz in zip(DOME_S, DOME_DZ):
        zz += dz
        xy = anchor + s*(last[:, :2] - anchor)
        rings.append(np.stack([xy[:, 0], xy[:, 1], np.full(MCOL, zz)], 1))
    NR = len(rings)
    V = np.concatenate(rings, 0)
    T = []
    for i in range(NR-1):
        for k in range(MCOL-1):
            a = i*MCOL + k; b_ = i*MCOL + k + 1; c = (i+1)*MCOL + k + 1; d = (i+1)*MCOL + k
            T.append((a, b_, c)); T.append((a, c, d))
    rg = rings[0]; cen = rg.mean(0).copy(); cen[2] -= 0.0008   # v171c: 后跟封口心略外凸, 去背面暗点
    ci = len(V); V = np.append(V, cen[None], 0)
    for k in range(MCOL-1):
        T.append((ci, k + 1, k))
    apex = np.array([anchor[0], anchor[1], zz + 0.0020])
    ai = len(V); V = np.append(V, apex[None], 0)
    base_i = (NR-1)*MCOL
    for k in range(MCOL-1):
        T.append((ai, base_i + k, base_i + k + 1))
    return V, np.array(T, dtype=np.int64), rings, cs


def add_quad(T, a, b_, c, d, ref, V):
    n = np.cross(V[b_] - V[a], V[c_] - V[a]) if False else np.cross(V[b_] - V[a], V[c] - V[a])
    if np.dot(n, ref) >= 0:
        T.append((a, b_, c)); T.append((a, c, d))
    else:
        T.append((a, c, b_)); T.append((a, d, c))


def build_strap(side, rings, cs, V0):
    """沿 ring8 顶部弧段的扁平矩形管; 返回 (V, T) 局部索引."""
    r8 = rings[8]
    c0 = cs[8]
    ks = list(range(STRAP_COLS[0], STRAP_COLS[1]+1))
    V = []; T = []
    for k in ks:
        p = r8[k]
        d = p[:2] - c0; d = d/(np.linalg.norm(d) + 1e-12)
        pin = p[:2] + d*STRAP_RIN; pout = p[:2] + d*STRAP_ROUT
        zc = p[2]
        V.append([pin[0], pin[1], zc - STRAP_HW])    # 0 in, z-
        V.append([pout[0], pout[1], zc - STRAP_HW])  # 1 out, z-
        V.append([pout[0], pout[1], zc + STRAP_HW])  # 2 out, z+
        V.append([pin[0], pin[1], zc + STRAP_HW])    # 3 in, z+
    V = np.array(V, dtype=np.float64)
    nc = len(ks)
    for q in range(nc-1):
        a0 = q*4; b0 = (q+1)*4
        p = V[a0:a0+4]
        d = r8[ks[q]][:2] - c0; d = d/(np.linalg.norm(d) + 1e-12)
        # 4 面: 底(-z) / 外(+d) / 顶(+z) / 内(-d)
        add_quad(T, a0+0, a0+1, b0+1, b0+0, np.array([0, 0, -1.0]), V)
        add_quad(T, a0+1, a0+2, b0+2, b0+1, np.array([d[0], d[1], 0]), V)
        add_quad(T, a0+2, a0+3, b0+3, b0+2, np.array([0, 0, 1.0]), V)
        add_quad(T, a0+3, a0+0, b0+0, b0+3, np.array([-d[0], -d[1], 0]), V)
    # 端盖
    ref0 = V[0:4].mean(0) - V[4:8].mean(0)
    add_quad(T, 0, 1, 2, 3, ref0, V)
    e = (nc-1)*4
    ref1 = V[e:e+4].mean(0) - V[e-4:e].mean(0)
    add_quad(T, e+0, e+1, e+2, e+3, ref1, V)
    return V, np.array(T, dtype=np.int64)


allV, allT, base = [], [], 0
strapV, strapT = [], []
for side in (1, -1):
    V, T, rings, cs = build_side(side)
    allV.append(V); allT.append(T + base); base += len(V)
    if STRAP_ON:
        sV, sT = build_strap(side, rings, cs, V)
        strapV.append(sV); strapT.append(sT)
shV = np.concatenate(allV); shT = np.concatenate(allT)
stV = np.concatenate(strapV) if strapV else np.zeros((0, 3)); stT = np.concatenate(strapT) if strapT else np.zeros((0, 3), dtype=np.int64)

n_sh = len(shV)
newP = np.concatenate([shV, stV])
newI = np.concatenate([shT, stT + n_sh])

fn = np.cross(newP[newI[:, 1]]-newP[newI[:, 0]], newP[newI[:, 2]]-newP[newI[:, 0]])
nn = np.zeros_like(newP)
for a in range(3):
    np.add.at(nn, newI[:, a], fn)
nl = np.linalg.norm(nn, axis=1, keepdims=True)
newN = nn/np.maximum(nl, 1e-12)

# UV: 鞋底(y<WELT_Y) cell4, 鞋面 cell5, 横带 cell4
CELL4, CELL5 = 0.28125, 0.34375
newU = np.tile([CELL5, 0.5], (len(newP), 1))
newU[:n_sh, 0] = np.where(shV[:, 1] < WELT_Y, CELL4, CELL5)
newU[n_sh:, 0] = CELL4
newJ = np.where(newP[:, 0] > 0, 97, 110).astype(np.uint8)
newJ = np.stack([newJ, np.full_like(newJ, 112), np.full_like(newJ, 112), np.full_like(newJ, 112)], 1)
newW = np.zeros((len(newP), 4)); newW[:, 0] = 1.0

print('shell %dv/%dtris  strap %dv/%dtris  total %dv/%dtris' % (len(shV), len(shT), len(stV), len(stT), len(newP), len(newI)))
print('shell bbox', np.round(shV.min(0), 4), np.round(shV.max(0), 4))
print('strap bbox', (np.round(stV.min(0), 4), np.round(stV.max(0), 4)) if len(stV) else 'none')

prP = j['meshes'][6]['primitives'][5]
prP['attributes']['POSITION'] = add_acc(newP, 5126, 'VEC3')
prP['attributes']['NORMAL'] = add_acc(newN, 5126, 'VEC3')
prP['attributes']['TEXCOORD_0'] = add_acc(newU, 5126, 'VEC2')
prP['attributes']['JOINTS_0'] = add_acc(newJ, 5121, 'VEC4')
prP['attributes']['WEIGHTS_0'] = add_acc(newW, 5126, 'VEC4')
prP['indices'] = add_acc(newI.ravel().astype(np.uint16), 5123, 'SCALAR')
print('p5 updated: %d tris' % len(newI))

js2 = json.dumps(j, separators=(',', ':')).encode('utf-8')
js2 += b' '*((4-len(js2) % 4) % 4)
bn2 = bytes(bn); bn2 += b'\x00'*((4-len(bn2) % 4) % 4)
tot = 12+8+len(js2)+8+len(bn2)
out = struct.pack('<4sII', b'glTF', 2, tot)+struct.pack('<I4s', len(js2), b'JSON')+js2 + \
      struct.pack('<I4s', len(bn2), b'BIN\x00')+bn2
open(DST, 'wb').write(out)
print('wrote %s %d B' % (DST, len(out)))