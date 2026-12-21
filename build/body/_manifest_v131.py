import json, hashlib, os, glob
mp = r"F:\WhaleGirlPet\3d\assets_manifest.json"
m = json.load(open(mp, encoding="utf-8"))
items = m["files"] if isinstance(m, dict) and "files" in m else m
print("before", len(items))
base = r"F:\WhaleGirlPet\3d\assets\models"
files = sorted(glob.glob(os.path.join(base, "whale_girl_b1_maid_v131_brow.*")))
new = [f for f in files if f.lower().endswith((".vrm", ".wgm", ".msz"))]
print(len(new), [os.path.basename(f) for f in new][:3])
prov = "v131 眉毛/眼线/眼下红晕：仅替换材质 4 FaceBrow 贴图 image23（1024×512，追加新 PNG bufferView 重指），棕眉改冷灰蓝（亮度映射 dark(44,44,58)→mid(84,88,112)）、上睫毛染深梅棕、下睫毛影由肤色改玫粉(236,144,160)且外眼角加权；其余贴图/几何/骨骼/morph/弹簧不变（cook 97115 tri / 188 joints / 570 morph / 36 springs）"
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

