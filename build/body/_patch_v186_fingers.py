# -*- coding: utf-8 -*-
"""v186 fingers: 连指手套手 → 四指分指手。
v179 建的手是「手掌 x0.487..0.549 + 单个连指圆顶 x0.549..0.601 + 拇指胶囊」。
本版删掉连指圆顶（m0 p0 中关节 51/70 且 |x|>0.5495 的顶点参与的三角，每手 208 tri），
在手掌端面 (x0.549) 补 16 tri 封盖，再从掌端长出 4 根独立手指（食指/中指/无名指/小指）：
  - 沿 z 排列（掌宽方向），中心 zc=-0.0248±{+0.0219(食), +0.0073(中), -0.0073(无名), -0.0219(小)}（间距 s=0.0146），
    指尖沿长度向两侧 splay：zoff(u)=zoff0*(1+0.22*u)  → 指缝 3.4mm→约 4mm，全身边缘可辨缺口；
  - 半径 r0=0.0056（根 0.0059），长 L = 0.050(食) / 0.057(中) / 0.053(无名) / 0.043(小)，
    起点 x=0.5380（嵌入掌内 11mm），指尖 y 微垂 −0.0025；圆顶 3 环半球 R=r_tip；
  - 每指 10 列：4 环柱 + 3 环半圆顶 + 1 顶尖 = 71v / 130tri；四指 284v / 520tri（每手）；
  - 权重 100% joint 51（x>0 Left）/ 70（x<0 Right）；UV 沿用 (0.86,0.55) 肤色；不挂旧指骨 52..66/71..85（空挂保持）。
  - 三角：115975 − 2×208 + 2×(16 + 520) = 116631（+656）。"""
import json, struct
import numpy as np

SRC = r"F:\WhaleGirlPet\3d\assets\models\whale_girl_b1_maid_v185_cuffwide.vrm"
DST = r"F:\WhaleGirlPet\3d\assets\models\whale_girl_b1_maid_v186_fingers.vrm"
UV_HAND = (0.86, 0.55)
FCOLS = 10
CY, CZ = 1.3930, -0.0248
X_SPLIT = 0.5495
X_PALM_END = 0.5490
FING = [  # (zoff0, L)
    (+0.0219, 0.050),   # 食指
    (+0.0073, 0.057),   # 中指
    (-0.0073, 0.053),   # 无名指
    (-0.0219, 0.043),   # 小指
]
R0 = 0.0056
SPLAY = 0.22
Y_DROOP = -0.0025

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


pr = j['meshes'][0]['primitives'][0]
assert sorted(pr['attributes'].keys()) == ['JOINTS_0', 'NORMAL', 'POSITION', 'TEXCOORD_0', 'WEIGHTS_0'], pr['attributes'].keys()
P = acc(pr['attributes']['POSITION']).astype(np.float64).copy()
N = acc(pr['attributes']['NORMAL']).astype(np.float64).copy()
U = acc(pr['attributes']['TEXCOORD_0']).astype(np.float64).copy()
J0 = acc(pr['attributes']['JOINTS_0']).astype(np.uint8).copy()
W0 = acc(pr['attributes']['WEIGHTS_0']).astype(np.float64).copy()
I = acc(pr['indices']).ravel().astype(np.int64).copy()
n0 = len(P); T = I.reshape(-1, 3)
print('m0 p0 verts', n0, 'tris', len(T))

hL = (J0[:, 0] == 51) & (W0[:, 0] > 0.999) & (P[:, 0] > 0.486)
hR = (J0[:, 0] == 70) & (W0[:, 0] > 0.999) & (P[:, 0] < -0.486)
print('hand verts L', hL.sum(), 'R', hR.sum())
fL = hL & (P[:, 0] > X_SPLIT); fR = hR & (P[:, 0] < -X_SPLIT)
print('finger-cap verts L', fL.sum(), 'R', fR.sum())
fz = fL | fR
delm = fz[T].any(1)
print('del tris', delm.sum())
Tk = T[~delm]
print('kept tris', len(Tk))
hp = P[hL]
print('palm L bbox x %.4f..%.4f y %.4f..%.4f z %.4f..%.4f' % (hp[:, 0].min(), hp[:, 0].max(), hp[:, 1].min(), hp[:, 1].max(), hp[:, 2].min(), hp[:, 2].max()))
wy = hp[hp[:, 0] > X_PALM_END-0.0005]
print('end ring x=%.4f y %.4f..%.4f z %.4f..%.4f' % (X_PALM_END, wy[:, 1].min(), wy[:, 1].max(), wy[:, 2].min(), wy[:, 2].max()))


