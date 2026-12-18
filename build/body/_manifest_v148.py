import json, hashlib, os, glob
mp = r"F:\WhaleGirlPet\3d\assets_manifest.json"
m = json.load(open(mp, encoding="utf-8"))
items = m["files"] if isinstance(m, dict) and "files" in m else m
print("before", len(items))
base = r"F:\WhaleGirlPet\3d\assets\models"
files = sorted(glob.glob(os.path.join(base, "whale_girl_b1_maid_v148_lace.*")))
new = [f for f in files if f.lower().endswith((".vrm", ".wgm", ".msz"))]
print(len(new), [os.path.basename(f) for f in new][:3])
prov = "v148 头饰蕾丝花纹：把 MaidPalette 贴图（image22，16×1）扩成 512×512 图集——中段 row240..271 仍放 16 个 32px 色块（所有既有 UV (cell+0.5)/16,v=0.5 仍落在纯色块上，其他部件像素零变），row0..223 画蕾丝花纹（淡蓝镂空圆环 28px 横距 52px 行距 错位排布 + 环间小金珠）；HeaddressMesh prim0 白色 3430 个顶点改做正面平面投影采样花纹区，u=(x+0.2)/0.4，v=1-(1.862-y)/0.327*224/512（引擎 shader 会翻转 V，第一次忘翻导致采样落进空白色区、与 v147 像素级相同 diff=0，翻回后近景 diff>30=6161）；顶点/索引/材质/骨骼零改动，104151 tri / 188 joints / 570 morph / 8 材质 / 31 prim；新图集 PNG 4573B 追加 bufferView 1112"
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
















