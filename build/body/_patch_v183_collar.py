# -*- coding: utf-8 -*-
"""v183 collar: 对照立绘修领口 — ① 蝴蝶结改藏青底+金边；② 领坠改金；③ 补白色立领褶边。
对照 ref_adult_small.png / ref_ear_crop2x.png：领口是「白色立领褶边 + 藏青蝴蝶结(金线压边、金结)」。
v182 现状：m10 p0 CollarBow（290v：150v 金 cell2 + 140v 近黑 cell4 (25,29,36)）在藏青裙身上读成「金边黑洞/眼镜」；
m6 p6（50v cell6 亮蓝 (39,124,196)）是领结下的蓝坠；m6 p0 领口是一圈宽船领，颈根光秃无立领。
本版：
  1) m10 p0：cell4 (u 0.28125) → cell12 (58,74,112, u 0.78125) 藏青蓝 —— 蝴蝶结环+垂带变藏青，金边保留；只改 TEXCOORD_0。
  2) m6 p6：cell6 (u 0.40625) → cell2 (221,181,77 金, u 0.15625) —— 领坠改金，与金结统一；只改 TEXCOORD_0。
  3) m6 p0 追加白色立领褶边：绕颈 4 环 × 64 列 = 256v / 384 tri，中心 (0, -0.026)，半径 y1.424→1.468 外扩 0.036/0.0375 → 0.053/0.0545，
     16 个褶（p=|sin(8θ)|，每褶 4 列），径向调制 1+0.085*p*ramp，顶环谷底 y 下沉 4mm；UV cell3 (250,248,241) u=0.21875；权重 100% joint 3 UpperChest（与蝴蝶结同）。
"""
import json, struct
import numpy as np

SRC = r"F:\WhaleGirlPet\3d\assets\models\whale_girl_b1_maid_v182_cuff.vrm"
DST = r"F:\WhaleGirlPet\3d\assets\models\whale_girl_b1_maid_v183_collar.vrm"
U_NAVY = (12 + 0.5) / 16.0
U_GOLD = (2 + 0.5) / 16.0
U_WHITE = (3 + 0.5) / 16.0
V_PAL = 0.5
FR_COLS = 64
FR_CZ = -0.0260
# (y, a_half_x, b_half_z, ramp)
FR_RINGS = [
    (1.4240, 0.0360, 0.0375, 0.30),
    (1.4400, 0.0400, 0.0415, 0.55),
    (1.4550, 0.0465, 0.0480, 0.85),
    (1.4680, 0.0530, 0.0545, 1.00),
]
MOD_AMP = 0.085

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


# ---- 1. m10 p0 蝴蝶结：cell4 -> cell12 ----
pr10 = j['meshes'][10]['primitives'][0]
U10 = acc(pr10['attributes']['TEXCOORD_0']).astype(np.float64).copy()
c10 = np.round(U10[:, 0]*16-0.5).astype(int)
m4 = c10 == 4
print('m10 cell4 verts', int(m4.sum()), 'cell2', int((c10 == 2).sum()))
U10[m4, 0] = U_NAVY
pr10['attributes']['TEXCOORD_0'] = add_acc(U10, 5126, 'VEC2')

# ---- 2. m6 p6 领坠：cell6 -> cell2 金 ----
pr66 = j['meshes'][6]['primitives'][6]
U66 = acc(pr66['attributes']['TEXCOORD_0']).astype(np.float64).copy()
c66 = np.round(U66[:, 0]*16-0.5).astype(int)
m6c = c66 == 6
print('m6 p6 cell6 verts', int(m6c.sum()), 'cells', dict(zip(*np.unique(c66, return_counts=True))))
U66[m6c, 0] = U_GOLD
pr66['attributes']['TEXCOORD_0'] = add_acc(U66, 5126, 'VEC2')

# ---- 3. m6 p0 追加白色立领褶边 ----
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

th = 2*np.pi*np.arange(FR_COLS)/FR_COLS
pleat = np.abs(np.sin(8*th))
rings = []
for ri, (y, a, bw, ramp) in enumerate(FR_RINGS):
    mul = 1.0 + MOD_AMP*pleat*ramp
    x = a*mul*np.cos(th)
    z = FR_CZ + bw*mul*np.sin(th)
    yy = np.full(FR_COLS, y)
    if ri == len(FR_RINGS)-1:
        yy = yy - 0.004*(1.0-pleat)
    rings.append(np.stack([x, yy, z], 1))
V = np.concatenate(rings, 0)
UVn = np.tile([U_WHITE, V_PAL], (len(V), 1))
nr = len(FR_RINGS)
tris = []
for i in range(nr-1):
    aq = i*FR_COLS; bq = (i+1)*FR_COLS
    for k in range(FR_COLS):
        k2 = (k+1) % FR_COLS
        tris.append((aq+k, aq+k2, bq+k2)); tris.append((aq+k, bq+k2, bq+k))
tris = np.array(tris)
p0, p1, p2 = V[tris[:, 0]], V[tris[:, 1]], V[tris[:, 2]]
cen = (p0+p1+p2)/3
out = np.stack([cen[:, 0], np.zeros(len(cen)), cen[:, 2]-FR_CZ], 1)
dot = (np.cross(p1-p0, p2-p0)*out).sum(1)
print('frill outward frac before %.3f' % (dot > 0).mean())
if (dot > 0).mean() < 0.5:
    tris = tris[:, [0, 2, 1]]
    print('flipped')
dot = (np.cross(V[tris[:, 1]]-V[tris[:, 0]], V[tris[:, 2]]-V[tris[:, 0]])*out).sum(1)
print('frill outward frac after  %.3f' % (dot > 0).mean())


def smooth_normals(V, tris):
    NN = np.zeros_like(V)
    ff = np.cross(V[tris[:, 1]]-V[tris[:, 0]], V[tris[:, 2]]-V[tris[:, 0]])
    for k in range(3):
        np.add.at(NN, tris[:, k], ff)
    return NN/np.maximum(np.linalg.norm(NN, axis=1, keepdims=True), 1e-12)


NV = smooth_normals(V, tris)
outV = np.stack([V[:, 0], np.zeros(len(V)), V[:, 2]-FR_CZ], 1)
print('frill normal outward frac %.3f' % (((NV*outV).sum(1)) > 0).mean())

allP = np.concatenate([P, V], 0)
allN = np.concatenate([N, NV], 0)
allU = np.concatenate([U, UVn], 0)
allJ = np.concatenate([J0, np.tile(np.array([3, 0, 0, 0], np.uint8), (len(V), 1))], 0)
allW = np.concatenate([W0, np.tile(np.array([1.0, 0, 0, 0]), (len(V), 1))], 0)
newI = np.concatenate([T.ravel(), (tris + n0).ravel()]).astype(np.uint16)
print('frill verts %d tris %d | final verts %d tris %d maxidx %d' % (len(V), len(tris), len(allP), len(newI)//3, newI.max()))
assert newI.max() < len(allP) and len(allP) < 65536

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
print('frill bbox: x %.4f..%.4f y %.4f..%.4f z %.4f..%.4f' % (V[:, 0].min(), V[:, 0].max(), V[:, 1].min(), V[:, 1].max(), V[:, 2].min(), V[:, 2].max()))