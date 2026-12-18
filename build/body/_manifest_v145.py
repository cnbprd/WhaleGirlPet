import json, hashlib, os, glob
mp = r"F:\WhaleGirlPet\3d\assets_manifest.json"
m = json.load(open(mp, encoding="utf-8"))
items = m["files"] if isinstance(m, dict) and "files" in m else m
print("before", len(items))
base = r"F:\WhaleGirlPet\3d\assets\models"
files = sorted(glob.glob(os.path.join(base, "whale_girl_b1_maid_v145_flukecompact.*")))
new = [f for f in files if f.lower().endswith((".vrm", ".wgm", ".msz"))]
print(len(new), [os.path.basename(f) for f in new][:3])
prov = "v145 双叶收小成紧凑月牙：在 v144 真实渲染的双叶上改叶尖 y 0.430→0.330、控制点 (±0.115,0.255)→(±0.120,0.200)、叶尖 x 0.240→0.245，最大半宽 0.098→0.105、根宽 0.020→0.022，厚 8→7.5mm、尖 2.2→1.8mm，内收 CURL 0.075→0.085；包围盒 y 顶从 1.598 降到 1.497（不再顶到肩高）；索引偏移已修正（max idx 618）；静态穿模命中不变（全 y≤1.079 尾干区）；cook 103871 tri / 188 joints / 570 morph / 36 springs / 8 材质"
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













