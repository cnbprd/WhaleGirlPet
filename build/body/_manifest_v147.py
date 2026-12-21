import json, hashlib, os, glob
mp = r"F:\WhaleGirlPet\3d\assets_manifest.json"
m = json.load(open(mp, encoding="utf-8"))
items = m["files"] if isinstance(m, dict) and "files" in m else m
print("before", len(items))
base = r"F:\WhaleGirlPet\3d\assets\models"
files = sorted(glob.glob(os.path.join(base, "whale_girl_b1_maid_v147_earfin.*")))
new = [f for f in files if f.lower().endswith((".vrm", ".wgm", ".msz"))]
print(len(new), [os.path.basename(f) for f in new][:3])
prov = "v147 耳鳍配色+法线修正：仅改 maid_palette16 图（image22）cell10/11 两枚仅被 EarFinL/R 使用的色块——上鳍 cell10 (40,56,116)→(90,108,172) 深海蓝（渲染实测均值由 (36,49,100)→(80,94,148)，对齐立绘上鳍 ~(80,90,145)）；腹面 cell11 (252,252,255)→(232,240,255) 冷调珠光白；同时翻转 EarFinL/R prim1 腹面层 124 个顶点的法线（原为朝内的 (-0.67,0,-0.74)，被背面打光才显灰 (159,162,173)→翻转后 (201,205,220)，对齐立绘腹面 ~(185,192,220)）；几何零改动 104151 tri / 188 joints / 570 morph / 8 材质 / 31 prim；新 PNG 追加为 bufferView 1111 并改指 image22"
existing = {it["path"] for it in items}
for f in new:
    bn = os.path.basename(f)
    p = "models/" + bn
    if p in existing:
        continue
    h = hashlib.sha256(open(f, "rb").read()).hexdigest()
    items.append({"path": p, "sha256": h, "license": "self", "provenance": prov})
json.dump(m, open(mp, "w", encoding="utf-8"), ensure_ascii=False, indent=2)
print("after", len(items))















