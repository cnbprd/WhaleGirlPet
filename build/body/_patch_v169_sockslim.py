# -*- coding: utf-8 -*-
"""v169 sockslim: 长袜筒从 "椭圆包络+20mm" 改为 "真实截面凸包 + 4mm" 贴体重建.

诊断 (读 v168 / v169 中间产物实测):
  - 腿皮肤 c5/c7 真实踝围 y=0.13: x[0.063,0.121] z[-0.081,0.000] (rx 0.029, rz 0.040);
    y=0.25: x[0.062,0.129] z[-0.090,-0.005] (rx 0.0335, rz 0.0425).
  - v168 袜筒 ring0 0.0531x0.0667 → ring5 0.0665x0.0709, 近腿围 2 倍: (a) ring0 窗口 <5 点
    触发 "最近 12 点" 回退把小 腿点拉进来, (b) ±35mm 窗口 + 椭圆盒 (max|x-cx|, max|z-cz|)
    在 45° 方向比截面角点少 16mm, 只能靠 20mm 余量兜住.
  - 第一版改为 "窗口顶点支撑函数" ±16.8mm: 腿网格环距约 40mm, 多数环窗口内 0~3 点,
    回退 "最近 6 点" 后凸包偏小 → 渲染腿部大片皮肤穿出 (v169s_legs_sheet).
  - 本版: 对每个袜子环高 y 求 "腿/脚皮肤三角形 ∩ 水平面 y" 的精确交线段点集,
    以其凸包方向支撑 r_k = max (p-c)·u_k 作为该环半径 (+4mm), 逐环线性三角面
    与皮肤三角面同构 → 中间高度也保证包含.
"""
import json, struct
import numpy as np
from scipy.spatial import cKDTree
from scipy.sparse import coo_matrix
from scipy.sparse.csgraph import connected_components

SRC = r"F:\WhaleGirlPet\3d\assets\models\whale_girl_b1_maid_v168_stocking.vrm"
DST = r"F:\WhaleGirlPet\3d\assets\models\whale_girl_b1_maid_v169_sockslim.vrm"
NCOL = 48
NROW = 52
Y0, Y1 = 0.100, 0.955
MARGIN = 0.0040
DY = (Y1 - Y0) / (NROW - 1)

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


prB = j['meshes'][0]['primitives'][0]
PB = acc(prB['attributes']['POSITION']).astype(np.float64)
JB = acc(prB['attributes']['JOINTS_0'])
WB = acc(prB['attributes']['WEIGHTS_0']).astype(np.float64)
IB = acc(prB['indices']).ravel().reshape(-1, 3)
gB = coo_matrix((np.ones(len(IB)*3), (np.concatenate([IB[:, 0], IB[:, 1], IB[:, 2]]),
                                      np.concatenate([IB[:, 1], IB[:, 2], IB[:, 0]]))), shape=(len(PB), len(PB)))
ncB, labB = connected_components(gB, directed=False)
LEG = np.isin(labB, [5, 7])
SKIN_ALL = np.isin(labB, [5, 7, 10, 11, 12, 13])
Tmask = SKIN_ALL[IB].all(1)
TB = PB[IB[Tmask]]          # (m,3,3) 皮肤三角形
print('skin tris', len(TB), 'leg verts', int(LEG.sum()))

TH = 2*np.pi*np.arange(NCOL)/NCOL
UX, UZ = np.cos(TH), np.sin(TH)
levels = np.linspace(Y0, Y1, NROW)


def section_pts(tris, y):
    """triangles ∩ plane y -> (k,3) 点集"""
    ys = tris[:, :, 1]
    lo = ys.min(1); hi = ys.max(1)
    sel = tris[(lo <= y) & (hi >= y)]
    pts = []
    for a in range(3):
        p = sel[:, a]; q = sel[:, (a+1) % 3]
        da = p[:, 1]-y; dq = q[:, 1]-y
        cr = (da*dq < 0)
        if cr.any():
            t = (da[cr]/(da[cr]-dq[cr]))[:, None]
            pts.append(p[cr] + t*(q[cr]-p[cr]))
        on = np.abs(da) < 1e-9
        if on.any():
            pts.append(p[on])
    return np.concatenate(pts, 0) if pts else np.zeros((0, 3))


