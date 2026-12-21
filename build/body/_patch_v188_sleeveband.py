# -*- coding: utf-8 -*-
"""v188 sleeveband: 立绘袖端（ref_front_torso.png）白袖口前有一圈藏青底金纹饰带。
实测 v187：m6 p0 里关节 49 的上臂袖筒到 x≈0.34 止，之后是悬垂钟形袖腹（y1.25..1.36 / z 到 0.137），
前臂轴 (y1.3954, z−0.0278) 上 x 0.36..0.434 是裸露皮肤（半径 0.026→0.022），x0.434 起是 v182/v185 白袖口（含金线）。
本版在 m6 p0 末尾追加一圈「藏青底金纹饰带」贴前臂：x 0.404..0.434，13 环 × 28 列：
  - 截面沿用 v182 前臂椭圆表（XT 0.425/0.444/0.463/0.479，AT 0.0233/0.0208/0.0183/0.0167，BT 0.0282/0.0265/0.0247/0.0234）线性外推 x<0.425 段，a=interp+t, b=interp+t；
  - 环 (x, t, 色)：首尾收口 t=0.0005 埋进皮肤；两道金线边（0.4070/0.4085 与 0.4305/0.4320，cell2）；
    中段 3 行斜向金纹（(k+r)%3==0 的格取金 cell2，其余藏青 cell0）；
  - 权重 100% joint 50 LeftForeArm（x>0）/ 69 RightForeArm（x<0，镜像反绕序）；
  - 每侧 13×28=364v / 12×28×2=672tri，两侧 +728v / +1344tri → 三角 116631 → 117975。"""
import json, struct
import numpy as np

SRC = r"F:\WhaleGirlPet\3d\assets\models\whale_girl_b1_maid_v187_pack.vrm"
DST = r"F:\WhaleGirlPet\3d\assets\models\whale_girl_b1_maid_v188_sleeveband.vrm"
COLS = 28
CY, CZ = 1.3954, -0.0278
U_NAVY = (0 + 0.5) / 16.0
U_GOLD = (2 + 0.5) / 16.0
V_PAL = 0.5
XT = np.array([0.4250, 0.4440, 0.4630, 0.4790])
AT = np.array([0.0233, 0.0208, 0.0183, 0.0167])
BT = np.array([0.0282, 0.0265, 0.0247, 0.0234])


def interp_ext(x):
    if x < XT[0]:
        sa = (AT[1]-AT[0])/(XT[1]-XT[0]); sb = (BT[1]-BT[0])/(XT[1]-XT[0])
        return AT[0] + sa*(x-XT[0]), BT[0] + sb*(x-XT[0])
    return float(np.interp(x, XT, AT)), float(np.interp(x, XT, BT))


# (x, t, color) ; color: 'n' 藏青 / 'g' 金 / 'p' 斜纹（按列取）
RINGS = [
    (0.4040, 0.0005, 'n'),   # 0 收口埋入皮肤
    (0.4055, 0.0020, 'n'),   # 1
    (0.4070, 0.0022, 'g'),   # 2 金线边
    (0.4085, 0.0024, 'g'),   # 3 金线边
    (0.4095, 0.0024, 'n'),   # 4
    (0.4140, 0.0026, 'p'),   # 5 斜纹
    (0.4190, 0.0028, 'p'),   # 6 斜纹
    (0.4240, 0.0029, 'p'),   # 7 斜纹
    (0.4290, 0.0031, 'n'),   # 8
    (0.4305, 0.0032, 'g'),   # 9 金线边
    (0.4320, 0.0032, 'g'),   # 10 金线边
    (0.4332, 0.0018, 'n'),   # 11 卷边
    (0.4340, 0.0005, 'n'),   # 12 收口（= 白袖口首环 x0.4340 t0.0005）
]
PROW = {5: 0, 6: 1, 7: 2}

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


sk = j['skins'][0]['joints']
assert j['nodes'][sk[50]]['name'] == 'LeftForeArm' and j['nodes'][sk[69]]['name'] == 'RightForeArm'

pr = j['meshes'][6]['primitives'][0]
assert sorted(pr['attributes'].keys()) == ['JOINTS_0', 'NORMAL', 'POSITION', 'TEXCOORD_0', 'WEIGHTS_0']
P = acc(pr['attributes']['POSITION']).astype(np.float64).copy()
N = acc(pr['attributes']['NORMAL']).astype(np.float64).copy()
U = acc(pr['attributes']['TEXCOORD_0']).astype(np.float64).copy()
J0 = acc(pr['attributes']['JOINTS_0']).astype(np.uint8).copy()
W0 = acc(pr['attributes']['WEIGHTS_0']).astype(np.float64).copy()
I = acc(pr['indices']).ravel().astype(np.int64).copy()
n0 = len(P); T = I.reshape(-1, 3)
print('m6 p0 verts', n0, 'tris', len(T))

