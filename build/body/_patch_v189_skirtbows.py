# -*- coding: utf-8 -*-
"""v189 skirtbows: 立绘 ref_adult_small.png 裙摆前侧（白围裙左右两旁）各有一个藏青底金边小蝴蝶结。
实测 v188 m6 p0 前右侧裙面：x 0.13..0.23 / y 0.707..0.85 / z 0.10..0.23（金带在 y≈0.737/0.751/0.768 行），关节以 92+91 为主（x≈0.22 处 92+0）。
本版在 m6 p0 末尾追加 2 个贴片式小蝴蝶结（右侧建模 + 镜像左侧）：
  - 局部坐标系：(0.168, 0.782) 为结心，由邻近裙面顶点最小二乘拟合平面 z=a+b·x+c·y 得切向 eu=(1,0,b)、ew=(0,1,c)，法向 en=eu×ew（朝 +z）；
  - 单结 49 顶点 / 44 三角：左右环各 1 心 + 内环 6(藏青) + 外环 6(金边)（中心 fan + 环带）；结心 1 心 + 8 边（金，凸起 8mm）；
    两条垂尾各 2 行×2 列（藏青+金尖）挂在结下；全件离裙面 2mm 起、环心凸 11mm；
  - 权重/关节：每顶点取裙面最近顶点（x 同侧、y 0.70..0.90、z>0.05、含关节 91/92 或 105/108 的藏青/金顶点）的 4 关节+权重原样拷贝；
  - 两侧共 +94v / +88tri → 三角 117975 → 118063。"""
import json, struct
import numpy as np

SRC = r"F:\WhaleGirlPet\3d\assets\models\whale_girl_b1_maid_v188_sleeveband.vrm"
DST = r"F:\WhaleGirlPet\3d\assets\models\whale_girl_b1_maid_v189_skirtbows.vrm"
U_NAVY = (0 + 0.5) / 16.0
U_GOLD = (2 + 0.5) / 16.0
V_PAL = 0.5
CX, CY = 0.102, 0.800
HBASE = 0.010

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
# 白围裙 p1：实际朝向镜头的前片（0° 视图实测藏青裙面只露 10px 窄条、被围裙/荷叶边遮住，故结改贴围裙下角）
pr1 = j['meshes'][6]['primitives'][7]
P1 = acc(pr1['attributes']['POSITION']).astype(np.float64).copy()
J1 = acc(pr1['attributes']['JOINTS_0']).astype(np.uint8).copy()
W1 = acc(pr1['attributes']['WEIGHTS_0']).astype(np.float64).copy()

# ---- 裙面：右侧 (x>0) 与左侧 (x<0) 候选顶点 ----
def skirt_side(side):
    m = (P1[:, 0]*side > 0.05) & (P1[:, 0]*side < 0.17) & (P1[:, 1] > 0.745) & (P1[:, 1] < 0.845) & (P1[:, 2] > 0.20)
    return np.nonzero(m)[0]

idxR = skirt_side(+1); idxL = skirt_side(-1)
print('skirt cand R', len(idxR), 'L', len(idxL))

# 拟合右侧平面 z = a + b x + c y（用贴结区域 x0.12..0.185 / y0.72..0.87 / z>0.08 的子集，残差 0.5mm）
fitm = (P1[:, 0] > 0.07) & (P1[:, 0] < 0.14) & (P1[:, 1] > 0.76) & (P1[:, 1] < 0.84) & (P1[:, 2] > 0.20)
idxF = np.nonzero(fitm)[0]
A = np.stack([np.ones(len(idxF)), P1[idxF, 0], P1[idxF, 1]], 1)
coef, *_ = np.linalg.lstsq(A, P1[idxF, 2], rcond=None)
a0, bcoef, ccoef = coef
res = A @ coef - P1[idxF, 2]
print('plane z = %.4f + %.4f x + %.4f y  |res| mean %.4f max %.4f' % (a0, bcoef, ccoef, np.abs(res).mean(), np.abs(res).max()))
eu = np.array([1.0, 0.0, bcoef]); eu /= np.linalg.norm(eu)
ew = np.array([0.0, 1.0, ccoef]); ew /= np.linalg.norm(ew)
en = np.cross(eu, ew)
if en[2] < 0: en = -en
en /= np.linalg.norm(en)
z0 = a0 + bcoef*CX + ccoef*CY
O = np.array([CX, CY, z0])
print('frame O', np.round(O, 4), 'eu', np.round(eu, 3), 'ew', np.round(ew, 3), 'en', np.round(en, 3))


S = 1.28  # 整体放大（0° 视图每米约 269px，原 1.0 倍只占 10px 宽，读不出蝴蝶结形）


def loc(u, w, h):
    return O + eu*(u*S) + ew*(w*S) + en*(h*S + HBASE)


