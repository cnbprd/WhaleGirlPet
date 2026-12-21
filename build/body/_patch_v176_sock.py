# -*- coding: utf-8 -*-
"""v176 sock: 白袜 tube 向下延伸 6 环，包住脚踝/脚背，填满鞋口开口（消灭鞋口露黑脚/露脚踝缝隙）.

起点 (读 v175 vrm 实测):
  - 袜 mesh12: 4992v = 2 侧 x 52 环 x 48 列; 环 r 顶点 [r*48,(r+1)*48); 侧+ 0..2495, 侧- 2496..4991.
    底环 y=0.100, 中心 (0.0922,-0.0286), 列 k 角 phi_k = atan2(z-cz, x-cx) (k0~-3.8°, k12~90.5° 前, k36~-90.5° 后).
    UV 全 (0.09375,0.5). 底环三角模式 [L0, U1, L1], [L0, U0, U1] (L=下环, U=上环).
  - 鞋壳 mesh6 p5 由 =脚+7mm 法向偏置生成; 开口环到 y~0.0855..0.0936 截止;
    袜底 y=0.100 与鞋口之间露出 6mm 段黑脚(脚踝/脚背), 侧面/后面/鞋口内还能看到更深的黑脚.
本版 (只动 mesh12 p0, 追加顶点/三角, 不改原 4992v / 原三角 / UV / 骨骼):
  - 对 body mesh0 p0 同侧脚(506 tri)在 y=0.093/0.085/0.076/0.065/0.053/0.041 + 参考行 0.100 切水平面,
    截面点按 phi 分 5° 桶取 max r, 桶间圆周插值 → 每列 phi_k 的精确轮廓半径 r_foot(k, row).
  - 网格 (row x 48 列) 上求切向 dphi/dy 叉积得外法向, 顶点 = P_foot + OFF(4mm)*N  (法向偏置, 与鞋壳同路).
  - 权重/关节沿用底环同列顶点 (W/J 逐一复制), 法向由新三角累计.
"""
import json, struct
import numpy as np

SRC = r"F:\WhaleGirlPet\3d\assets\models\whale_girl_b1_maid_v175_strap.vrm"
DST = r"F:\WhaleGirlPet\3d\assets\models\whale_girl_b1_maid_v176_sock.vrm"

NC0 = 48
YS = [0.093, 0.085, 0.076, 0.065, 0.053, 0.041]
OFF = 0.0040

b = open(SRC, 'rb').read()
jl = struct.unpack_from('<I', b, 12)[0]
j = json.loads(b[20:20+jl])
bl = struct.unpack_from('<I', b, 20+jl)[0]
B0 = b[20+jl+8:20+jl+8+bl]
CT = {5126: '<f4', 5123: '<u2', 5121: 'u1', 5125: '<u4'}
NC = {'VEC3': 3, 'VEC2': 2, 'SCALAR': 1, 'VEC4': 4}


def acc(ai):
    a = j['accessors'][ai]; bv = j['bufferViews'][a['bufferView']]
    o = bv.get('byteOffset', 0) + a.get('byteOffset', 0)
    return np.frombuffer(B0, dtype=CT[a['componentType']], count=a['count']*NC[a['type']], offset=o).reshape(a['count'], -1)


bn = bytearray(B0)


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


pr0 = j['meshes'][0]['primitives'][0]
Pb = acc(pr0['attributes']['POSITION']).astype(np.float64)
Ib = acc(pr0['indices']).ravel().astype(np.int64).reshape(-1, 3)
Tb_all = Pb[Ib]
mask_s = (Tb_all[:, :, 0] > 0.02).all(1) & (Tb_all[:, :, 1].max(1) < 0.20)
mask_m = (Tb_all[:, :, 0] < -0.02).all(1) & (Tb_all[:, :, 1].max(1) < 0.20)
Tb = {1: Tb_all[mask_s], -1: Tb_all[mask_m]}
print('body foot tris side+ %d side- %d' % (len(Tb[1]), len(Tb[-1])))


