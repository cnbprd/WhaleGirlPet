# -*- coding: utf-8 -*-
"""v177 collar: 鞋壳重建为统一角度栅格（消除 ring1..7 的重新采样扭曲 = 踝部两翼/后跟结）.

起点 (读 v176 vrm 实测):
  - 鞋壳 mesh6 p5 前 1300v/2520tri: 15 站 x 36 列(ring0..14, z -0.0915..0.1460 等距) + 3 圆顶环 + 2 封口点(每侧 650v).
  - 旧生成 (v171 _patch_v171_shoe2.py build_side): 被 rim 截断的环把 36 列重新均分到"剩余弧"上:
      ring0 k0 在 -90°(底), ring1 k0 在 131.6°/k35 48.3°, ring2 136.3/43.2, ring3 137.8/41.3 ... ring7 127.5/54.6,
      ring8 起为整圈 linspace(270,630) -> k0 回到底部 270°.
    列号在 ring7->ring8 (跨 138°) 与 ring0->ring1 (跨 138°) 处整圈错位 -> 带状面扭转成"踝侧两翼"和后跟结/暗点.
本版 (只重写 p5 前 1300v 的 POSITION/NORMAL; 顶点数/顺序/索引/UV/关节/权重/横带(1300..1491) 全不动):
  - 所有环共用同一绝对角度栅格 alpha_k = 270° + 10°*k (k0=底, k9=+x 侧, k18=顶, k27=-x 侧).
  - 每站仍按脚截面 (body 连通域 10..13 = 脚) 求中心 c 与径向 r(theta)+OFF(7mm) (与 v171 同法, 同 15 站, 同平滑);
  - 若该站圆顶超过 rim_y(z) (z<-0.045: 0.094; z<0.030: 0.086): 求圆与 y=rim 的左右交点 phi_r(in 0..90)/phi_l(in 90..180),
    栅格角落在 (phi_r,phi_l) 内的列夹到较近端点 -> 多余列重合在 rim 点上(退化四边形=零面积), 顶部开口保持开放;
  - ring8..14 原本就是整圈 270+10k 栅格 -> 几何与旧版逐点一致; 圆顶/封口沿用旧构造(ring14/ring0 未变).
"""
import json, struct
import numpy as np
from scipy.sparse import coo_matrix
from scipy.sparse.csgraph import connected_components

SRC = r"F:\WhaleGirlPet\3d\assets\models\whale_girl_b1_maid_v176_sock.vrm"
DST = r"F:\WhaleGirlPet\3d\assets\models\whale_girl_b1_maid_v177_collar.vrm"
OFF = 0.0070
YFLOOR = 0.015
NST = 15
MCOL = 36
Z0, Z1 = -0.0915, 0.146
DOME_S = (0.80, 0.56, 0.28)
DOME_DZ = (0.0030, 0.0030, 0.0030)
stations = np.linspace(Z0, Z1, NST)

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


# ---- foot triangles of body (same as v171) ----
p0 = j['meshes'][0]['primitives'][0]
PB = acc(p0['attributes']['POSITION']).astype(np.float64)
IB = acc(p0['indices']).ravel().reshape(-1, 3)
nB = len(PB)
gB = coo_matrix((np.ones(len(IB)*3), (np.concatenate([IB[:, 0], IB[:, 1], IB[:, 2]]),
                                     np.concatenate([IB[:, 1], IB[:, 2], IB[:, 0]]))), shape=(nB, nB))
ncB, labB = connected_components(gB, directed=False)
FOOT = np.isin(labB, [10, 11, 12, 13])
FT = PB[IB[FOOT[IB].all(1)]]
TH = np.linspace(0, 2*np.pi, 360, endpoint=False)
CTH, STH = np.cos(TH), np.sin(TH)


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
        return 0.072
    if z < 0.030:
        return 0.066
    return None


AG = 270.0 + 10.0*np.arange(MCOL)  # 统一绝对角度栅格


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
        rim = rim_y(z)
        ang = np.deg2rad(AG)
        rr = np.interp(np.mod(ang, 2*np.pi), TH, r, period=2*np.pi)
        x = c[0] + rr*np.cos(ang); y = c[1] + rr*np.sin(ang)
        if rim is not None and y.max() > rim:
            th = np.deg2rad(np.arange(0, 360, 1.0))
            rth = np.interp(th, TH, r, period=2*np.pi)
            yy = c[1] + rth*np.sin(th)
            over = yy > rim
            if over.any():
                a = 90
                while over[a % 360]:
                    a -= 1
                bb = 90
                while over[bb % 360]:
                    bb += 1

                def yat(t):
                    return c[1] + np.interp(np.deg2rad(t) % (2*np.pi), TH, r, period=2*np.pi)*np.sin(np.deg2rad(t))
                y0, y1 = yat(a), yat(a+1); phi_r = a + (rim-y0)/(y1-y0)
                y0, y1 = yat(bb-1), yat(bb); phi_l = (bb-1) + (rim-y0)/(y1-y0)
                span = phi_l - phi_r
                ncl = 0
                for k in range(MCOL):
                    d_ = (AG[k]-phi_r) % 360.0
                    if d_ < span:
                        pa = phi_r if d_ <= span-d_ else phi_l
                        ar = np.deg2rad(pa % 360.0)
                        r2 = np.interp(ar, TH, r, period=2*np.pi)
                        x[k] = c[0] + r2*np.cos(ar); y[k] = c[1] + r2*np.sin(ar)
                        ncl += 1
                print('  z%.4f rim %.3f gap %6.1f..%6.1f span %5.1f  clamped %d cols' % (z, rim, phi_r % 360, phi_l % 360, span, ncl))
        y = np.maximum(y, YFLOOR)
        rings.append(np.stack([x, y, np.full(MCOL, z)], 1))
    last = rings[-1]
    hlast = last[:, 1].max() - YFLOOR
    anchor = np.array([last[:, 0].mean(), YFLOOR + 0.45*hlast])
    zz = Z1
    for s_, dz in zip(DOME_S, DOME_DZ):
        zz += dz
        xy = anchor + s_*(last[:, :2] - anchor)
        rings.append(np.stack([xy[:, 0], xy[:, 1], np.full(MCOL, zz)], 1))
    NR = len(rings)
    V = np.concatenate(rings, 0)
    rg = rings[0]; cen = rg.mean(0).copy(); cen[2] -= 0.0008
    V = np.append(V, cen[None], 0)
    apex = np.array([anchor[0], anchor[1], zz + 0.0020])
    V = np.append(V, apex[None], 0)
    assert len(V) == 650, len(V)
    return V, rings


