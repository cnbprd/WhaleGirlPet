# -*- coding: utf-8 -*-
"""v180 clean: 全模零面积(退化)三角清理。
v177 鞋壳夹列(vv 重合)留下 426 个零面积三角，v176 之前头发/耳鳍/呆毛/鲸鱼标也有零面积三角；它们不渲染但占索引、干扰后续工具统计。
本版仅从各 prim 的索引表里删去面积 < 1e-10 m^2 的三角；顶点/属性/关节/权重/材质/节点均不动。"""
import json, struct
import numpy as np

SRC = r"F:\WhaleGirlPet\3d\assets\models\whale_girl_b1_maid_v179_hand.vrm"
DST = r"F:\WhaleGirlPet\3d\assets\models\whale_girl_b1_maid_v180_clean.vrm"
AREA_EPS = 1e-10

b = open(SRC, 'rb').read()
jl = struct.unpack_from('<I', b, 12)[0]
j = json.loads(b[20:20+jl])
bn = bytearray(b[20+jl+8:20+jl+8+struct.unpack_from('<I', b, 20+jl)[0]])
CT = {5126: '<f4', 5123: '<u2', 5121: 'u1', 5125: '<u4'}
NC = {'VEC3': 3, 'VEC2': 2, 'SCALAR': 1, 'VEC4': 4}


def acc(ai):
    a = j['accessors'][ai]; bv = j['bufferViews'][a['bufferView']]
    o = bv.get('byteOffset', 0) + a.get('byteOffset', 0)
    return np.frombuffer(bytes(bn), dtype=CT[a['componentType']], count=a['count']*NC[a['type']], offset=o).reshape(a['count'], -1)


def add_acc(arr, ctype, atype):
    global bn
    if len(bn) % 4:
        bn = bn + b'\x00'*(4-len(bn) % 4)
    off = len(bn); raw = np.ascontiguousarray(arr).astype(CT[ctype]).tobytes(); bn = bn + raw
    j['bufferViews'].append({'buffer': 0, 'byteOffset': off, 'byteLength': len(raw)})
    j['accessors'].append({'bufferView': len(j['bufferViews'])-1, 'componentType': ctype, 'count': len(arr), 'type': atype})
    return len(j['accessors'])-1


tot_del = 0
for mi, m in enumerate(j['meshes']):
    for pi, pr in enumerate(m['primitives']):
        P = acc(pr['attributes']['POSITION']).astype(np.float64)
        I = acc(pr['indices']).ravel().astype(np.int64)
        T = I.reshape(-1, 3)
        a, b1, c = P[T[:, 0]], P[T[:, 1]], P[T[:, 2]]
        ar = 0.5*np.linalg.norm(np.cross(b1-a, c-a), axis=1)
        z = ar < AREA_EPS
        if z.sum() == 0:
            continue
        T2 = T[~z]
        pr['indices'] = add_acc(T2.ravel().astype(np.uint16), 5123, 'SCALAR')
        print('m%d p%d: del %d zero tris (min area before %.3e), left %d' % (mi, pi, z.sum(), ar.min(), len(T2)))
        tot_del += int(z.sum())
print('total deleted', tot_del)

# 复核
n = 0
for m in j['meshes']:
    for pr in m['primitives']:
        n += j['accessors'][pr['indices']]['count']//3
print('tris after', n)
js2 = json.dumps(j, separators=(',', ':')).encode('utf-8'); js2 += b' '*((4-len(js2) % 4) % 4)
bn2 = bytes(bn); bn2 += b'\x00'*((4-len(bn2) % 4) % 4)
tot = 12+8+len(js2)+8+len(bn2)
out = struct.pack('<4sII', b'glTF', 2, tot)+struct.pack('<I4s', len(js2), b'JSON')+js2+struct.pack('<I4s', len(bn2), b'BIN\x00')+bn2
open(DST, 'wb').write(out)
print('wrote', DST, len(out))