def slice_y(T, y0):
    pts = []
    for a_ in range(3):
        p_ = T[:, a_]; q_ = T[:, (a_+1) % 3]
        d1 = p_[:, 1]-y0; d2 = q_[:, 1]-y0
        cr = (d1*d2 < 0)
        if cr.any():
            t = (d1[cr]/(d1[cr]-d2[cr]))[:, None]
            pts.append((p_[cr]+t*(q_[cr]-p_[cr]))[:, [0, 2]])
    return np.concatenate(pts, 0)


NB = 72  # 5° buckets


def outline_r(pts, cx, cz, phi_q):
    dx = pts[:, 0]-cx; dz = pts[:, 1]-cz
    ph = np.degrees(np.arctan2(dz, dx)); rr = np.hypot(dx, dz)
    bi = np.floor((ph+180.0)/(360.0/NB)).astype(int) % NB
    rb = np.full(NB, np.nan)
    for b_ in range(NB):
        m = bi == b_
        if m.any():
            rb[b_] = rr[m].max()
    good = ~np.isnan(rb)
    idx = np.arange(NB)
    rb = np.interp(idx, np.concatenate([idx[good]-NB, idx[good], idx[good]+NB]),
                   np.concatenate([rb[good], rb[good], rb[good]]))
    # 桶中心角
    ang = -180.0 + (np.arange(NB)+0.5)*(360.0/NB)
    x = np.concatenate([ang-360, ang, ang+360]); y_ = np.concatenate([rb, rb, rb])
    return np.interp(phi_q, x, y_)


pr = j['meshes'][12]['primitives'][0]
P = acc(pr['attributes']['POSITION']).astype(np.float64).copy()
Nn = acc(pr['attributes']['NORMAL']).astype(np.float64).copy()
U = acc(pr['attributes']['TEXCOORD_0']).astype(np.float64).copy()
Jt = acc(pr['attributes']['JOINTS_0']).astype(np.uint8).copy()
Wt = acc(pr['attributes']['WEIGHTS_0']).astype(np.float64).copy()
I0 = acc(pr['indices']).ravel().astype(np.int64).copy()
assert len(P) == 4992 and len(Jt) == 4992, (len(P), len(Jt))

newP, newT, newU, newJ, newW = [], [], [], [], []
for side in (1, -1):
    base = 0 if side > 0 else 2496
    r0 = P[base:base+NC0]
    cx = (r0[:, 0].min()+r0[:, 0].max())/2.0
    cz = (r0[:, 2].min()+r0[:, 2].max())/2.0
    phi_k = np.degrees(np.arctan2(r0[:, 2]-cz, r0[:, 0]-cx))
    rows = [0.100] + YS  # row0 仅用于法向参考
    G = []
    for y0 in rows:
        pts = slice_y(Tb[side], y0)
        rk = outline_r(pts, cx, cz, phi_k)
        G.append(np.stack([cx+rk*np.cos(np.radians(phi_k)), np.full(NC0, y0), cz+rk*np.sin(np.radians(phi_k))], 1))
    G = np.array(G)  # (NR,48,3)
    NR = len(rows)
    # 法向: 切向 cross
    Nrm = np.zeros_like(G)
    for ri in range(NR):
        Tp = np.roll(G[ri], -1, 0) - np.roll(G[ri], 1, 0)
        Ty = G[min(ri+1, NR-1)] - G[max(ri-1, 0)]
        n = np.cross(Tp, Ty)
        n = n/np.maximum(np.linalg.norm(n, axis=1, keepdims=True), 1e-12)
        rad = G[ri] - np.array([cx, rows[ri], cz])
        sgn = np.sign((n*rad).sum(1))
        sgn[sgn == 0] = 1
        Nrm[ri] = n*sgn[:, None]
    V = G[1:] + OFF*Nrm[1:]
    # 合理性: 新环半径与袜底环比对
    for i, y0 in enumerate(YS):
        r_new = np.hypot(V[i][:, 0]-cx, V[i][:, 2]-cz)
        print('side %+d y=%.3f r %.4f..%.4f  (x %.4f..%.4f z %.4f..%.4f)' % (side, y0, r_new.min(), r_new.max(),
              V[i][:, 0].min(), V[i][:, 0].max(), V[i][:, 2].min(), V[i][:, 2].max()))
    NY = len(YS)
    v0 = len(P) + sum(len(x) for x in newP)
    VT = V.reshape(-1, 3)
    T = []
    for k in range(NC0):
        k2 = (k+1) % NC0
        T.append((v0+0*NC0+k, base+k2, v0+0*NC0+k2))
        T.append((v0+0*NC0+k, base+k, base+k2))
    for i in range(1, NY):
        for k in range(NC0):
            k2 = (k+1) % NC0
            lk = v0+i*NC0+k; lk2 = v0+i*NC0+k2; uk = v0+(i-1)*NC0+k; uk2 = v0+(i-1)*NC0+k2
            T.append((lk, uk2, lk2))
            T.append((lk, uk, uk2))
    newP.append(VT); newT.append(np.array(T, dtype=np.int64))
    newU.append(np.tile(np.array([0.09375, 0.5]), (len(VT), 1)))
    newJ.append(np.tile(Jt[base:base+NC0], (NY, 1)))
    newW.append(np.tile(Wt[base:base+NC0], (NY, 1)))
    print('side %+d: +%dv / +%d tris' % (side, len(VT), len(T)))

