import json, hashlib, os, glob
mp = r"F:\WhaleGirlPet\3d\assets_manifest.json"
m = json.load(open(mp, encoding="utf-8"))
items = m["files"] if isinstance(m, dict) and "files" in m else m
print("before", len(items))
base = r"F:\WhaleGirlPet\3d\assets\models"
files = sorted(glob.glob(os.path.join(base, "whale_girl_b1_maid_v129_eyes.*")))
new = [f for f in files if f.lower().endswith((".vrm", ".wgm", ".msz"))]
print(len(new), [os.path.basename(f) for f in new][:3])
prov = "v129 眼虹膜重绘：仅替换材质 7 EyesMerged 所用贴图 image24 v65_eye_atlas（1024²，追加新 PNG bufferView 重指），两枚虹膜圆盘（中心 258/730,286 r111）重画为径向渐变+外缘深色环+下缘水青反光+瞳孔+左上大高光/右下小高光；其余图集像素与全部几何/骨骼/morph/弹簧不变（cook 97115 tri / 188 joints / 570 morph / 36 springs）"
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