# -*- coding: utf-8 -*-
"""v197 morphzero: 处理台账遗留⑨「m3 Face 6 prim 各带 95 targets 属性未压」。
m3 Face 6 prim x 95 targets = 570 morph（硬约束不变）；实测 298 个 target 的 POSITION/NORMAL 全为 0（共 1,246,392 B）。
做法：全零 target 的 accessor 不删，只把 bufferView 改指向「同 count 的共享全零 bufferView」（每种 count 一个，追加到末尾）；
      原孤儿 bufferView 从列表删除并按新顺序重建 BIN。accessor 索引、target 索引、数量、数值语义全部不变。"""
import json, struct
import numpy as np

SRC = r"F:\WhaleGirlPet\3d\assets\models\whale_girl_b1_maid_v196_pngopt.vrm"
DST = r"F:\WhaleGirlPet\3d\assets\models\whale_girl_b1_maid_v197_morphzero.vrm"
CT = {5126: '<f4', 5123: '<u2', 5121: 'u1', 5125: '<u4'}
NC = {'VEC3': 3, 'VEC2': 2, 'SCALAR': 1, 'VEC4': 4, 'MAT4': 16}

b = open(SRC, 'rb').read()
jl = struct.unpack_from('<I', b, 12)[0]
j = json.loads(b[20:20 + jl])
bl = struct.unpack_from('<I', b, 20 + jl)[0]
B0 = b[20 + jl + 8: 20 + jl + 8 + bl]


def acc(jj, bb, ai):
    a = jj['accessors'][ai]; bv = jj['bufferViews'][a['bufferView']]
    o = bv.get('byteOffset', 0) + a.get('byteOffset', 0)
    return np.frombuffer(bb, dtype=CT[a['componentType']], count=a['count'] * NC[a['type']], offset=o).reshape(a['count'], -1)


m3 = j['meshes'][3]['primitives']
zero_t = []
for pi, pr in enumerate(m3):
    n = j['accessors'][pr['attributes']['POSITION']]['count']
    for ti, t in enumerate(pr['targets']):
        ok = True
        for k, ai in t.items():
            a = j['accessors'][ai]
            assert a['count'] == n and a['type'] == 'VEC3' and a['componentType'] == 5126, (pi, ti, k)
            if np.abs(acc(j, B0, ai)).max() > 0:
                ok = False; break
        if ok:
            zero_t.append((pi, ti, n))
print('m3 prims', len(m3), 'targets total', sum(len(p['targets']) for p in m3), 'zero targets', len(zero_t))

orph_acc = set()
for pi, ti, n in zero_t:
    orph_acc.update(m3[pi]['targets'][ti].values())
orph_bv = {j['accessors'][ai]['bufferView'] for ai in orph_acc}
refcnt = {}
for a in j['accessors']:
    if 'bufferView' in a:
        refcnt[a['bufferView']] = refcnt.get(a['bufferView'], 0) + 1
bad = [bv for bv in orph_bv if refcnt.get(bv, 0) != 1]
assert not bad, bad
old_bytes = sum(j['bufferViews'][bv]['byteLength'] for bv in orph_bv)
print('orphan accessors', len(orph_acc), 'orphan bufferViews', len(orph_bv), 'bytes', old_bytes)

# 共享全零 bufferView（追加到末尾）
shared = {}
zbuf = bytearray()
for n in sorted({n for _, _, n in zero_t}):
    off = len(zbuf); zbuf += np.zeros((n, 3), np.float32).tobytes()
    j['bufferViews'].append({'buffer': 0, 'byteOffset': off, 'byteLength': n * 12})
    shared[n] = len(j['bufferViews']) - 1
print('shared zero bvs', shared, 'bytes', len(zbuf))
for pi, ti, n in zero_t:
    for k, ai in m3[pi]['targets'][ti].items():
        j['accessors'][ai]['bufferView'] = shared[n]; j['accessors'][ai]['byteOffset'] = 0

# 删除孤儿 bufferView 并重映射 bufferView 索引
keep_bv = [i for i in range(len(j['bufferViews'])) if i not in orph_bv]
remap = {old: new for new, old in enumerate(keep_bv)}
old_bvs = j['bufferViews']
new_bvs = [old_bvs[i] for i in keep_bv]
# 追加的共享 bv：在 old_bvs 里处于末尾，不在 keep_bv 内 → 需并入
kept_set = set(keep_bv)
for i, bv in enumerate(old_bvs):
    if i in kept_set:
        continue
    if i in shared.values():
        remap[i] = len(new_bvs); new_bvs.append(bv)
assert len(new_bvs) == len(remap) == len(old_bvs) - len(orph_bv)


def bv_data(i):
    bv = old_bvs[i]
    if i in shared.values():
        return bytes(zbuf[bv['byteOffset']:bv['byteOffset'] + bv['byteLength']])
    o = bv.get('byteOffset', 0)
    return B0[o:o + bv['byteLength']]

buf = bytearray()
for nb in new_bvs:
    pass
new_bin = bytearray()
for old_i, nb in ((k, new_bvs[n]) for n, k in enumerate(sorted(remap, key=lambda x: remap[x]))):
    pass
# 按新索引顺序填数据
order = sorted(remap, key=lambda x: remap[x])
for old_i in order:
    bv = old_bvs[old_i].copy()
    data = bv_data(old_i)
    if len(new_bin) % 4:
        new_bin += b'\x00' * (4 - len(new_bin) % 4)
    bv['byteOffset'] = len(new_bin); bv['byteLength'] = len(data)
    new_bin += data
    new_bvs[remap[old_i]] = bv
j['bufferViews'] = new_bvs


def fix(o):
    if isinstance(o, dict):
        for k, v in o.items():
            if k == 'bufferView' and isinstance(v, int):
                o[k] = remap[v]
            else:
                fix(v)
    elif isinstance(o, list):
        for v in o:
            fix(v)
fix(j)
if len(new_bin) % 4:
    new_bin += b'\x00' * (4 - len(new_bin) % 4)
j['buffers'][0]['byteLength'] = len(new_bin)
js2 = json.dumps(j, separators=(',', ':')).encode('utf-8'); js2 += b' ' * ((4 - len(js2) % 4) % 4)
tot = 12 + 8 + len(js2) + 8 + len(new_bin)
open(DST, 'wb').write(struct.pack('<4sII', b'glTF', 2, tot) + struct.pack('<I4s', len(js2), b'JSON') + js2 + struct.pack('<I4s', len(new_bin), b'BIN\x00') + bytes(new_bin))
print('wrote', DST, 'bin', len(B0), '->', len(new_bin), 'nbv', len(old_bvs), '->', len(new_bvs))