stP = np.concatenate(newP); stT = np.concatenate(newT); stU = np.concatenate(newU)
stJ = np.concatenate(newJ); stW = np.concatenate(newW)
n_old = len(P)
nn = np.zeros((n_old+len(stP), 3))
_PT = np.concatenate([P, stP])
fn = np.cross(_PT[stT[:, 1]]-_PT[stT[:, 0]], _PT[stT[:, 2]]-_PT[stT[:, 0]])
for a in range(3):
    np.add.at(nn, stT[:, a], fn)
nn = nn[n_old:]
stN = nn/np.maximum(np.linalg.norm(nn, axis=1, keepdims=True), 1e-12)
assert stT.max() < n_old+len(stP) and stT.min() >= 0

allP = np.concatenate([P, stP]); allN = np.concatenate([Nn, stN]); allU = np.concatenate([U, stU])
allJ = np.concatenate([Jt, stJ]); allW = np.concatenate([Wt, stW])
allI = np.concatenate([I0, stT.ravel()])
print('total verts %d tris %d' % (len(allP), len(allI)//3))
print('sock ext bbox', np.round(stP.min(0), 4), np.round(stP.max(0), 4))

pr['attributes']['POSITION'] = add_acc(allP, 5126, 'VEC3')
pr['attributes']['NORMAL'] = add_acc(allN, 5126, 'VEC3')
pr['attributes']['TEXCOORD_0'] = add_acc(allU, 5126, 'VEC2')
pr['attributes']['JOINTS_0'] = add_acc(allJ, 5121, 'VEC4')
pr['attributes']['WEIGHTS_0'] = add_acc(allW, 5126, 'VEC4')
pr['indices'] = add_acc(allI.astype(np.uint16), 5123, 'SCALAR')

js2 = json.dumps(j, separators=(',', ':')).encode('utf-8')
js2 += b' '*((4-len(js2) % 4) % 4)
bn2 = bytes(bn); bn2 += b'\x00'*((4-len(bn2) % 4) % 4)
tot = 12+8+len(js2)+8+len(bn2)
out = struct.pack('<4sII', b'glTF', 2, tot)+struct.pack('<I4s', len(js2), b'JSON')+js2 + \
      struct.pack('<I4s', len(bn2), b'BIN\x00')+bn2
open(DST, 'wb').write(out)
print('wrote %s %d B' % (DST, len(out)))