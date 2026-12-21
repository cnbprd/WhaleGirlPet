# -*- coding: utf-8 -*-
"""v175 strap: 玛丽珍横带 + 外侧金色带扣（贴片式，不做外凸圆管）.

起点 (读 v174 vrm 实测):
  - 鞋壳 = mesh6 p5: 15 站 x 36 列(ring0..14, z -0.0915..0.1460) + 3 圆顶环 + 2 顶点 = 650v/侧,
    其中 ring0..7 为开口环(顶缘 y0.0855..0.094 截断), ring8 起为整圈闭合:
      ring7 z=0.0272 (鞋口前缘), ring8 z=0.0442 (顶 y=0.0873, x 0.0476..0.1430), ring9 z=0.0612 (顶 y=0.0745).
  - 材质 cell5 (13,16,22) 深藏青鞋面, y<0.030 cell4 (25,29,36) 鞋底沿.
  - 立绘 ref_legs.png: 藏青玛丽珍, 横带自鞋侧近底沿起跨过脚背, 外侧一枚金扣.
本版 (只动 mesh6 p5, 追加顶点/三角, 不改原 1300v/2520 三角, 不改 UV 图集/骨骼):
  A. 横带: 沿 ring8->ring9 之间 (z 0.0458..0.0604, 宽 14.6mm) 的鞋面规则曲面,
     列 k=8..27 (20 列, 20° 含两端, 外/内侧均落到 y≈0.038, 距底沿 ~9mm), 4 行截面:
       (ZA, SINK=-0.6mm) -> (ZA+1.0mm, H=+2.4mm) -> (ZB-1.0mm, H) -> (ZB, SINK)
     外法向 = 环心(bounding-box 中点) xy 径向; UV cell4; 关节同鞋壳 (97 / 110), 权重 1.
  B. 带扣: 横带外侧面 (外侧列 f 11.0..12.4, z 0.0480..0.0582) 上 1.0mm 的 3x3 网格挖去中心格
     的 8 格空心金框 (bar 约 2.3mm), UV cell2 金 (221,181,77). 左右脚用 f -> 36-f 镜像保证都在外侧.
"""
import json, struct
import numpy as np

SRC = r"F:\WhaleGirlPet\3d\assets\models\whale_girl_b1_maid_v174_apron.vrm"
DST = r"F:\WhaleGirlPet\3d\assets\models\whale_girl_b1_maid_v175_strap.vrm"

NG = 36
Z8, Z9 = 0.0442, 0.0612
K0, K1 = 8, 27
ZA, ZB = 0.0458, 0.0604
H = 0.0024
BEV = 0.0010
SINK = -0.0006
U_CELL4, U_CELL2 = 0.28125, 0.15625
GOLD_E = 0.0010
FA, FB = 11.0, 12.4
BAR_F = 0.30
BAR_Z = 0.0022
ZM0, ZM1 = 0.0022, 0.0022
J_L, J_R, J_PAD = 97, 110, 112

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


pr = j['meshes'][6]['primitives'][5]
P = acc(pr['attributes']['POSITION']).astype(np.float64).copy()
Nn = acc(pr['attributes']['NORMAL']).astype(np.float64).copy()
U = acc(pr['attributes']['TEXCOORD_0']).astype(np.float64).copy()
Jt = acc(pr['attributes']['JOINTS_0']).astype(np.uint8).copy()
Wt = acc(pr['attributes']['WEIGHTS_0']).astype(np.float64).copy()
I0 = acc(pr['indices']).ravel().astype(np.int64).copy()
assert len(P) == 1300 and len(I0) == 2520*3 and len(Jt) == 1300


def add_quad(T, a, b_, c, d, ref, V):
    n = np.cross(V[b_] - V[a], V[c] - V[a])
    if np.dot(n, ref) >= 0:
        T.append((a, b_, c)); T.append((a, c, d))
    else:
        T.append((a, c, b_)); T.append((a, d, c))


