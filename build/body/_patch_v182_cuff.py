# -*- coding: utf-8 -*-
"""v182 cuff: 给袖子补「白袖口 + 金线」。
对照立绘 ref_adult_small.png：袖端是白色宽袖口带金边；v181 模型袖端只是一整块藏青钟形袖（mesh6 p0 |x|>0.43 的 120v 全是 cell0 藏青），
前臂从袖子顶口伸出来是光皮肤。本版在前臂 x 0.434..0.466 段外套一圈白袖口（含一圈金线）：
  - 只改 mesh6 p0（MaidOutfitMesh, MaidPalette 材质, doubleSided）
  - 截面：椭圆形，随前臂锥度收窄（按 v179 实测前臂环：x 0.425→0.444→0.463→0.479 半高 23.3/20.8/18.3/16.7mm，半宽 28.2/26.5/24.7/23.4mm），
    中心 (y 1.3954, z -0.0278)，外套厚 4.5mm（金线处 5.2mm），两端各一圈收进皮肤做埋边
  - 10 环 × 20 列 = 200v/侧；x>0 权重 100% joint 50 LeftForeArm，x<0 镜像 + 反绕序、joint 69 RightForeArm
  - UV：白 = cell11 (232,240,255) u=0.71875（邻 cell10/12 为蓝族，低 mip 向蓝灰混，不发脏）；金线 = cell2 (221,181,77) u=0.15625（邻 cell1/3 白）
  - 三角数 +360（每侧 9 段 × 20 列 × 2）
"""
import json, struct
import numpy as np

SRC = r"F:\WhaleGirlPet\3d\assets\models\whale_girl_b1_maid_v181_pack.vrm"
DST = r"F:\WhaleGirlPet\3d\assets\models\whale_girl_b1_maid_v182_cuff.vrm"
COLS = 20
CY, CZ = 1.3954, -0.0278
U_WHITE = (11 + 0.5) / 16.0     # 0.71875
U_GOLD = (2 + 0.5) / 16.0       # 0.15625
V_PAL = 0.5

# 前臂锥度实测表（x, 半高 a, 半宽 b）
XT = np.array([0.4250, 0.4440, 0.4630, 0.4790])
AT = np.array([0.0233, 0.0208, 0.0183, 0.0167])
BT = np.array([0.0282, 0.0265, 0.0247, 0.0234])

# (x, 外套厚度, 颜色)
RINGS = [
    (0.4340, 0.0015, 'w'),
    (0.4370, 0.0045, 'w'),
    (0.4430, 0.0045, 'w'),
    (0.4460, 0.0045, 'w'),
    (0.4475, 0.0052, 'g'),
    (0.4525, 0.0052, 'g'),
    (0.4540, 0.0045, 'w'),
    (0.4600, 0.0045, 'w'),
    (0.4630, 0.0040, 'w'),
    (0.4660, 0.0005, 'w'),
]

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
n50 = j['nodes'][sk[50]].get('name'); n69 = j['nodes'][sk[69]].get('name')
print('joint50', n50, 'joint69', n69)
assert n50 == 'LeftForeArm' and n69 == 'RightForeArm'

pr = j['meshes'][6]['primitives'][0]
assert sorted(pr['attributes'].keys()) == ['JOINTS_0', 'NORMAL', 'POSITION', 'TEXCOORD_0', 'WEIGHTS_0']
P = acc(pr['attributes']['POSITION']).astype(np.float64).copy()
N = acc(pr['attributes']['NORMAL']).astype(np.float64).copy()
U = acc(pr['attributes']['TEXCOORD_0']).astype(np.float64).copy()
J0 = acc(pr['attributes']['JOINTS_0']).astype(np.uint8).copy()
W0 = acc(pr['attributes']['WEIGHTS_0']).astype(np.float64).copy()
I = acc(pr['indices']).ravel().astype(np.int64).copy()
n0 = len(P); T = I.reshape(-1, 3)
print('p0 verts', n0, 'tris', len(T))

# ---- 组装右侧 (x>0) 环 ----
verts = []; uvs = []
for (x, t, col) in RINGS:
    a = float(np.interp(x, XT, AT)) + t
    bw = float(np.interp(x, XT, BT)) + t
    th = 2*np.pi*np.arange(COLS)/COLS
    y = CY + a*np.sin(th)
    z = CZ + bw*np.cos(th)
    ring = np.stack([np.full(COLS, x), y, z], 1)
    verts.append(ring)
    uvs.append(np.tile([U_WHITE if col == 'w' else U_GOLD, V_PAL], (COLS, 1)))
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
f = np.cross(p1-p0, p2-p0)
cen = (p0+p1+p2)/3
out = np.stack([np.zeros(len(cen)), cen[:, 1]-CY, cen[:, 2]-CZ], 1)
dot = (f*out).sum(1)
print('outward frac before %.3f' % (dot > 0).mean())
if (dot > 0).mean() < 0.5:
    tris = tris[:, [0, 2, 1]]
    f = -f; dot = -dot
print('outward frac after  %.3f' % (dot > 0).mean())


def smooth_normals(V, tris):
    NN = np.zeros_like(V)
    ff = np.cross(V[tris[:, 1]]-V[tris[:, 0]], V[tris[:, 2]]-V[tris[:, 0]])
    for k in range(3):
        np.add.at(NN, tris[:, k], ff)
    return NN/np.maximum(np.linalg.norm(NN, axis=1, keepdims=True), 1e-12)


NV = smooth_normals(V, tris)
outV = np.stack([np.zeros(len(V)), V[:, 1]-CY, V[:, 2]-CZ], 1)
chk = (NV*outV).sum(1)
print('normal outward frac %.3f' % (chk > 0).mean())

# ---- 左侧镜像 ----
Vm = V.copy(); Vm[:, 0] *= -1
Nm = NV.copy(); Nm[:, 0] *= -1
tm = tris[:, [0, 2, 1]] + len(V)

allP = np.concatenate([P, V, Vm], 0)
allN = np.concatenate([N, NV, Nm], 0)
allU = np.concatenate([U, UVn, UVn], 0)
Jnew = np.tile(np.array([50, 0, 0, 0], np.uint8), (len(V), 1))
Jnewm = np.tile(np.array([69, 0, 0, 0], np.uint8), (len(V), 1))
allJ = np.concatenate([J0, Jnew, Jnewm], 0)
allW = np.concatenate([W0, np.tile(np.array([1.0, 0, 0, 0]), (len(V)*2, 1))], 0)
newI = np.concatenate([T.ravel(), (tris + n0).ravel(), (tm + n0).ravel()]).astype(np.uint16)
print('new verts %d (x2=%d)  new tris %d  final verts %d tris %d maxidx %d' % (len(V), 2*len(V), 2*len(tris), len(allP), len(newI)//3, newI.max()))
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
out = struct.pack('<4sII', b'glTF', 2, tot)+struct.pack('<I4s', len(js2), b'JSON')+js2+struct.pack('<I4s', len(bn2), b'BIN\x00')+bn2
open(DST, 'wb').write(out)
print('wrote', DST, len(out))
print('cuff right bbox: x %.4f..%.4f y %.4f..%.4f z %.4f..%.4f' % (V[:, 0].min(), V[:, 0].max(), V[:, 1].min(), V[:, 1].max(), V[:, 2].min(), V[:, 2].max()))