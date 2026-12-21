import json, hashlib, os, glob
mp = r"F:\WhaleGirlPet\3d\assets_manifest.json"
m = json.load(open(mp, encoding="utf-8"))
items = m["files"] if isinstance(m, dict) and "files" in m else m
print("before", len(items))
base = r"F:\WhaleGirlPet\3d\assets\models"
files = sorted(glob.glob(os.path.join(base, "whale_girl_b1_maid_v152_cuff.*")))
new = [f for f in files if f.lower().endswith((".vrm", ".wgm", ".msz"))]
print(len(new), [os.path.basename(f) for f in new][:3])
prov = "v152 泡泡袖去锯齿金边：prim0 中 cell2 且 |x|>0.30、1.20<y<1.40 的金色饰边顶点（右+x 162 / 左-x 150，共 312 个，大量重复位置、半径 0.02-0.10m 乱跳，渲染为金色锯齿王冠）UV 改为 cell0 藏青色块 (0.5/16,0.5) 融进藏青袖筒；不加新几何（曾试 torus 金环 R=0.060 r=0.011 悬浮、R=0.047 沉入身体，弃用）；104967 tri / 188 joints / 570 morph / 8 材质 / 31 prim 不变；差分 0° 570px、35° 802px、90° 740px、180° 155px（row218-262 袖口区）、walk_35 868px"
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



















