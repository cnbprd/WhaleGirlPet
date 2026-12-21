import json, hashlib, os, glob
mp = r"F:\WhaleGirlPet\3d\assets_manifest.json"
m = json.load(open(mp, encoding="utf-8"))
items = m["files"] if isinstance(m, dict) and "files" in m else m
print("before", len(items))
base = r"F:\WhaleGirlPet\3d\assets\models"
files = sorted(glob.glob(os.path.join(base, "whale_girl_b1_maid_v133_headdress.*")))
new = [f for f in files if f.lower().endswith((".vrm", ".wgm", ".msz"))]
print(len(new), [os.path.basename(f) for f in new][:3])
prov = "v133 女仆头饰厚度+层次：重建 mesh7 HeaddressMesh prim0（1715v/2656tri→4594v/9168tri），5 个连通块全部沿法线反向挤出背面并封边——扇贝冠褶 582v 0.008m、内层蕾丝 325v×2 0.006m、前额带 291v 0.010m、头箍环 192v 0.008m；另复制冠褶做第二层衬边（绕锚点(0,1.70,0.05)放大 1.055、位移(0,-0.010,-0.014)、厚 0.006m、UV 用 MaidPalette cell13 浅灰蓝(0.84,0.5)）；材质/关节/权重沿用原顶点，cook 97227→103739 tri / 188 joints / 570 morph / 36 springs"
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