newP, newT, newU, newJ = [], [], [], []
for side in (1, -1):
    off = 0 if side > 0 else 650
    Q = P[off:off+650]
    r8 = Q[8*NG:9*NG]; r9 = Q[9*NG:10*NG]
    c8 = np.array([(r8[:, 0].min()+r8[:, 0].max())/2, (r8[:, 1].min()+r8[:, 1].max())/2])
    c9 = np.array([(r9[:, 0].min()+r9[:, 0].max())/2, (r9[:, 1].min()+r9[:, 1].max())/2])

    def pt(f, z, extra):
        ff = f if side > 0 else (35.0 - f)
        k0 = int(np.floor(ff)); a = ff - k0; ka = k0 % NG; kb = (k0+1) % NG
        p8 = r8[ka]*(1-a) + r8[kb]*a
        p9 = r9[ka]*(1-a) + r9[kb]*a
        t = (z - Z8)/(Z9 - Z8)
        p = p8*(1-t) + p9*t
        c = c8*(1-t) + c9*t
        d = p[:2] - c
        d = d/(np.linalg.norm(d) + 1e-12)
        out = p.copy()
        out[0] += d[0]*extra; out[1] += d[1]*extra
        return out, d

    V = []; T = []; UV = []
    cols = list(range(K0, K1+1))
    rows = [(ZA, SINK), (ZA+BEV, H), (ZB-BEV, H), (ZB, SINK)]
    for f in cols:
        for (z, ex) in rows:
            V.append(pt(f, z, ex)[0]); UV.append([U_CELL4, 0.5])
    for ci in range(len(cols)-1):
        for (ra, rb, kind) in ((0, 1, -1), (1, 2, 0), (2, 3, 1)):
            i0 = (ci*4+ra, ci*4+rb, (ci+1)*4+rb, (ci+1)*4+ra)
            if kind == 0:
                _, dd = pt((cols[ci]+cols[ci+1])/2.0, (ZA+ZB)/2.0, 0.0)
                ref = np.array([dd[0], dd[1], 0.0])
            else:
                ref = np.array([0.0, 0.0, float(kind)])
            add_quad(T, i0[0], i0[1], i0[2], i0[3], ref, V)
    f0 = cols[0]; fL = cols[-1]
    refL = pt(f0-0.6, (ZA+ZB)/2, 0.0)[0] - pt(f0, (ZA+ZB)/2, 0.0)[0]
    add_quad(T, 0, 1, 2, 3, refL, V)
    e = (len(cols)-1)*4
    refR = pt(fL+0.6, (ZA+ZB)/2, 0.0)[0] - pt(fL, (ZA+ZB)/2, 0.0)[0]
    add_quad(T, e, e+1, e+2, e+3, refR, V)
    n_strap = len(V)
    # 带扣: 3x3 网格去中心格
    fs = [FA, FA+BAR_F, FB-BAR_F, FB]
    zs = [ZA+ZM0, ZA+ZM0+BAR_Z, ZB-ZM1-BAR_Z, ZB-ZM1]
    bi = len(V)
    for f in fs:
        for z in zs:
            V.append(pt(f, z, H+GOLD_E)[0]); UV.append([U_CELL2, 0.5])

    def gv(i, k):
        return bi + i*4 + k
    for i in range(3):
        for k in range(3):
            if i == 1 and k == 1:
                continue
            _, dd = pt((fs[i]+fs[i+1])/2, (zs[k]+zs[k+1])/2, 0.0)
            ref = np.array([dd[0], dd[1], 0.0])
            add_quad(T, gv(i, k), gv(i+1, k), gv(i+1, k+1), gv(i, k+1), ref, V)

    V = np.array(V); T = np.array(T, dtype=np.int64)
    print('side %+d: strap %dv, buckle %dv, total %dv / %d tris' % (side, n_strap, len(V)-n_strap, len(V), len(T)))
    newP.append(V); newT.append(T); newU.append(np.array(UV))
    newJ.append(np.stack([np.full(len(V), J_L if side > 0 else J_R, dtype=np.uint8),
                          np.full(len(V), J_PAD, dtype=np.uint8), np.full(len(V), J_PAD, dtype=np.uint8),
                          np.full(len(V), J_PAD, dtype=np.uint8)], 1))

stP = np.concatenate(newP); stT = np.concatenate(newT); stU = np.concatenate(newU); stJ = np.concatenate(newJ)
n_old = len(P)
# 新顶点法向: 仅由新三角累计
nn = np.zeros_like(stP)
fn = np.cross(stP[stT[:, 1]]-stP[stT[:, 0]], stP[stT[:, 2]]-stP[stT[:, 0]])
for a in range(3):
    np.add.at(nn, stT[:, a], fn)
stN = nn/np.maximum(np.linalg.norm(nn, axis=1, keepdims=True), 1e-12)
stT = stT + n_old

allP = np.concatenate([P, stP]); allN = np.concatenate([Nn, stN]); allU = np.concatenate([U, stU])
allJ = np.concatenate([Jt, stJ]); allW = np.concatenate([Wt, np.tile([1.0, 0, 0, 0], (len(stP), 1))])
allI = np.concatenate([I0, stT.ravel()])

print('total verts %d tris %d' % (len(allP), len(allI)//3))
print('strap bbox', np.round(stP[:80].min(0), 4), np.round(stP[:80].max(0), 4))
print('joints strap uniq', np.unique(stJ[:, 0]))

pr['attributes']['POSITION'] = add_acc(allP, 5126, 'VEC3')
pr['attributes']['NORMAL'] = add_acc(allN, 5126, 'VEC3')
pr['attributes']['TEXCOORD_0'] = add_acc(allU, 5126, 'VEC2')
pr['attributes']['JOINTS_0'] = add_acc(allJ, 5121, 'VEC4')
pr['attributes']['WEIGHTS_0'] = add_acc(allW, 5126, 'VEC4')
pr['indices'] = add_acc(allI.astype(np.uint16), 5123, 'SCALAR')
print('p5 updated: %d tris' % (len(allI)//3))

js2 = json.dumps(j, separators=(',', ':')).encode('utf-8')
js2 += b' '*((4-len(js2) % 4) % 4)
bn2 = bytes(bn); bn2 += b'\x00'*((4-len(bn2) % 4) % 4)
tot = 12+8+len(js2)+8+len(bn2)
out = struct.pack('<4sII', b'glTF', 2, tot)+struct.pack('<I4s', len(js2), b'JSON')+js2 + \
      struct.pack('<I4s', len(bn2), b'BIN\x00')+bn2
open(DST, 'wb').write(out)
print('wrote %s %d B' % (DST, len(out)))