P_new, UV_new, IDX = [], [], []
RING = {}
for side in (1, -1):
    Ts = TB[(TB[:, :, 0] > 0).all(1)] if side > 0 else TB[(TB[:, :, 0] < 0).all(1)]
    cen = np.zeros((NROW, 2)); rad = np.zeros((NROW, NCOL))
    secs = []
    for i, y in enumerate(levels):
        sp = section_pts(Ts, y)
        secs.append(sp[:, [0, 2]])
        cen[i] = ((sp[:, 0].min()+sp[:, 0].max())/2, (sp[:, 2].min()+sp[:, 2].max())/2)
    rc = cen.copy(); k = np.array([1, 2, 1], dtype=float)/4.0
    for _ in range(2):
        cen = np.stack([np.convolve(np.pad(cen[:, c], 1, mode='edge'), k, mode='valid') for c in range(2)], 1)
    for i in range(NROW):
        p2 = secs[i] - cen[i]
        rad[i] = (p2[:, 0:1]*UX[None, :] + p2[:, 1:2]*UZ[None, :]).max(0)
    raw = rad.copy()
    for _ in range(2):
        rad = np.maximum(np.stack([np.convolve(np.pad(rad[:, c], 1, mode='edge'), k, mode='valid') for c in range(NCOL)], 1), raw)
    rad = rad + MARGIN
    rad[-3:] += 0.002
    RING[side] = (cen, rad)

    base = len(P_new)
    for i in range(NROW):
        cx, cz = cen[i]; y = levels[i]
        for kk in range(NCOL):
            P_new.append((cx + rad[i, kk]*UX[kk], y, cz + rad[i, kk]*UZ[kk]))
            UV_new.append((0.09375, 0.5))
    for i in range(NROW-1):
        for kk in range(NCOL):
            a0 = base + i*NCOL + kk; a1 = base + i*NCOL + (kk+1) % NCOL
            b0 = a0 + NCOL; b1 = a1 + NCOL
            IDX.append((a0, b1, a1)); IDX.append((a0, b0, b1))

P_new = np.array(P_new, dtype=np.float64)
UV_new = np.array(UV_new, dtype=np.float64)
IDX = np.array(IDX, dtype=np.uint32)

# 法线: 邻列 x 邻环 叉积, 朝外
N_new = np.zeros_like(P_new)
for s in (1, -1):
    sel = np.where(np.sign(P_new[:, 0]) == s)[0]
    G = P_new[sel].reshape(NROW, NCOL, 3)
    dth = np.roll(G, -1, 1) - np.roll(G, 1, 1)
    dyv = np.concatenate([G[1:2]-G[0:1], G[2:]-G[:-2], G[-1:]-G[-2:-1]], 0)
    nn = np.cross(dyv, dth)
    nn /= (np.linalg.norm(nn, axis=2, keepdims=True) + 1e-12)
    # 注意: 环中心 (bbox 中点) 在踝/膝等凹截面处可能落在截面凸包外, 不能拿它判定朝外;
    # 直接用 "邻列 x 邻环" 叉积 (CCW 环 + 环序 y 递增 => 天然朝外), 仅退化的个别点回落径向.
    gm = G.mean(1, keepdims=True)
    outm = G - gm; outm[:, :, 1] = 0
    outm /= (np.linalg.norm(outm, axis=2, keepdims=True) + 1e-12)
    dm = (nn*outm).sum(2)
    bad = dm < 0.15
    ctr = RING[s][0]
    rad_dir = G - np.stack([np.repeat(ctr[:, 0:1], NCOL, 1), np.zeros((NROW, NCOL)), np.repeat(ctr[:, 1:2], NCOL, 1)], 2)
    rad_dir /= (np.linalg.norm(rad_dir, axis=2, keepdims=True) + 1e-12)
    nn = np.where(bad[:, :, None], rad_dir, nn)
    dm2 = (nn*outm).sum(2)
    print('side %d normal outward frac %.3f  min dot %.2f  fallback %d' % (s, float((dm2 > 0).mean()), float(dm2.min()), int(bad.sum())))
    N_new[sel] = nn.reshape(-1, 3)

# 权重
J_new = np.zeros((len(P_new), 4), dtype=np.uint8)
W_new = np.zeros((len(P_new), 4), dtype=np.float64)
for s in (1, -1):
    sel = np.where(np.sign(P_new[:, 0]) == s)[0]
    m = LEG & ((PB[:, 0]*s) > 0)
    tr = cKDTree(PB[m]); tj, tw = JB[m], WB[m]
    d, kk = tr.query(P_new[sel], k=4)
    w = 1.0/np.maximum(d, 2e-3); w /= w.sum(1, keepdims=True)
    for n, i in enumerate(sel):
        aw = {}
        for a in range(4):
            for c in range(4):
                jj = int(tj[kk[n, a], c]); ww = tw[kk[n, a], c]*w[n, a]
                if ww > 1e-4:
                    aw[jj] = aw.get(jj, 0.0) + ww
        top = sorted(aw.items(), key=lambda kv: -kv[1])[:4]
        ssum = sum(v for _, v in top)
        for c, (jj, ww) in enumerate(top):
            J_new[i, c] = jj; W_new[i, c] = ww/ssum


