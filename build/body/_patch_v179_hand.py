# -*- coding: utf-8 -*-
"""v179 hand: 重做双手 — 旧手是 2.6cm 小团块+1cm 指桩+3cm 针状拇指（渲染里看成白色尖锥/刀片）。
本版删掉旧手三角（|x|>0.499 的顶点参与的三角），在腕环(x≈0.4966)外新建「连指手套式」圆润手掌：
  - 手掌 6 段超椭圆截面 (x 0.487..0.549) + 指套圆顶 (x 0.549..0.601) + 拇指胶囊(长 3.2cm, R 5.8mm, 朝 +z 前外)
  - 新顶点权重全部 100% 挂手骨（x>0: joint 51 J_Bip_L_Hand；x<0: joint 70 J_Bip_R_Hand）
  - UV 固定 (0.86,0.55) 肤色（body 图集 _10 在 u0.8..0.9,v0.55 实测 (250,235,222)）
  - 只改 mesh0 p0；旧手顶点保留在 accessor 中但不再被索引引用（孤立，无害）。
"""
import json, struct
import numpy as np

SRC = r"F:\WhaleGirlPet\3d\assets\models\whale_girl_b1_maid_v178_sole.vrm"
DST = r"F:\WhaleGirlPet\3d\assets\models\whale_girl_b1_maid_v179_hand.vrm"
CUT = 0.499
COLS = 16
TCOLS = 10
UV_HAND = (0.86, 0.55)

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
n51 = j['nodes'][sk[51]].get('name'); n70 = j['nodes'][sk[70]].get('name')
print('joint51', n51, 'joint70', n70)
assert 'L_Hand' in n51 and 'R_Hand' in n70

pr = j['meshes'][0]['primitives'][0]
P = acc(pr['attributes']['POSITION']).astype(np.float64).copy()
N = acc(pr['attributes']['NORMAL']).astype(np.float64).copy()
U = acc(pr['attributes']['TEXCOORD_0']).astype(np.float64).copy()
J0 = acc(pr['attributes']['JOINTS_0']).astype(np.uint8).copy()
W0 = acc(pr['attributes']['WEIGHTS_0']).astype(np.float64).copy()
I = acc(pr['indices']).ravel().astype(np.int64).copy()
n0 = len(P)
T = I.reshape(-1, 3)
print('p0 verts', n0, 'tris', len(T))

# ---- 1. 删旧手三角（任一顶点 |x|>CUT） ----
ax = np.abs(P[:, 0])
delm = (ax[T] > CUT).any(1)
print('del tris', delm.sum(), '左右', (ax[T][delm][:, :, 0] if False else 0) or '')
Tk = T[~delm]
print('kept tris', len(Tk))


def sup(cy, cz, hy, hz, n, cols):
    th = 2*np.pi*np.arange(cols)/cols
    c, s = np.cos(th), np.sin(th)
    z = cz + hz*np.sign(c)*np.abs(c)**(2.0/n)
    y = cy + hy*np.sign(s)*np.abs(s)**(2.0/n)
    return y, z


rings = []   # list of (cols, array (cols,3)) ; 顺序沿 +x
# ---- 手掌 7 环 ----
palm = [
    (0.4870, 1.3960, -0.0278, 0.0155, 0.0226, 2.2),
    (0.4980, 1.3958, -0.0272, 0.0148, 0.0248, 2.4),
    (0.5090, 1.3950, -0.0262, 0.0138, 0.0272, 2.6),
    (0.5200, 1.3942, -0.0254, 0.0130, 0.0285, 2.7),
    (0.5310, 1.3936, -0.0250, 0.0126, 0.0290, 2.7),
    (0.5420, 1.3932, -0.0248, 0.0124, 0.0288, 2.6),
    (0.5490, 1.3930, -0.0248, 0.0120, 0.0278, 2.5),
]
for (x, cy, cz, hy, hz, n) in palm:
    y, z = sup(cy, cz, hy, hz, n, COLS)
    rings.append(np.stack([np.full(COLS, x), y, z], 1))
# ---- 指套圆顶 6 环 + 顶点 ----
for k in range(1, 7):
    u = k/7.0
    sc = (1.0 - u**3)**0.5
    x = 0.5490 + 0.052*u
    cy = 1.3930 - 0.0020*u; cz = -0.0248 + 0.0030*u
    hy = 0.0120*sc; hz = (0.0278 - 0.0020*u)*sc; n = 2.5 - 0.3*u
    y, z = sup(cy, cz, hy, hz, n, COLS)
    rings.append(np.stack([np.full(COLS, x), y, z], 1))
cap = np.array([0.5490+0.052, 1.3930-0.0020, -0.0248+0.0030])   # 指尖

# ---- 拇指胶囊 ----
tb = np.array([0.5170, 1.3900, -0.0060])
td = np.array([0.50, -0.10, 0.86]); td /= np.linalg.norm(td)
e1 = np.cross(td, [0, 1, 0]); e1 /= np.linalg.norm(e1)
e2 = np.cross(td, e1)
tprof = [(0.000, 0.0064), (0.010, 0.0064), (0.020, 0.0062)]
s_c, R_t = 0.026, 0.0058
for phi in (35, 65, 85):
    tprof.append((s_c + R_t*np.sin(np.radians(phi)), R_t*np.cos(np.radians(phi))))
