# -*- coding: utf-8 -*-
"""v192 pack: 顶点压缩（承接 v186，回收 v182–v191 追加段遗留的旧 accessor 与孤立顶点） — 去孤立顶点 + 精确重复顶点焊接（仅对无 morph targets 的 prim）。
- 跳开 m3 (Face) p0..p5（各 95 targets，压缩须同步过滤 delta，本版不动）。
- 对其余 25 个 prim：保留被索引引用的顶点 → 属性字节完全相同的顶点焊成一个（POSITION/NORMAL/TEXCOORD_0/JOINTS_0/WEIGHTS_0 36? 字节逐字节比较，不做容差）→ 重排索引。
- 视觉上应为像素级零变化；只换 accessor。"""
import json, struct
import numpy as np

SRC = r"F:\WhaleGirlPet\3d\assets\models\whale_girl_b1_maid_v191_rufflethick.vrm"
DST = r"F:\WhaleGirlPet\3d\assets\models\whale_girl_b1_maid_v192_pack.vrm"
ATTRS = ['POSITION', 'NORMAL', 'TEXCOORD_0', 'JOINTS_0', 'WEIGHTS_0']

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


tot_v0 = tot_v1 = 0
for mi, m in enumerate(j['meshes']):
    for pi, pr in enumerate(m['primitives']):
        if pr.get('targets'):
            continue
        A = {k: acc(pr['attributes'][k]) for k in ATTRS}
        n = len(A['POSITION'])
        I = acc(pr['indices']).ravel().astype(np.int64)
        # 1. 去孤立
        used = np.zeros(n, bool); used[I] = True
        # 2. 属性字节键 (对 used 的顶点)
        key = np.concatenate([np.ascontiguousarray(A[k]).view(np.uint8).reshape(n, -1) for k in ATTRS], 1)
        uk = key[used]
        # 结构化视图去重
        dt = np.dtype((np.void, uk.shape[1]))
        _, first, inv = np.unique(uk.view(dt).ravel(), return_index=True, return_inverse=True)
        inv = inv.ravel()
        used_idx = np.nonzero(used)[0]
        rep = used_idx[first]                     # 每个唯一顶点取的原始顶点
        newn = len(rep)
        remap = np.full(n, -1, np.int64)
        remap[used_idx] = inv
        newI = remap[I]
        # 写新 accessor
        pr['attributes']['POSITION'] = add_acc(A['POSITION'][rep], 5126, 'VEC3', True)
        pr['attributes']['NORMAL'] = add_acc(A['NORMAL'][rep], 5126, 'VEC3')
        pr['attributes']['TEXCOORD_0'] = add_acc(A['TEXCOORD_0'][rep], 5126, 'VEC2')
        pr['attributes']['JOINTS_0'] = add_acc(np.asarray(A['JOINTS_0'], np.uint8)[rep], 5121, 'VEC4')
        pr['attributes']['WEIGHTS_0'] = add_acc(A['WEIGHTS_0'][rep], 5126, 'VEC4')
        pr['indices'] = add_acc(newI.astype(np.uint16), 5123, 'SCALAR')
        if n != newn:
            print('m%d p%d: v %d -> %d (孤立 %d, 焊接 %d), tri %d' % (mi, pi, n, newn, (~used).sum(), used.sum()-newn, len(I)//3))
        tot_v0 += n; tot_v1 += newn

print('handled prims verts %d -> %d (saved %d)' % (tot_v0, tot_v1, tot_v0-tot_v1))
n = 0; v = 0
for m in j['meshes']:
    for pr in m['primitives']:
        n += j['accessors'][pr['indices']]['count']//3
        v += j['accessors'][pr['attributes']['POSITION']]['count']
# ---- GC: 压缩 accessor 列表 + 只保留被引用的 bufferView，重建 BIN ----
racc = set()
for m in j["meshes"]:
    for pr in m["primitives"]:
        racc.update(pr["attributes"].values())
        if "indices" in pr: racc.add(pr["indices"])
        for t in pr.get("targets", []):
            racc.update(t.values())
for sk in j.get("skins", []):
    if "inverseBindMatrices" in sk: racc.add(sk["inverseBindMatrices"])
amap = {}; newacc = []
for old in sorted(racc):
    amap[old] = len(newacc); newacc.append(j["accessors"][old])
print("GC accessors: %d -> %d" % (len(j["accessors"]), len(newacc)))
j["accessors"] = newacc
for m in j["meshes"]:
    for pr in m["primitives"]:
        pr["attributes"] = {k: amap[v] for k, v in pr["attributes"].items()}
        if "indices" in pr: pr["indices"] = amap[pr["indices"]]
        for t in pr.get("targets", []):
            for k in list(t.keys()): t[k] = amap[t[k]]
for sk in j.get("skins", []):
    if "inverseBindMatrices" in sk: sk["inverseBindMatrices"] = amap[sk["inverseBindMatrices"]]
refs = set(a["bufferView"] for a in j["accessors"] if "bufferView" in a)
for im in j.get("images", []):
    if "bufferView" in im: refs.add(im["bufferView"])
newbn = bytearray(); newviews = []; vmap = {}
for old in sorted(refs):
    vw = j["bufferViews"][old]; o = vw.get("byteOffset", 0); l = vw["byteLength"]
    while len(newbn) % 4: newbn.append(0)
    nv = {"buffer": 0, "byteOffset": len(newbn), "byteLength": l}
    if "target" in vw: nv["target"] = vw["target"]
    newbn += bn[o:o+l]; vmap[old] = len(newviews); newviews.append(nv)
print("GC views: %d -> %d, bin %d -> %d" % (len(j["bufferViews"]), len(newviews), len(bn), len(newbn)))
j["bufferViews"] = newviews
for a in j["accessors"]:
    if "bufferView" in a: a["bufferView"] = vmap[a["bufferView"]]
for im in j.get("images", []):
    if "bufferView" in im: im["bufferView"] = vmap[im["bufferView"]]
j["buffers"] = [{"byteLength": len(newbn)}]
bn = newbn
ntri = 0; nvert = 0
for m in j["meshes"]:
    for pr in m["primitives"]:
        ntri += j["accessors"][pr["indices"]]["count"]//3
        nvert += j["accessors"][pr["attributes"]["POSITION"]]["count"]
print("model total tris", ntri, "verts(all prims)", nvert)
js2 = json.dumps(j, separators=(",", ":")).encode("utf-8"); js2 += b" "*((4-len(js2) % 4) % 4)
bn2 = bytes(bn); bn2 += b"\x00"*((4-len(bn2) % 4) % 4)
tot = 12+8+len(js2)+8+len(bn2)
out = struct.pack("<4sII", b"glTF", 2, tot)+struct.pack("<I4s", len(js2), b"JSON")+js2+struct.pack("<I4s", len(bn2), b"BIN\x00")+bn2
open(DST, "wb").write(out)
print("wrote", DST, len(out), "(src %d B, delta %+d)" % (len(b), len(out)-len(b)))
