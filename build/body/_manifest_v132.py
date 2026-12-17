import json, hashlib, os, glob
mp = r"F:\WhaleGirlPet\3d\assets_manifest.json"
m = json.load(open(mp, encoding="utf-8"))
items = m["files"] if isinstance(m, dict) and "files" in m else m
print("before", len(items))
base = r"F:\WhaleGirlPet\3d\assets\models"
files = sorted(glob.glob(os.path.join(base, "whale_girl_b1_maid_v132_tailfin.*")))
new = [f for f in files if f.lower().endswith((".vrm", ".wgm", ".msz"))]
print(len(new), [os.path.basename(f) for f in new][:3])
prov = "v132 尾鳍加厚加宽：仅改 mesh4 FinTail prim0 的 38 顶点月牙鳍片连通块（原为单层薄带，36 tri），沿鳍片宽度方向×1.85、长度×1.06、法线±0.0085m 挤出为双层闭合片（前后面+38 边界边侧壁），UV 改 MaidPalette cell12 深灰蓝与尾干同色，蒙皮沿用原鳍片 38 顶点 JOINTS/WEIGHTS（joints 185-187）；FinTail 399v/744tri→475v/856tri，cook 97115→97227 tri / 188 joints / 570 morph / 36 springs"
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


