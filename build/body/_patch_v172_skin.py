# -*- coding: utf-8 -*-
"""v172 skin: 给 7 个后加网格节点补 node.skin = 0 (此前缺失 -> 引擎不蒙皮).

根因 (v171 vrm 实测):
  node198 Headdress / 199 Ahoge / 200 LongHair / 201 CollarBow / 202 WhaleBadge /
  203 Stockings / 204 ApronFrill 都带完整 JOINTS_0/WEIGHTS_0, 但节点上没有 "skin" 字段.
  引擎 model.cpp:5239/6145 判定 skinned = (node.skin >= 0 && node.skin < skins.size()),
  skin=-1 的网格按静止姿态直接画, 不跟随骨骼/SpringBone.
  后果: 白袜 (mesh12) 停在 rest 姿态直柱, idle 里腿一微摆就整条 +x 侧露肉 (绿色调试帧
  v171dbg_legs2.png: 袜只盖左侧 ~60% 宽度), 脚上黑色原袜 (comp10..13) 也露出来.
本版:
  只改 JSON: 对每个引用了 mesh 且 mesh 含 JOINTS_0 的节点补 "skin": 0. 顶点/索引/权重不动.
"""
import json, struct
import numpy as np

SRC = r"F:\WhaleGirlPet\3d\assets\models\whale_girl_b1_maid_v171_shoe2.vrm"
DST = r"F:\WhaleGirlPet\3d\assets\models\whale_girl_b1_maid_v172_skin.vrm"

b = open(SRC, 'rb').read()
jl = struct.unpack_from('<I', b, 12)[0]
j = json.loads(b[20:20+jl])
bl = struct.unpack_from('<I', b, 20+jl)[0]
bn = b[20+jl+8:20+jl+8+bl]

fixed = []
for n in j['nodes']:
    if 'mesh' not in n:
        continue
    m = j['meshes'][n['mesh']]
    has_j = any('JOINTS_0' in pr['attributes'] for pr in m['primitives'])
    if has_j and n.get('skin') is None:
        n['skin'] = 0
        fixed.append((n.get('name'), n['mesh']))

print('patched nodes:', fixed)
assert len(fixed) == 7, fixed

js2 = json.dumps(j, separators=(',', ':'), ensure_ascii=False).encode('utf-8')
js2 += b' ' * ((4 - len(js2) % 4) % 4)
bn2 = bytes(bn) + b'\x00' * ((4 - len(bn) % 4) % 4)
tot = 12 + 8 + len(js2) + 8 + len(bn2)
out = struct.pack('<4sII', b'glTF', 2, tot) + struct.pack('<I4s', len(js2), b'JSON') + js2 + struct.pack('<I4s', len(bn2), b'BIN\x00') + bn2
open(DST, 'wb').write(out)

# 写后自检: 所有带 JOINTS_0 的网格节点都必须有 skin
b2 = open(DST, 'rb').read()
jl2 = struct.unpack_from('<I', b2, 12)[0]
j2 = json.loads(b2[20:20+jl2])
miss = [n.get('name') for n in j2['nodes'] if 'mesh' in n
        and any('JOINTS_0' in pr['attributes'] for pr in j2['meshes'][n['mesh']]['primitives'])
        and n.get('skin') is None]
print('remaining unskinned mesh nodes:', miss)
assert not miss
print('wrote', DST, len(out), 'bytes; meshes', len(j2['meshes']), 'nodes', len(j2['nodes']))