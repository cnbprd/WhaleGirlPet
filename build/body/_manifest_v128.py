import json, hashlib, os, glob
mp = r"F:\WhaleGirlPet\3d\assets_manifest.json"
m = json.load(open(mp, encoding="utf-8"))
items = m["files"] if isinstance(m, dict) and "files" in m else m
print("before", len(items))
base = r"F:\WhaleGirlPet\3d\assets\models"
files = sorted(glob.glob(os.path.join(base, "whale_girl_b1_maid_v128_hairringlet.*")))
new = [f for f in files if f.lower().endswith((".vrm", ".wgm", ".msz"))]
print(len(new), [os.path.basename(f) for f in new][:3])
prov = "v128 长发四绺螺旋卷：在 v126 基础上给 Hair001 追加 4 条程序化螺旋卷发筒（前侧 2 绺 y1.47→1.03、R0.030/管径0.0175、3.25 圈；后侧 2 绺 y1.455→1.015、R0.024/管径0.016、3.0 圈），每绺 586 顶点/1168 三角，蒙皮到既有发束弹簧链 joints 24-27/30-33/34-37/38-41（按 y 线性混合，行和=1），UV 取发色贴图中蓝区(0.20..0.30,0.28..0.58)；mesh5 prim0 24870v→27214v、31384→36056 tri，cook 97115 tri，bbox x±0.284 y1.012..1.755"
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