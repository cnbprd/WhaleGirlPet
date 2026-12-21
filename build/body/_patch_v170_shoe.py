# -*- coding: utf-8 -*-
"""v170 shoe: 重做鞋帮 —— 鞋壳(鞋跟杯/侧墙/包头/平底/鞋头圆顶) + 保留玛丽珍横带.

诊断 (读 v169sockslim.vrm 实测):
  - mesh6 p5 鞋 = 248v/392tri: c0/c1 左右鞋体各 82v/160tri 是沿 z 8 环的空心"胶囊",
    正面看鞋面是个深色椭圆洞, 鞋底 y 0.0474 在脚底(0.015)之上 32mm, 脚皮肤在鞋外露出.
  - mesh0 p0 脚皮肤 c10..c13 = 844tri/508v, x 0.051..0.139, y 0.015..0.1419, z -0.092..0.149.
  - 鞋 UV 恒 (0.34375,0.5) = MaidPalette cell5 (13,16,22); JOINTS 鞋体=97(x>0)/110(x<0) 权重 1.

本版:
  A. 不追加袜脚(实测 -x 侧袜脚即使壳外 15mm 仍渲染在壳前, 左右数据镜像对称, 判为引擎侧问题);
     脚背露出部分由袜筒(y>=0.100) + 鞋口(0.086/0.094) 遮住.
  B. 鞋壳重建(替换 c0/c1): 沿 z 15 站(Z0 -0.094 .. Z1 0.146), 每站对 "脚皮肤三角形 ∩ 平面 z=z_i"
     求交 -> 质心 c, 360 方向支撑 r(θ)+OFF(7mm); r 沿站做 2 遍 [1,2,1] 平滑.
     鞋口: z<-0.045 裁到 y<=0.094 (后跟杯), -0.045<=z<0.030 裁到 y<=0.086 (低口),
     z>=0.030 不裁 (包头). 每站沿 "含底(270°)的允许弧" 采 36 列.
     鞋头: Z1 之后追加 3 个圆顶环(绕 (cx, YFLOOR) 锚点等比收缩 0.80/0.56/0.28, 每环 +3mm z)
     + 顶点扇形封口; 后跟 Z0 处质心扇形封口. 底 y 夹到 0.015 (YFLOOR).
  C. 玛丽珍横带 c2..c7 保留并下移 19.5mm / 向鞋中心平移 11mm, 贴到新鞋口上.
"""
import json, struct
import numpy as np
from scipy.sparse import coo_matrix
from scipy.sparse.csgraph import connected_components

SRC = r"F:\WhaleGirlPet\3d\assets\models\whale_girl_b1_maid_v169_sockslim.vrm"
DST = r"F:\WhaleGirlPet\3d\assets\models\whale_girl_b1_maid_v170_shoe.vrm"
OFF = 0.0070       # 鞋壳离线(在脚皮肤外侧 7mm)
YFLOOR = 0.015     # 鞋底(与原脚底同高, 不改总身高)
NST = 15
MCOL = 36
Z0, Z1 = -0.0915, 0.146
DOME_S = (0.80, 0.56, 0.28)
DOME_DZ = (0.0030, 0.0030, 0.0030)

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


# ================= A. 脚皮肤诊断 =================
p0 = j['meshes'][0]['primitives'][0]
PB = acc(p0['attributes']['POSITION']).astype(np.float64)
IB = acc(p0['indices']).ravel().reshape(-1, 3)
gB = coo_matrix((np.ones(len(IB)*3), (np.concatenate([IB[:, 0], IB[:, 1], IB[:, 2]]),
                                      np.concatenate([IB[:, 1], IB[:, 2], IB[:, 0]]))), shape=(len(PB), len(PB)))
ncB, labB = connected_components(gB, directed=False)
FOOT = np.isin(labB, [10, 11, 12, 13])
prS = j['meshes'][12]['primitives'][0]
SI = acc(prS['indices']).ravel().reshape(-1, 3).astype(np.int64)
print('sock prim kept: %d verts %d tris' % (len(acc(prS['attributes']['POSITION'])), len(SI)))

# ================= B. 鞋壳重建 =================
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


FT = PB[IB[FOOT[IB].all(1)]]           # (844,3,3) 脚皮肤三角形
TH = np.linspace(0, 2*np.pi, 360, endpoint=False)
CTH, STH = np.cos(TH), np.sin(TH)
stations = np.linspace(Z0, Z1, NST)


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
    cs[:, 0] = 0.25*cs[:-2, 0] + 0.5*cs[1:-1, 0] + 0.25*cs[2:, 0] if False else cs[:, 0]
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
        rings.append(np.stack([x, y, np.full(MCOL, z)], 1))
    # 鞋头圆顶: 绕 (cx_last, YFLOOR) 锚点收缩
    last = rings[-1]
    anchor = np.array([last[:, 0].mean(), YFLOOR])
    zz = Z1
    for s, dz in zip(DOME_S, DOME_DZ):
        zz += dz
        xy = anchor + s*(last[:, :2] - anchor)
        rings.append(np.stack([xy[:, 0], xy[:, 1], np.full(MCOL, zz)], 1))
    NR = len(rings)
    V = np.concatenate(rings, 0)                               # NR*MCOL
    T = []
    for i in range(NR-1):
        for k in range(MCOL-1):
            a = i*MCOL + k; b_ = i*MCOL + k + 1; c = (i+1)*MCOL + k + 1; d = (i+1)*MCOL + k
            T.append((a, b_, c)); T.append((a, c, d))
    # 后跟封口(Z0 环质心扇形)
    rg = rings[0]; cen = rg.mean(0)
    ci = len(V); V = np.append(V, cen[None], 0)
    for k in range(MCOL-1):
        a = k; b_ = k + 1
        T.append((ci, b_, a))
    # 鞋头顶点扇形
    apex_y = YFLOOR + (last[:, 1].max() - YFLOOR)*0.18
    apex = np.array([anchor[0], apex_y, zz + 0.0020])
    ai = len(V); V = np.append(V, apex[None], 0)
    base_i = (NR-1)*MCOL
    for k in range(MCOL-1):
        a = base_i + k; b_ = base_i + k + 1
        T.append((ai, a, b_))
    V = np.array(V, dtype=np.float64)
    T = np.array(T, dtype=np.int64)
    return V, T


