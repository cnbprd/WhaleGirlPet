# -*- coding: utf-8 -*-
"""v184 shoulder: 肩上白色荷叶边（shoulder ruffle），沿肩顶从领侧铺到肩头。
对照立绘 ref_ear_crop2x.png / ref_adult_small.png：肩上（领口到肩头之间）有一圈白色纵向细褶荷叶边；v183 肩顶为纯藏青（J3 肩帽无任何白）。
前一版试做「绕上臂的 armhole flounce」（x 0.145..0.20，joint 49）：前视差分 0 px（完全被躯干遮住），弃；改为铺在肩顶（joint 3 肩帽）：
  - 实测肩顶包络（m6 p0 J3, y_max）：台面 z∈[-0.04,+0.07] 处 y≈1.432；前坡 z>0.07 斜率 1.45；后坡 z<-0.04 斜率 1.45
  - 4 行(x) × 26 列(z) 网格：x = 0.060 / 0.095 / 0.130 / 0.166；z 从 -0.075 到 +0.105 等距
  - y = ys(x,z) + 0.002 + amp_i * pleat(z)，amp = 0 / 0.004 / 0.009 / 0.015，pleat(z)=0.5+0.5*cos(2π(z+0.075)/0.024)（≈5 个波）
  - 外缘行 x 随褶外鼓 +0.004*pleat；UV cell3 (250,248,241) u=0.21875；权重 100% joint 3 UpperChest（与肩帽同骨）
  - 每侧 104v / 300 tri，两侧 208v / 600 tri"""
import json, struct
import numpy as np

SRC = r"F:\WhaleGirlPet\3d\assets\models\whale_girl_b1_maid_v183_collar.vrm"
DST = r"F:\WhaleGirlPet\3d\assets\models\whale_girl_b1_maid_v184_shoulder.vrm"
U_WHITE = (3 + 0.5) / 16.0
V_PAL = 0.5
XS = [0.060, 0.095, 0.130, 0.166]
AMPS = [0.0, 0.005, 0.013, 0.024]
Z0, Z1 = -0.075, 0.105
NCOL = 26
LAM = 0.024
YTOP = 1.432
ZP0, ZP1 = -0.04, 0.07
KSLOPE = 1.45


def ys(x, z):
    y = np.full_like(z, YTOP)
    m = z > ZP1
    y[m] = YTOP - KSLOPE*(z[m]-ZP1)
    m = z < ZP0
    y[m] = YTOP - KSLOPE*(ZP0-z[m])
    return y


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
assert j['nodes'][sk[3]]['name'] == 'J_Bip_C_UpperChest'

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

zc = np.linspace(Z0, Z1, NCOL)
pleat = 0.5 + 0.5*np.cos(2*np.pi*(zc-Z0)/LAM)
rows = []
for i, x in enumerate(XS):
    xx = np.full(NCOL, x)
    zz = zc.copy()
    if i == len(XS)-1:
        xx = xx + 0.004*pleat
        zz = zz + (pleat - 0.5)*0.008
    elif i > 0:
        zz = zz + (pleat - 0.5)*0.008*(i/3.0)
    yy = ys(x, zc) + 0.002 + AMPS[i]*pleat
    rows.append(np.stack([xx, yy, zz], 1))
V = np.concatenate(rows, 0)
UVn = np.tile([U_WHITE, V_PAL], (len(V), 1))
nr = len(XS)
tris = []
for i in range(nr-1):
    aq = i*NCOL; bq = (i+1)*NCOL
    for k in range(NCOL-1):
        tris.append((aq+k, aq+k+1, bq+k+1)); tris.append((aq+k, bq+k+1, bq+k))
tris = np.array(tris)

p0, p1, p2 = V[tris[:, 0]], V[tris[:, 1]], V[tris[:, 2]]
f = np.cross(p1-p0, p2-p0)
print('upward frac before %.3f' % ((f[:, 1] > 0).mean()))
if (f[:, 1] > 0).mean() < 0.5:
    tris = tris[:, [0, 2, 1]]
    print('flipped')
f = np.cross(V[tris[:, 1]]-V[tris[:, 0]], V[tris[:, 2]]-V[tris[:, 0]])
print('upward frac after  %.3f' % ((f[:, 1] > 0).mean()))


def smooth_normals(V, tris):
    NN = np.zeros_like(V)
    ff = np.cross(V[tris[:, 1]]-V[tris[:, 0]], V[tris[:, 2]]-V[tris[:, 0]])
    for k in range(3):
        np.add.at(NN, tris[:, k], ff)
    return NN/np.maximum(np.linalg.norm(NN, axis=1, keepdims=True), 1e-12)


NV = smooth_normals(V, tris)
print('normal up frac %.3f' % ((NV[:, 1] > 0).mean()))

Vm = V.copy(); Vm[:, 0] *= -1
Nm = NV.copy(); Nm[:, 0] *= -1
tm = tris[:, [0, 2, 1]] + len(V)

allP = np.concatenate([P, V, Vm], 0)
allN = np.concatenate([N, NV, Nm], 0)
allU = np.concatenate([U, UVn, UVn], 0)
allJ = np.concatenate([J0, np.tile(np.array([3, 0, 0, 0], np.uint8), (len(V)*2, 1))], 0)
allW = np.concatenate([W0, np.tile(np.array([1.0, 0, 0, 0]), (len(V)*2, 1))], 0)
newI = np.concatenate([T.ravel(), (tris + n0).ravel(), (tm + n0).ravel()]).astype(np.uint16)
print('ruffle verts %d (x2=%d) tris %d (x2=%d) | final verts %d tris %d maxidx %d' % (len(V), 2*len(V), len(tris), 2*len(tris), len(allP), len(newI)//3, newI.max()))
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
print('ruffle bbox: x %.4f..%.4f y %.4f..%.4f z %.4f..%.4f' % (V[:, 0].min(), V[:, 0].max(), V[:, 1].min(), V[:, 1].max(), V[:, 2].min(), V[:, 2].max()))