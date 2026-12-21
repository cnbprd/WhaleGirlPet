import json, hashlib, os, glob
mp = r"F:\WhaleGirlPet\3d\assets_manifest.json"
m = json.load(open(mp, encoding="utf-8"))
items = m["files"] if isinstance(m, dict) and "files" in m else m
print("before", len(items))
base = r"F:\WhaleGirlPet\3d\assets\models"
files = sorted(glob.glob(os.path.join(base, "whale_girl_b1_maid_v134_headdress_trim.*")))
new = [f for f in files if f.lower().endswith((".vrm", ".wgm", ".msz"))]
print(len(new), [os.path.basename(f) for f in new][:3])
prov = "v134 头饰金边：在 v133 头饰重建（5 连通块挤出背层封边 + 浅灰蓝第二层衬边）基础上，把冠褶 582v 的 202 条边界封边条带改用独立顶点与 MaidPalette cell2 金 (0.15625,0.5)，形成沿扇贝冠褶轮廓的细金边；其余 4 块封边与衬边仍沿用原顶点 UV；顶点 4594→4998、三角 103739 不变（gold rim 404 tri 替代原白 rim），cook 103739 tri / 188 joints / 570 morph / 36 springs"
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