newP = []
for side in (1, -1):
    V, rings = build_side(side)
    newP.append(V)
newP = np.concatenate(newP, 0)

pr = j['meshes'][6]['primitives'][5]
P = acc(pr['attributes']['POSITION']).astype(np.float64).copy()
Nn = acc(pr['attributes']['NORMAL']).astype(np.float64).copy()
I = acc(pr['indices']).ravel().astype(np.int64).copy()
print('p5 verts', len(P), 'tris', len(I)//3)
d_old_new = np.linalg.norm(P[:1300]-newP, axis=1)
print('delta old->new: max %.4f mean %.4f  unchanged(<1e-6): %d' % (d_old_new.max(), d_old_new.mean(), (d_old_new < 1e-6).sum()))
for r in range(15):
    dd = d_old_new[r*36:(r+1)*36].max()
    dd2 = np.linalg.norm(P[650+r*36:650+(r+1)*36]-newP[650+r*36:650+(r+1)*36], axis=1).max()
    print('  ring%2d side+ maxdelta %.5f  side- maxdelta %.5f' % (r, dd, dd2))

P2 = P.copy()
for off in (0, 650):
    P2[off+36:off+288] = newP[off+36:off+288]   # 只换 ring1..7; ring0(后跟小圆/封口)与 ring8..14(整圈, 已同栅格) 保持原样
    print('side off', off, 'rings1-7 replaced, maxdelta %.4f' % np.linalg.norm(P[off+36:off+288]-newP[off+36:off+288], axis=1).max())
# 重算法向: 用 p5 原索引里引用 <1300 的三角(即原壳 2520 tri)
T = I.reshape(-1, 3)
m = (T < 1300).all(1)
print('shell tris', m.sum())
fn = np.cross(P2[T[m, 1]]-P2[T[m, 0]], P2[T[m, 2]]-P2[T[m, 0]])
nn = np.zeros((1492, 3))
for a in range(3):
    np.add.at(nn, T[m, a], fn)
nn[:1300] = nn[:1300]/np.maximum(np.linalg.norm(nn[:1300], axis=1, keepdims=True), 1e-12)
N2 = Nn.copy(); N2[:1300] = nn[:1300]

pr['attributes']['POSITION'] = add_acc(P2, 5126, 'VEC3')
pr['attributes']['NORMAL'] = add_acc(N2, 5126, 'VEC3')

# 打开鞋喉: ring7(新, 夹到 rim 的列 k11..25) -> ring8 band 的 cells 11..25 是覆盖鞋喉的扇面, 删掉(每侧 15 cell = 30 tri)
T = I.reshape(-1, 3)
drop = []
for side, off in enumerate((0, 1260)):   # tri 偏移: 每侧 1260 tri (17 band x 70 + 35 跟盖 + 35 头尖)
    base_t = off + 7*70
    for k in range(11, 26):
        drop += [base_t + 2*k, base_t + 2*k + 1]
    for t in (base_t + 2*11, base_t + 2*25 + 1):
        v = T[t]
        print('  chk side%d band7 tri%d verts %s (ring %s)' % (side, t, v.tolist(), [int(x % 650)//36 for x in v]))
keep = np.ones(len(T), bool); keep[drop] = False
print('drop %d tris; remaining %d' % (len(drop), keep.sum()))
pr['indices'] = add_acc(T[keep].ravel().astype(np.uint16), 5123, 'SCALAR')
print('p5 tris now', int(keep.sum()))

js2 = json.dumps(j, separators=(',', ':')).encode('utf-8')
js2 += b' '*((4-len(js2) % 4) % 4)
bn2 = bytes(bn); bn2 += b'\x00'*((4-len(bn2) % 4) % 4)
tot = 12+8+len(js2)+8+len(bn2)
out = struct.pack('<4sII', b'glTF', 2, tot)+struct.pack('<I4s', len(js2), b'JSON')+js2 + \
      struct.pack('<I4s', len(bn2), b'BIN\x00')+bn2
open(DST, 'wb').write(out)
print('wrote %s %d B' % (DST, len(out)))