def sup(cy, cz, hy, hz, n, cols):
    th = 2*np.pi*np.arange(cols)/cols
    c, s = np.cos(th), np.sin(th)
    z = cz + hz*np.sign(c)*np.abs(c)**(2.0/n)
    y = cy + hy*np.sign(s)*np.abs(s)**(2.0/n)
    return y, z


# ---- 右手 (x>0) 新几何 ----
verts = []; tris = []
# 1) 掌端封盖：16 列超椭圆环（与 v179 palm 末环同参数 n=2.5, hy0.0120, hz0.0278, cy1.3930, cz-0.0248）
y, z = sup(CY, CZ, 0.0120, 0.0278, 2.5, 16)
ring16 = np.stack([np.full(16, X_PALM_END-0.0002), y, z], 1)
verts.append(ring16)
cw = np.array([[X_PALM_END-0.0002, CY, CZ]])
verts.append(cw)
cap_c = len(ring16)
cap_tris = []
for k in range(16):
    cap_tris.append((k, (k+1) % 16, cap_c))
tris += cap_tris
base = len(verts)

# 2) 四指
for fi, (zoff0, L) in enumerate(FING):
    def ring_at(s, r):
        u = max(0.0, min(1.0, s/L))
        x = X_PALM_END + s
        yc = CY + Y_DROOP*u
        zc = CZ + zoff0*(1+SPLAY*u)
        th = 2*np.pi*np.arange(FCOLS)/FCOLS
        yy = yc + r*np.sin(th); zz = zc + r*np.cos(th)
        return np.stack([np.full(FCOLS, x), yy, zz], 1)
    stations = [(-0.0110, R0*1.05), (0.0000, R0*0.98), (0.45*L, R0*0.93), (0.80*L, R0*0.90)]
    r_tip = R0*0.88
    rings = [ring_at(s, r) for (s, r) in stations]
    s_c = 0.80*L
    u_c = 1.0
    yc_t = CY + Y_DROOP*u_c; zc_t = CZ + zoff0*(1+SPLAY*u_c)
    for phi in (40, 70, 82):
        rings.append(ring_at(s_c + r_tip*np.sin(np.radians(phi)), r_tip*np.cos(np.radians(phi))))
    vb = sum(len(a) for a in verts)   # 顶点基址（不是数组块数）
    for rr in rings:
        verts.append(rr)
    tip = np.array([[X_PALM_END + s_c + r_tip, yc_t, zc_t]])
    verts.append(tip)
    tipi = sum(len(a) for a in verts)-1
    nr = len(rings)
    for i in range(nr-1):
        a = vb + i*FCOLS; bq = vb + (i+1)*FCOLS
        for k in range(FCOLS):
            k2 = (k+1) % FCOLS
            tris.append((a+k, a+k2, bq+k2)); tris.append((a+k, bq+k2, bq+k))
    last = vb + (nr-1)*FCOLS
    for k in range(FCOLS):
        tris.append((last+k, last+(k+1) % FCOLS, tipi))

V = np.concatenate(verts, 0)
tris = np.array(tris)
print('right new verts', len(V), 'tris', len(tris))


def fix_part(V, tris, sl, want_fn):
    t = tris[sl]
    p0, p1, p2 = V[t[:, 0]], V[t[:, 1]], V[t[:, 2]]
    f = np.cross(p1-p0, p2-p0)
    cen = (p0+p1+p2)/3
    neg = ((f*want_fn(cen)).sum(1) < 0).mean()
    print('  part flip frac before %.3f' % neg)
    if neg > 0.5:
        t = t[:, [0, 2, 1]]
    out = tris.copy(); out[sl] = t
    return out


