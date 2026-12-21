# -*- coding: utf-8 -*-
"""v196 pngopt: 处理台账遗留⑩「PNG 贴图 6.9MB 未重编码」。
对 VRM 内 25 张 PNG 做无损重编码（PIL optimize=True, compress_level=9），逐张校验解码后像素与原图完全一致，
任一不一致即放弃该张；随后按 bufferView 顺序重建 BIN（4 字节对齐）并重写 GLB。几何/骨骼/权重/每个 accessor 字节不变。"""
import json, struct, io
from PIL import Image
import numpy as np

SRC = r"F:\WhaleGirlPet\3d\assets\models\whale_girl_b1_maid_v195_hemskin.vrm"
DST = r"F:\WhaleGirlPet\3d\assets\models\whale_girl_b1_maid_v196_pngopt.vrm"

b = open(SRC, 'rb').read()
jl = struct.unpack_from('<I', b, 12)[0]
j = json.loads(b[20:20+jl])
bl = struct.unpack_from('<I', b, 20 + jl)[0]
B0 = b[20 + jl + 8: 20 + jl + 8 + bl]
print('json', jl, 'bin', bl, 'images', len(j['images']))
print('json buffers[0].byteLength', j['buffers'][0].get('byteLength'), 'actual chunk', len(B0), '(stale; v196 rebuild writes actual)')

newdata = {}
for i, im in enumerate(j['images']):
    bv = j['bufferViews'][im['bufferView']]
    o = bv.get('byteOffset', 0); n = bv['byteLength']
    raw = B0[o:o + n]
    if im.get('mimeType') != 'image/png':
        print(i, 'skip non-png'); continue
    img = Image.open(io.BytesIO(raw)); img.load()
    a = np.asarray(img)
    buf = io.BytesIO(); img.save(buf, format='PNG', optimize=True, compress_level=9)
    nb = buf.getvalue()
    if len(nb) >= n:
        print(i, im.get('name', ''), n, 'no gain', len(nb)); continue
    im2 = Image.open(io.BytesIO(nb)); im2.load()
    b2 = np.asarray(im2)
    if im2.mode != img.mode or b2.shape != a.shape or not np.array_equal(a, b2):
        print(i, im.get('name', ''), 'PIXEL MISMATCH -> skip'); continue
    newdata[im['bufferView']] = nb
    print(i, im.get('name', ''), n, '->', len(nb))
old_img = sum(j['bufferViews'][im['bufferView']]['byteLength'] for im in j['images'])
new_img = sum(len(newdata.get(im['bufferView'], B0[j['bufferViews'][im['bufferView']].get('byteOffset', 0):][:j['bufferViews'][im['bufferView']]['byteLength']])) for im in j['images'])
print('images total', old_img, '->', new_img, 'save %.1f%%' % (100 * (1 - new_img / old_img)))

# ---- 重建 BIN：按 bufferView 顺序 ----
buf = bytearray()
for bi, bv in enumerate(j['bufferViews']):
    o = bv.get('byteOffset', 0); n = bv['byteLength']
    data = newdata[bi] if bi in newdata else B0[o:o + n]
    if len(buf) % 4:
        buf += b'\x00' * (4 - len(buf) % 4)
    bv['byteOffset'] = len(buf); bv['byteLength'] = len(data)
    buf += data
bn2 = bytes(buf)
if len(bn2) % 4:
    bn2 += b'\x00' * (4 - len(bn2) % 4)
j['buffers'][0]['byteLength'] = len(bn2)
js2 = json.dumps(j, separators=(',', ':')).encode('utf-8'); js2 += b' ' * ((4 - len(js2) % 4) % 4)
tot = 12 + 8 + len(js2) + 8 + len(bn2)
open(DST, 'wb').write(struct.pack('<4sII', b'glTF', 2, tot) + struct.pack('<I4s', len(js2), b'JSON') + js2 + struct.pack('<I4s', len(bn2), b'BIN\x00') + bn2)
print('wrote', DST, 'bin', len(B0), '->', len(bn2))