import json, hashlib, os, glob
mp = r"F:\WhaleGirlPet\3d\assets_manifest.json"
m = json.load(open(mp, encoding="utf-8"))
items = m["files"] if isinstance(m, dict) and "files" in m else m
print("before", len(items))
base = r"F:\WhaleGirlPet\3d\assets\models"
files = sorted(glob.glob(os.path.join(base, "whale_girl_b1_maid_v160_stocktuck.*")))
new = [f for f in files if f.lower().endswith((".vrm", ".wgm", ".msz"))]
print(len(new), [os.path.basename(f) for f in new][:3])
prov = "v160 StockingsMesh（mesh12 p0，476v）袜口顶带穿裙修整：裙背尾根旁（近景机位 0.6,1.05,-0.4→0.15,1.02,-0.12）一枚浅灰白小三角残片，逐 prim 平移隐藏定位仅 mesh12 p0 使其归零（隐藏后背面为裙面藏青 21,29,45，证明确为袜口顶带顶出裙背）。将 y>0.87 的 84 个顶点以 6cm 平滑斜坡向各自腿心（cx=±0.092, z=0）径向收拢最多 10%，顶带最大半径 0.112→0.101，藏入裙内。104687 tri 不变，结构不变。差分 0° 6px、35° 6px、90° 15px、180° 11px、walk_35 81px（都在 rows 281-295 下摆区）；近景残片亮像素 394→0。性能 idle 66.78/70.72/68.07，walk 66.41/64.54 fps"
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