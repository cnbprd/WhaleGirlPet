# -*- coding: utf-8 -*-
"""v178 sole: 鞋底沿外扩台阶 + 跟块加高（把只有色带的平底做出「底沿/跟」的几何层次）.

起点 (读 v177 vrm 实测):
  - 鞋壳 mesh6 p5 前 1300v / 2520 tri: ring0..14 (每 36 列) + 3 圆顶环 + 2 封口点; 每侧 650v.
    UV: 鞋面 cell5 u=0.34375 (13,16,22), y<0.030 cell4 u=0.28125 (25,29,36) 仅色带; 底 y=YFLOOR=0.015 平底.
本版 (只改 p5 前 1300v 的 POSITION / NORMAL / TEXCOORD_0; 顶点数/索引/关节/权重/横带(1300..1491) 不动):
  - 鞋底沿线 Y_W(z): z<=-0.030 -> 0.042 (跟块), z>=-0.018 -> 0.030, 之间线性过渡;
  - 对 y < Y_W(z) 的壳顶点: 沿水平径向 (x - ring中心x, 朝外) 外扩 w = WELT_W * clip((Y_W - y)/(Y_W - 0.015), 0, 1), WELT_W=3.2mm;
    -> 底沿/跟块形成外扩斜裙, 底部轮廓比鞋面大 3mm, 侧视出现台阶; 底部平底(y=0.015)与顶面随之外移.
  - 同批顶点 UV 置为 cell4 (u=0.28125) 作为底/跟色带, 其余保持 cell5.
"""
import json, struct
import numpy as np

SRC = r"F:\WhaleGirlPet\3d\assets\models\whale_girl_b1_maid_v177_collar.vrm"
DST = r"F:\WhaleGirlPet\3d\assets\models\whale_girl_b1_maid_v178_sole.vrm"
WELT_W = 0.0050
Y_BOT = 0.015
Z_HEEL0, Z_HEEL1 = -0.036, -0.020
YW_HEEL, YW_FRONT = 0.050, 0.038
U_CELL5 = 0.34375
SHELF = 0.006
U_SOLE = 0.28125   # cell4 (25,29,36) 同族偏亮一档（cell12 会因 mip 串色出现彩虹条纹，弃）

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
I = acc(pr['indices']).ravel().astype(np.int64).copy()
print('p5 verts', len(P), 'tris', len(I)//3, 'uv uniq before', np.unique(np.round(U[:, 0], 5)))

P2 = P.copy(); U2 = U.copy()


def yw(z):
    t = np.clip((z-Z_HEEL0)/(Z_HEEL1-Z_HEEL0), 0, 1)
    return YW_HEEL + t*(YW_FRONT-YW_HEEL)


nmoved = 0
for off in (0, 650):
    for r in range(18):
        sl = slice(off+r*36, off+r*36+36)
        R = P[sl]
        cx = R[:, 0].mean()
        for i in range(sl.start, sl.stop):
            y = P2[i, 1]; z = P2[i, 2]
            Y = yw(z)
            if y < Y - 1e-9:
                w = WELT_W*np.clip((Y-y)/(Y-Y_BOT), 0, 1)
                dx = P2[i, 0]-cx
                if abs(dx) > 1e-6:
                    P2[i, 0] += np.sign(dx)*w
                nmoved += 1
                U2[i] = [U_SOLE, 0.5]
            else:
                U2[i] = [U_CELL5, 0.5]

print("moved", nmoved, "of 1300;  P delta max %.4f" % np.linalg.norm(P2[:1300]-P[:1300], axis=1).max())
for nm, arr in (("old", P), ("new", P2)):
    m = (arr[:650, 1] < 0.020)
    print("  %s floor verts %d  x %.4f..%.4f  z %.4f..%.4f" % (nm, m.sum(), arr[:650][m, 0].min(), arr[:650][m, 0].max(), arr[:650][m, 2].min(), arr[:650][m, 2].max()))
print("  welt verts moved: %d; heel zone(y<0.050,z<-0.02) moved %d" % (nmoved, ((P2[:650, 1] < 0.050) & (P2[:650, 1] > 0.030) & (P2[:650, 2] < -0.02) & (np.abs(P2[:650, 0]-P[:650, 0]) > 1e-9)).sum()))
print("  uv uniq after", np.unique(np.round(U2[:, 0], 5)))

# 法向重算 (用原索引中引用 <1300 的三角)
T = I.reshape(-1, 3)
m = (T < 1300).all(1)
fn = np.cross(P2[T[m, 1]]-P2[T[m, 0]], P2[T[m, 2]]-P2[T[m, 0]])
nn = np.zeros((1492, 3))
for a in range(3):
    np.add.at(nn, T[m, a], fn)
nn[:1300] = nn[:1300]/np.maximum(np.linalg.norm(nn[:1300], axis=1, keepdims=True), 1e-12)
N2 = Nn.copy(); N2[:1300] = nn[:1300]

pr['attributes']['POSITION'] = add_acc(P2, 5126, 'VEC3')
pr['attributes']['NORMAL'] = add_acc(N2, 5126, 'VEC3')
pr['attributes']['TEXCOORD_0'] = add_acc(U2, 5126, 'VEC2')

js2 = json.dumps(j, separators=(',', ':')).encode('utf-8')
js2 += b' '*((4-len(js2) % 4) % 4)
bn2 = bytes(bn); bn2 += b'\x00'*((4-len(bn2) % 4) % 4)
tot = 12+8+len(js2)+8+len(bn2)
out = struct.pack('<4sII', b'glTF', 2, tot)+struct.pack('<I4s', len(js2), b'JSON')+js2 + \
      struct.pack('<I4s', len(bn2), b'BIN\x00')+bn2
open(DST, 'wb').write(out)
print('wrote %s %d B' % (DST, len(out)))