allV, allT, base = [], [], 0
for side in (1, -1):
    V, T = build_side(side)
    allV.append(V); allT.append(T + base); base += len(V)
shV = np.concatenate(allV); shT = np.concatenate(allT)

# 法线: 面法线面积加权
fn = np.cross(shV[shT[:, 1]]-shV[shT[:, 0]], shV[shT[:, 2]]-shV[shT[:, 0]])
shN = np.zeros_like(shV)
for a in range(3):
    np.add.at(shN, shT[:, a], fn)
shN /= (np.linalg.norm(shN, axis=1, keepdims=True) + 1e-12)
print('shell verts %d tris %d' % (len(shV), len(shT)))

# 重索引旧鞋 prim 的横带
prP = j['meshes'][6]['primitives'][5]
OP = acc(prP['attributes']['POSITION']).astype(np.float64)
OU = acc(prP['attributes']['TEXCOORD_0']).astype(np.float64)
OJ = acc(prP['attributes']['JOINTS_0']).astype(np.uint8)
OW = acc(prP['attributes']['WEIGHTS_0']).astype(np.float64)
OI = acc(prP['indices']).ravel().reshape(-1, 3)
gP = coo_matrix((np.ones(len(OI)*3), (np.concatenate([OI[:, 0], OI[:, 1], OI[:, 2]]),
                                      np.concatenate([OI[:, 1], OI[:, 2], OI[:, 0]]))), shape=(len(OP), len(OP)))
nP, labP = connected_components(gP, directed=False)
KEEP = np.zeros(len(OP), dtype=bool)   # v170c: 横带在新鞋口上成"耳片"悬空 -> 整体弃用
ktris = OI[KEEP[OI].all(1)]
kv = np.unique(ktris)
kmap = -np.ones(len(OP), dtype=np.int64); kmap[kv] = np.arange(len(kv))
print('straps kept verts %d tris %d' % (len(kv), len(ktris)))

shJ = np.where(shV[:, 0] > 0, 97, 110).astype(np.uint8)
shJ = np.stack([shJ, np.full_like(shJ, 112), np.full_like(shJ, 112), np.full_like(shJ, 112)], 1)
shW = np.zeros((len(shV), 4)); shW[:, 0] = 1.0
shU = np.tile([0.34375, 0.5], (len(shV), 1))

n_sh = len(shV)
# 横带旧坐标(y 0.098..0.107, x 0.0345..0.1268)在新鞋口(y 0.086)上方悬空 -> 下移 19.5mm 并向鞋中心平移 11mm
strV = OP[kv].copy()
strV[:, 1] -= 0.0195
strV[:, 0] += np.where(strV[:, 0] > 0, 0.011, -0.011)
newP = np.concatenate([shV, strV])
newN = np.concatenate([shN, np.zeros((len(kv), 3))])
newU = np.concatenate([shU, OU[kv]])
newJ = np.concatenate([shJ, OJ[kv]])
newW = np.concatenate([shW, OW[kv]])
newI = np.concatenate([shT, kmap[ktris] + n_sh])
# 横带法线: 面法线累加(鞋壳沿用自身累加结果)
fn2 = np.cross(newP[newI[:, 1]]-newP[newI[:, 0]], newP[newI[:, 2]]-newP[newI[:, 0]])
nn2 = np.zeros_like(newP)
for a in range(3):
    np.add.at(nn2, newI[:, a], fn2)
nl = np.linalg.norm(nn2, axis=1, keepdims=True)
newN = np.where(nl > 1e-12, nn2/np.maximum(nl, 1e-12), newN)

prP['attributes']['POSITION'] = add_acc(newP, 5126, 'VEC3')
prP['attributes']['NORMAL'] = add_acc(newN, 5126, 'VEC3')
prP['attributes']['TEXCOORD_0'] = add_acc(newU, 5126, 'VEC2')
prP['attributes']['JOINTS_0'] = add_acc(newJ, 5121, 'VEC4')
prP['attributes']['WEIGHTS_0'] = add_acc(newW, 5126, 'VEC4')
prP['indices'] = add_acc(newI.ravel().astype(np.uint16), 5123, 'SCALAR')
print('shoe prim: %d -> %d verts, %d -> %d tris' % (len(OP), len(newP), len(OI), len(newI)))
print('shell bbox', np.round(shV.min(0), 4), np.round(shV.max(0), 4))

js2 = json.dumps(j, separators=(',', ':')).encode('utf-8')
js2 += b' '*((4-len(js2) % 4) % 4)
bn2 = bytes(bn); bn2 += b'\x00'*((4-len(bn2) % 4) % 4)
tot = 12+8+len(js2)+8+len(bn2)
out = struct.pack('<4sII', b'glTF', 2, tot)+struct.pack('<I4s', len(js2), b'JSON')+js2 + \
      struct.pack('<I4s', len(bn2), b'BIN\x00')+bn2
open(DST, 'wb').write(out)
print('wrote %s %d B' % (DST, len(out)))