# ---- 自检: 皮肤三角形截面点是否穿出袜面 ----
def chord_r(rad_i, rad_i1, ft, k0, ka):
    r0 = rad_i[k0]*(1-ft) + rad_i1[k0]*ft
    r1 = rad_i[(k0+1) % NCOL]*(1-ft) + rad_i1[(k0+1) % NCOL]*ft
    # 弦: 两列点连线在角 ka 处的径向距离
    a0 = 2*np.pi*k0/NCOL; a1 = a0 + 2*np.pi/NCOL; aa = a0 + ka*(2*np.pi/NCOL)
    return r0*r1*np.sin(a1-a0)/(r0*np.sin(a1-aa) + r1*np.sin(aa-a0))


def check(cv, tag):
    bad = 0; vmax = 0.0; worst = None
    for side, (cen, rad) in RING.items():
        q = cv[(cv[:, 0]*side > 0)]
        t = (q[:, 1]-Y0)/DY
        ok = (t >= 0) & (t <= NROW-1)
        q = q[ok]; t = t[ok]
        i0 = np.clip(np.floor(t).astype(int), 0, NROW-2); ft = t - i0
        cx = cen[i0, 0]*(1-ft) + cen[i0+1, 0]*ft
        cz = cen[i0, 1]*(1-ft) + cen[i0+1, 1]*ft
        dx = q[:, 0]-cx; dz = q[:, 2]-cz
        ang = np.mod(np.arctan2(dz, dx), 2*np.pi)
        kf = ang/(2*np.pi)*NCOL; k0 = np.floor(kf).astype(int) % NCOL; ka = kf - np.floor(kf)
        d = np.hypot(dx, dz)
        for n in range(len(q)):
            rl = chord_r(rad[i0[n]], rad[i0[n]+1], ft[n], k0[n], ka[n])
            v = d[n]-rl
            if v > 0:
                bad += 1
                if v > vmax:
                    vmax = v; worst = q[n]
    print('[%s] outside n=%d max=%.2f mm %s' % (tag, bad, vmax*1000, ('' if worst is None else 'at %s' % np.round(worst, 3))))
    return bad, vmax*1000


check(PB[SKIN_ALL], 'skin verts')
CP = np.concatenate([section_pts(TB, y) for y in np.linspace(Y0, Y1, 86)])
check(CP, 'section pts 86 levels')

print('new verts %d tris %d' % (len(P_new), len(IDX)))
for i in (0, 3, 8, 20, 35, 51):
    cx, cz = RING[1][0][i]; r = RING[1][1][i]
    print('ring%02d y=%.4f cx=%.4f cz=%.4f w=%.1fmm d=%.1fmm' % (i, levels[i], cx, cz, (r[0]+r[12])*1000, (r[6]+r[18])*1000))

prS = j['meshes'][12]['primitives'][0]
prS['attributes']['POSITION'] = add_acc(P_new, 5126, 'VEC3')
prS['attributes']['NORMAL'] = add_acc(N_new, 5126, 'VEC3')
prS['attributes']['TEXCOORD_0'] = add_acc(UV_new, 5126, 'VEC2')
prS['attributes']['JOINTS_0'] = add_acc(J_new, 5121, 'VEC4')
prS['attributes']['WEIGHTS_0'] = add_acc(W_new, 5126, 'VEC4')
prS['indices'] = add_acc(IDX.ravel().astype(np.uint16), 5123, 'SCALAR')

js2 = json.dumps(j, separators=(',', ':')).encode('utf-8')
js2 += b' '*((4-len(js2) % 4) % 4)
bn2 = bytes(bn); bn2 += b'\x00'*((4-len(bn2) % 4) % 4)
tot = 12+8+len(js2)+8+len(bn2)
out = struct.pack('<4sII', b'glTF', 2, tot)+struct.pack('<I4s', len(js2), b'JSON')+js2 + \
      struct.pack('<I4s', len(bn2), b'BIN\x00')+bn2
open(DST, 'wb').write(out)
print('wrote %s %d B' % (DST, len(out)))