def want_cap(cen):
    w = np.zeros_like(cen); w[:, 0] = 1.0
    return w


tri_out = tris.copy()
tri_out = fix_part(V, tri_out, slice(0, 16), want_cap)
# 每根手指 130 个三角：环段 120（环 0..6 之间 6 段×20）+ 顶扇 10
for fi, (zoff0, L) in enumerate(FING):
    s0 = 16 + fi*130

    def want_axis(cen, zoff0=zoff0, L=L):
        u = np.clip((cen[:, 0] - X_PALM_END)/L, 0.0, 0.92)
        ax = np.stack([cen[:, 0], CY + Y_DROOP*u, CZ + zoff0*(1+SPLAY*u)], 1)
        return cen - ax

    def want_tip(cen, zoff0=zoff0, L=L):
        r_tip = R0*0.88
        C = np.array([X_PALM_END + 0.80*L, CY + Y_DROOP, CZ + zoff0*(1+SPLAY)])
        return cen - C

    tri_out = fix_part(V, tri_out, slice(s0, s0+120), want_axis)
    tri_out = fix_part(V, tri_out, slice(s0+120, s0+130), want_tip)
    # 复核：环段朝外占比
    t = tri_out[s0:s0+120]
    p0, p1, p2 = V[t[:, 0]], V[t[:, 1]], V[t[:, 2]]
    cen = (p0+p1+p2)/3
    f = np.cross(p1-p0, p2-p0)
    print('  finger%d ring outward frac %.3f' % (fi, ((f*want_axis(cen)).sum(1) > 0).mean()))
    t = tri_out[s0+120:s0+130]
    p0, p1, p2 = V[t[:, 0]], V[t[:, 1]], V[t[:, 2]]
    cen = (p0+p1+p2)/3
    f = np.cross(p1-p0, p2-p0)
    print('  finger%d tip outward frac %.3f' % (fi, ((f*want_tip(cen)).sum(1) > 0).mean()))


def smooth_normals(V, tris):
    NN = np.zeros_like(V)
    f = np.cross(V[tris[:, 1]]-V[tris[:, 0]], V[tris[:, 2]]-V[tris[:, 0]])
    for k in range(3):
        np.add.at(NN, tris[:, k], f)
    return NN/np.maximum(np.linalg.norm(NN, axis=1, keepdims=True), 1e-12)


NV = smooth_normals(V, tri_out)
outV = V - np.stack([V[:, 0], np.full(len(V), CY), np.full(len(V), CZ)], 1)
print('normals outward frac (外表面) %.3f' % ((NV*outV).sum(1) > 0).mean())

Vm = V.copy(); Vm[:, 0] *= -1
Nm = NV.copy(); Nm[:, 0] *= -1
tm = tri_out[:, [0, 2, 1]] + len(V)

allP = np.concatenate([P, V, Vm], 0)
allN = np.concatenate([N, NV, Nm], 0)
allU = np.concatenate([U, np.tile(UV_HAND, (len(V)*2, 1))], 0)
allJ = np.concatenate([J0, np.tile(np.array([51, 0, 0, 0], np.uint8), (len(V), 1)), np.tile(np.array([70, 0, 0, 0], np.uint8), (len(V), 1))], 0)
allW = np.concatenate([W0, np.tile(np.array([1.0, 0, 0, 0]), (len(V)*2, 1))], 0)
newI = np.concatenate([Tk.ravel(), (tri_out + n0).ravel(), (tm + n0).ravel()]).astype(np.uint16)
print('final verts', len(allP), 'tris', len(newI)//3, 'max idx', newI.max())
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
print('new hand geom bbox right: x %.4f..%.4f y %.4f..%.4f z %.4f..%.4f' % (V[:, 0].min(), V[:, 0].max(), V[:, 1].min(), V[:, 1].max(), V[:, 2].min(), V[:, 2].max()))
# 指缝最小间隙估算（中段）: 2*(0.0146*1.1 - R0*0.93)
print('gap mid approx mm %.1f, tip approx mm %.1f' % ((0.0146*1.10 - R0*0.93)*2000, (0.0146*1.22 - R0*0.90)*2000))