trings = []
for (s, r) in tprof:
    th = 2*np.pi*np.arange(TCOLS)/TCOLS
    ring = tb + np.outer(np.full(TCOLS, s), td) + r*(np.outer(np.cos(th), e1) + np.outer(np.sin(th), e2))
    trings.append(ring)
tcap = tb + td*(s_c + R_t)

# ---- 组装右手 (x>0) 顶点与三角 ----
nr = len(rings); nt = len(trings)
base_cap = nr*COLS
tbase = base_cap + 1
tcap_i = tbase + nt*TCOLS
verts = list(rings) + [cap[None, :]] + list(trings) + [tcap[None, :]]
V = np.concatenate(verts, 0)
print("right new verts", len(V), "cap", base_cap, "thumb base", tbase, "tcap", tcap_i)
assert len(V) == tcap_i + 1

tris = []
for i in range(nr-1):
    a = i*COLS; bq = (i+1)*COLS
    for k in range(COLS):
        k2 = (k+1) % COLS
        tris.append((a+k, a+k2, bq+k2)); tris.append((a+k, bq+k2, bq+k))
last = (nr-1)*COLS
for k in range(COLS):
    tris.append((last+k, last+(k+1) % COLS, base_cap))
nt = len(trings)
for i in range(nt-1):
    a = tbase+i*TCOLS; bq = tbase+(i+1)*TCOLS
    for k in range(TCOLS):
        k2 = (k+1) % TCOLS
        tris.append((a+k, a+k2, bq+k2)); tris.append((a+k, bq+k2, bq+k))
lastt = tbase+(nt-1)*TCOLS
for k in range(TCOLS):
    tris.append((lastt+k, lastt+(k+1) % TCOLS, tcap_i))
tris = np.array(tris)
print('right new tris', len(tris))


def fix_part(tris, V, mask, want_fn):
    t = tris[mask]
    p0, p1, p2 = V[t[:, 0]], V[t[:, 1]], V[t[:, 2]]
    f = np.cross(p1-p0, p2-p0)
    cen = (p0+p1+p2)/3
    ok = (f*want_fn(cen)).sum(1)
    neg = (ok < 0).mean()
    print("  part flip frac before %.3f" % neg)
    if neg > 0.5:
        t = t[:, [0, 2, 1]]
    return t


def want_main(cen):
    axis = np.stack([cen[:, 0], np.full(len(cen), 1.3940), np.full(len(cen), -0.0255)], 1)
    return cen - axis


def want_thumb(cen):
    rel = cen - tb
    s_par = rel @ td
    w = rel - np.outer(s_par, td)          # 径向（相对轴）
    cap = s_par > 0.0245                    # 端帽半球区: 加轴向
    w[cap] = w[cap] + np.outer(s_par[cap]-0.0245, td)
    return w


palm_mask = np.zeros(len(tris), bool); palm_mask[: (nr-1)*COLS*2 + COLS] = True
thu_mask = ~palm_mask
tri_out = np.zeros_like(tris)
tri_out[palm_mask] = fix_part(tris, V, palm_mask, want_main)
tri_out[thu_mask] = fix_part(tris, V, thu_mask, want_thumb)

# ---- 法向 ----
def smooth_normals(V, tris):
    NN = np.zeros_like(V)
    f = np.cross(V[tris[:, 1]]-V[tris[:, 0]], V[tris[:, 2]]-V[tris[:, 0]])
    for k in range(3):
        np.add.at(NN, tris[:, k], f)
    return NN/np.maximum(np.linalg.norm(NN, axis=1, keepdims=True), 1e-12)

NV = smooth_normals(V, tri_out)
chk = ((NV*(V - np.array([V[:, 0], np.full(len(V), 1.394), np.full(len(V), -0.0255)]).T))).sum(1)
print('palm/finger outward check frac>0: %.3f' % (chk[:base_cap+1] > 0).mean())

# 顶点顺序: 确保三角绕序一致——重新用 fix 后按 normal 判定
# ---- 镜像左手 ----
Vm = V.copy(); Vm[:, 0] *= -1
Nm = NV.copy(); Nm[:, 0] *= -1
tm = tri_out[:, [0, 2, 1]] + len(V) + n0

allP = np.concatenate([P, V, Vm], 0)
allN = np.concatenate([N, NV, Nm], 0)
allU = np.concatenate([U, np.tile(UV_HAND, (len(V)*2, 1)), np.zeros((0, 2))], 0)
allJ = np.concatenate([J0, np.tile(np.array([51, 0, 0, 0], np.uint8), (len(V), 1)), np.tile(np.array([70, 0, 0, 0], np.uint8), (len(V), 1))], 0)
allW = np.concatenate([W0, np.tile(np.array([1.0, 0, 0, 0]), (len(V), 1)), np.tile(np.array([1.0, 0, 0, 0]), (len(V), 1))], 0)

newI = np.concatenate([Tk.ravel(), (tri_out + n0).ravel(), tm.ravel()]).astype(np.uint16)
print('final verts', len(allP), 'tris', len(newI)//3, 'max idx', newI.max())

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
print('new hand bbox right: x %.4f..%.4f y %.4f..%.4f z %.4f..%.4f' % (V[:, 0].min(), V[:, 0].max(), V[:, 1].min(), V[:, 1].max(), V[:, 2].min(), V[:, 2].max()))