# ---- 单结局部几何（单位 m）----
verts = []; cols = []; tris = []
# 环（左右各一）
for s in (+1, -1):
    cx, cw = s*0.0175, 0.0015
    # 外轮廓 6 点（从结上沿 → 外上 → 外中 → 外下 → 结下沿）
    def shape(k):
        # k: 缩放 (1=外轮廓, 0.62=内环)
        pts = [  # (u, w) 绝对坐标
            (s*0.0040,  0.0095),
            (s*0.0220,  0.0225),
            (s*0.0335,  0.0045),
            (s*0.0270, -0.0155),
            (s*0.0040, -0.0095),
        ]
        out = []
        for (u, w) in pts:
            out.append((cx + (u-cx)*k, cw + (w-cw)*k))
        return out
    outer = shape(1.00); inner = shape(0.60)
    base = len(verts)
    # 0: 环心；1..6 内环(闭)；7..12 外环(闭)
    verts.append(loc(cx, cw, 0.0112)); cols.append('n')
    for (u, w) in inner: verts.append(loc(u, w, 0.0062)); cols.append('n')
    for (u, w) in outer: verts.append(loc(u, w, 0.0020)); cols.append('g')
    K = 5
    for k in range(K):
        p = 1 + k; q = 1 + (k+1) % K
        P_ = 6 + k; Q_ = 6 + (k+1) % K
        tris.append((base, base+p, base+q))          # 内心 fan
        tris.append((base+p, base+P_, base+Q_))      # 环带
        tris.append((base+p, base+Q_, base+q))
# 结心（8 边小穹顶）
Kc = 8
kc = len(verts)
verts.append(loc(0, 0, 0.0120)); cols.append('g')
for k in range(Kc):
    ang = 2*np.pi*k/Kc
    u = 0.0072*np.cos(ang); w = 0.0105*np.sin(ang)
    verts.append(loc(u, w, 0.0042)); cols.append('g')
for k in range(Kc):
    tris.append((kc, kc+1+k, kc+1+(k+1) % Kc))
# 垂尾（两条，挂在结下）
for s in (+1, -1):
    tb = len(verts)
    # 3 行 × 2 列
    rows = [(-0.0075, s*0.0030, 0.0048), (-0.0230, s*0.0080, 0.0052), (-0.0380, s*0.0130, 0.0040)]
    for ri, (w, uc, hw) in enumerate(rows):
        for jx in (-1, +1):
            verts.append(loc(uc + jx*hw, w, 0.0028 + 0.0006*ri))
            cols.append('g' if ri == 2 else 'n')
    for ri in range(2):
        a = tb + ri*2; bq = tb + (ri+1)*2
        tris.append((a, a+1, bq+1)); tris.append((a, bq+1, bq))

V = np.array(verts); tris = np.array(tris)
print('single bow verts', len(V), 'tris', len(tris))
# 分部件绕序：环1 15tri / 环2 15tri / 结心 8 / 尾1 4 / 尾2 4
for (s0, s1, name) in [(0, 15, 'loopR'), (15, 30, 'loopL'), (30, 38, 'knot'), (38, 42, 'tailR'), (42, 46, 'tailL')]:
    t = tris[s0:s1]
    p0, p1, p2 = V[t[:, 0]], V[t[:, 1]], V[t[:, 2]]
    fr = ((np.cross(p1-p0, p2-p0)*en).sum(1) > 0).mean()
    if fr < 0.5:
        t = t[:, [0, 2, 1]]; tris[s0:s1] = t
    print('  %s facing +en before %.3f -> after %.3f' % (name, fr, ((np.cross(V[t[:,1]]-V[t[:,0]], V[t[:,2]]-V[t[:,0]])*en).sum(1) > 0).mean()))
# 法向（逐顶点光滑）
NV = np.zeros_like(V)
ff = np.cross(V[tris[:, 1]]-V[tris[:, 0]], V[tris[:, 2]]-V[tris[:, 0]])
for k in range(3):
    np.add.at(NV, tris[:, k], ff)
NV /= np.maximum(np.linalg.norm(NV, axis=1, keepdims=True), 1e-12)

Ucol = np.array([[U_NAVY if c == 'n' else U_GOLD, V_PAL] for c in cols])

# ---- 权重：最近裙面顶点（先投影到拟合平面排除凸起影响）----
def assign_weights(Vworld, cand_idx):
    Jn = np.zeros((len(Vworld), 4), np.uint8)
    Wn = np.zeros((len(Vworld), 4), np.float64)
    for i in range(len(Vworld)):
        d = np.linalg.norm(P1[cand_idx] - Vworld[i], axis=1)
        nn = cand_idx[int(np.argmin(d))]
        Jn[i] = J1[nn]; Wn[i] = W1[nn]
    return Jn, Wn


JR, WR = assign_weights(V, idxR)
# 左侧：坐标镜像
Vm = V.copy(); Vm[:, 0] *= -1
Nm = NV.copy(); Nm[:, 0] *= -1
tm = tris[:, [0, 2, 1]] + len(V)
JL, WL = assign_weights(Vm, idxL)
print('weights R sample joints', [list(x) for x in JR[::12][:5]])
print('weights L sample joints', [list(x) for x in JL[::12][:5]])

allP = np.concatenate([P, V, Vm], 0)
allN = np.concatenate([N, NV, Nm], 0)
allU = np.concatenate([U, Ucol, Ucol], 0)
allJ = np.concatenate([J0, JR, JL], 0)
allW = np.concatenate([W0, WR, WL], 0)
newI = np.concatenate([T.ravel(), (tris + n0).ravel(), (tm + n0).ravel()]).astype(np.uint16)
print('final m6 p0 verts', len(allP), 'tris', len(newI)//3, 'maxidx', newI.max())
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
print('bow bbox right: x %.4f..%.4f y %.4f..%.4f z %.4f..%.4f' % (V[:, 0].min(), V[:, 0].max(), V[:, 1].min(), V[:, 1].max(), V[:, 2].min(), V[:, 2].max()))