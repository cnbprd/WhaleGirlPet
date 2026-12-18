import json, hashlib, os, glob
mp = r"F:\WhaleGirlPet\3d\assets_manifest.json"
m = json.load(open(mp, encoding="utf-8"))
items = m["files"] if isinstance(m, dict) and "files" in m else m
print("before", len(items))
base = r"F:\WhaleGirlPet\3d\assets\models"
files = sorted(glob.glob(os.path.join(base, "whale_girl_b1_maid_v154_headtier.*")))
new = [f for f in files if f.lower().endswith((".vrm", ".wgm", ".msz"))]
print(len(new), [os.path.basename(f) for f in new][:3])
prov = "v154 女仆头饰加内层白荷叶边：HeaddressMesh prim0（4998v/9168tri，全 joint9 Head）原为单层奶油色镂空光环（归一化椭圆 AX=0.20/YC=1.70/BY=0.16，覆盖 φ−60..240°，内缘 nr 0.68–0.9、外缘 0.95–1.26、z 0.016..0.091），3/4 视角显扁；在发顶（nr≤0.36）与外层之间插入内层白褶边环：贴环 nr_in(φ) 按发量净空表插值（0.39–0.86），下摆 nr_out=nr_in+0.22+0.030·cos(15φ)，z 0.020→0.062+0.007·cos(15φ+0.6)，64 列×5 行=320v/504tri，cell3 白，joint9 权重1，法线朝 +z；prim0 4998→5318v、9168→9672tri；首版下摆 +0.30/0.035 盖住过多蕾丝，改 +0.22/0.030 后露出外圈蕾丝花纹；104831 tri / 188 joints / 570 morph / 8 材质 / 31 prim；差分 0° 1663px、35° 1151px（row32-109 头饰区）、90° 2px、180° 253px、walk_35 1391px"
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



