verts = []; uvs = []
for ri, (x, t, col) in enumerate(RINGS):
    a0, b0 = interp_ext(x)
    a = a0 + t; bw = b0 + t
    th = 2*np.pi*np.arange(COLS)/COLS
    y = CY + a*np.sin(th)
    z = CZ + bw*np.cos(th)
    rv = np.stack([np.full(COLS, x), y, z], 1)
    verts.append(rv)
    if col == 'p':
        r = PROW[ri]
        us = np.array([U_GOLD if ((k + r) % 3 == 0) else U_NAVY for k in range(COLS)])
    else:
        us = np.full(COLS, U_GOLD if col == 'g' else U_NAVY)
    uvs.append(np.stack([us, np.full(COLS, V_PAL)], 1))
V = np.concatenate(verts, 0); UVn = np.concatenate(uvs, 0)
nr = len(RINGS)
tris = []
for i in range(nr-1):
    aq = i*COLS; bq = (i+1)*COLS
    for k in range(COLS):
        k2 = (k+1) % COLS
        tris.append((aq+k, aq+k2, bq+k2)); tris.append((aq+k, bq+k2, bq+k))
tris = np.array(tris)

p0, p1, p2 = V[tris[:, 0]], V[tris[:, 1]], V[tris[:, 2]]
cen = (p0+p1+p2)/3
out = np.stack([np.zeros(len(cen)), cen[:, 1]-CY, cen[:, 2]-CZ], 1)
frac = ((np.cross(p1-p0, p2-p0)*out).sum(1) > 0).mean()
print('outward frac before %.3f' % frac)
if frac < 0.5:
    tris = tris[:, [0, 2, 1]]
    print('flipped')
p0, p1, p2 = V[tris[:, 0]], V[tris[:, 1]], V[tris[:, 2]]
cen = (p0+p1+p2)/3
out = np.stack([np.zeros(len(cen)), cen[:, 1]-CY, cen[:, 2]-CZ], 1)
print('outward frac after  %.3f' % ((np.cross(p1-p0, p2-p0)*out).sum(1) > 0).mean())


def smooth_normals(V, tris):
    NN = np.zeros_like(V)
    ff = np.cross(V[tris[:, 1]]-V[tris[:, 0]], V[tris[:, 2]]-V[tris[:, 0]])
    for k in range(3):
        np.add.at(NN, tris[:, k], ff)
    return NN/np.maximum(np.linalg.norm(NN, axis=1, keepdims=True), 1e-12)


NV = smooth_normals(V, tris)
outV = np.stack([np.zeros(len(V)), V[:, 1]-CY, V[:, 2]-CZ], 1)
print('vertex normal outward frac %.3f' % (((NV*outV).sum(1)) > 0).mean())

Vm = V.copy(); Vm[:, 0] *= -1
Nm = NV.copy(); Nm[:, 0] *= -1
tm = tris[:, [0, 2, 1]] + len(V)

allP = np.concatenate([P, V, Vm], 0)
allN = np.concatenate([N, NV, Nm], 0)
allU = np.concatenate([U, UVn, UVn], 0)
allJ = np.concatenate([J0, np.tile(np.array([50, 0, 0, 0], np.uint8), (len(V), 1)), np.tile(np.array([69, 0, 0, 0], np.uint8), (len(V), 1))], 0)
allW = np.concatenate([W0, np.tile(np.array([1.0, 0, 0, 0]), (len(V)*2, 1))], 0)
newI = np.concatenate([T.ravel(), (tris + n0).ravel(), (tm + n0).ravel()]).astype(np.uint16)
print('band verts %d (x2=%d) tris %d (x2=%d) | final verts %d tris %d maxidx %d' % (len(V), 2*len(V), len(tris), 2*len(tris), len(allP), len(newI)//3, newI.max()))
assert newI.max() < len(allP) and len(allP) < 65536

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
print('band bbox right: x %.4f..%.4f y %.4f..%.4f z %.4f..%.4f' % (V[:, 0].min(), V[:, 0].max(), V[:, 1].min(), V[:, 1].max(), V[:, 2].min(), V[:, 2].max()))
for x in (0.4040, 0.4190, 0.4340):
    a0, b0 = interp_ext(x)
    print('  x %.4f skin a %.4f b %.4f' % (x, a0, b0))