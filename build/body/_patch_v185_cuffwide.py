# -*- coding: utf-8 -*-
"""v185 cuffwide: 把 v182 的窄白袖口加宽成「宽翻边白袖口（外翻喇叭缘 + 金边）」。
立绘 ref_adult_small.png / ref_ear_crop2x.png：袖端白袖口是外翻的宽白翻边。v184 现状：m6 p0 末尾 cuff 段为 10 环×20 列贴前臂窄环
（x 0.434..0.466，厚 4.5mm，金线 5.2mm，末环 x0.466 t0.0005 收进皮肤）。本版在其后追加 7 环×20 列 = 140v/240tri（每侧），
形成外翻缘：接缝环(与 v182 末环重合) → 外扩三段 → 金边外缘(x0.4825 t+17.8mm) → 折边 → 内壁回折两段 → 收口贴回皮肤(x0.470 t0.0005)。
  - 截面沿用 v182 同一椭圆公式：中心 (y 1.3954, z -0.0278)，a=interp(a表)+t（a表 0.425:0.0233 / 0.444:0.0208 / 0.463:0.0183 / 0.479:0.0167，超界钳到端值），b 同理
  - 颜色：白 cell11 (u 0.71875)，金边环 cell2 (u 0.15625)；v=0.5
  - 绕序按外扩段（前 3 段）径向判据定，后段随条带连续（翻回内壁自动朝内）；
  - x>0 权重 100% joint 50 LeftForeArm；x<0 镜像反绕序 100% joint 69 RightForeArm
  - 三角 115495 → 115975（+480）"""
import json, struct
import numpy as np

SRC = r"F:\WhaleGirlPet\3d\assets\models\whale_girl_b1_maid_v184_shoulder.vrm"
DST = r"F:\WhaleGirlPet\3d\assets\models\whale_girl_b1_maid_v185_cuffwide.vrm"
COLS = 20
CY, CZ = 1.3954, -0.0278
U_WHITE = (11 + 0.5) / 16.0
U_GOLD = (2 + 0.5) / 16.0
V_PAL = 0.5
XT = np.array([0.4250, 0.4440, 0.4630, 0.4790])
AT = np.array([0.0233, 0.0208, 0.0183, 0.0167])
BT = np.array([0.0282, 0.0265, 0.0247, 0.0234])

RINGS = [  # (x, 外套厚度, color)
    (0.4660, 0.0005, 'w'),   # 0 接缝（= v182 末环）
    (0.4700, 0.0060, 'w'),   # 1
    (0.4760, 0.0115, 'w'),   # 2
    (0.4825, 0.0178, 'g'),   # 3 外缘金边
    (0.4830, 0.0152, 'w'),   # 4 折边
    (0.4770, 0.0090, 'w'),   # 5 内壁
    (0.4700, 0.0005, 'w'),   # 6 收口贴回皮肤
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
for (x, t, col) in RINGS:
    a = float(np.interp(x, XT, AT)) + t
    bw = float(np.interp(x, XT, BT)) + t
    th = 2*np.pi*np.arange(COLS)/COLS
    y = CY + a*np.sin(th)
    z = CZ + bw*np.cos(th)
    verts.append(np.stack([np.full(COLS, x), y, z], 1))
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

# 外扩段（前 3 段 = 前 120 个三角）判绕序
outer_mask = np.zeros(len(tris), bool); outer_mask[:3*COLS*2] = True
p0, p1, p2 = V[tris[outer_mask, 0]], V[tris[outer_mask, 1]], V[tris[outer_mask, 2]]
cen = (p0+p1+p2)/3
out = np.stack([np.zeros(len(cen)), cen[:, 1]-CY, cen[:, 2]-CZ], 1)
dot = (np.cross(p1-p0, p2-p0)*out).sum(1)
print('outer segs outward frac before %.3f' % (dot > 0).mean())
if (dot > 0).mean() < 0.5:
    tris = tris[:, [0, 2, 1]]
    print('flipped')
p0, p1, p2 = V[tris[outer_mask, 0]], V[tris[outer_mask, 1]], V[tris[outer_mask, 2]]
cen = (p0+p1+p2)/3
out = np.stack([np.zeros(len(cen)), cen[:, 1]-CY, cen[:, 2]-CZ], 1)
print('outer segs outward frac after  %.3f' % ((np.cross(p1-p0, p2-p0)*out).sum(1) > 0).mean())
# 内壁段（最后 2 段）应为朝内
inner_mask = np.zeros(len(tris), bool); inner_mask[(nr-3)*COLS*2:] = True
p0, p1, p2 = V[tris[inner_mask, 0]], V[tris[inner_mask, 1]], V[tris[inner_mask, 2]]
cen = (p0+p1+p2)/3
out = np.stack([np.zeros(len(cen)), cen[:, 1]-CY, cen[:, 2]-CZ], 1)
print('inner wall outward frac (期望<0.5) %.3f' % ((np.cross(p1-p0, p2-p0)*out).sum(1) > 0).mean())


def smooth_normals(V, tris):
    NN = np.zeros_like(V)
    ff = np.cross(V[tris[:, 1]]-V[tris[:, 0]], V[tris[:, 2]]-V[tris[:, 0]])
    for k in range(3):
        np.add.at(NN, tris[:, k], ff)
    return NN/np.maximum(np.linalg.norm(NN, axis=1, keepdims=True), 1e-12)


NV = smooth_normals(V, tris)
outV = np.stack([np.zeros(len(V)), V[:, 1]-CY, V[:, 2]-CZ], 1)
print('vertex normal outward frac (外表面应多数>0) %.3f' % (((NV*outV).sum(1)) > 0).mean())

Vm = V.copy(); Vm[:, 0] *= -1
Nm = NV.copy(); Nm[:, 0] *= -1
tm = tris[:, [0, 2, 1]] + len(V)

allP = np.concatenate([P, V, Vm], 0)
allN = np.concatenate([N, NV, Nm], 0)
allU = np.concatenate([U, UVn, UVn], 0)
allJ = np.concatenate([J0, np.tile(np.array([50, 0, 0, 0], np.uint8), (len(V), 1)), np.tile(np.array([69, 0, 0, 0], np.uint8), (len(V), 1))], 0)
allW = np.concatenate([W0, np.tile(np.array([1.0, 0, 0, 0]), (len(V)*2, 1))], 0)
newI = np.concatenate([T.ravel(), (tris + n0).ravel(), (tm + n0).ravel()]).astype(np.uint16)
print('flare verts %d (x2=%d) tris %d (x2=%d) | final verts %d tris %d maxidx %d' % (len(V), 2*len(V), len(tris), 2*len(tris), len(allP), len(newI)//3, newI.max()))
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
print('flare bbox: x %.4f..%.4f y %.4f..%.4f z %.4f..%.4f' % (V[:, 0].min(), V[:, 0].max(), V[:, 1].min(), V[:, 1].max(), V[:, 2].min(), V[:, 2].max()))