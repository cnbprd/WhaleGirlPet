import json, hashlib, os, glob
mp = r"F:\WhaleGirlPet\3d\assets_manifest.json"
m = json.load(open(mp, encoding="utf-8"))
items = m["files"] if isinstance(m, dict) and "files" in m else m
print("before", len(items))
base = r"F:\WhaleGirlPet\3d\assets\models"
files = sorted(glob.glob(os.path.join(base, "whale_girl_b1_maid_v151_collarbow.*")))
new = [f for f in files if f.lower().endswith((".vrm", ".wgm", ".msz"))]
print(len(new), [os.path.basename(f) for f in new][:3])
prov = "v151 胸结立体化：把 CollarBowMesh（原 32v/16tri 全共面贴片：cell2 金边带 + cell4 两片暗环 + 暗结 + 暗飘带 + 金尾尖）重建为 3D 蝴蝶结 290v/544tri，全部贴合原胸面 z(x,y)=0.107-0.515*(y-1.443)-0.10*|x|——金底托椭球 (±0.054,1.428,z+0.005) r(0.055,0.031,0.009) ns12 nr5 ry±0.12；暗环椭球 (±0.054,1.428,z+0.009) r(0.049,0.026,0.013) ns12 nr5；金结椭球 (0,1.437,z+0.010) r(0.016,0.013,0.012) ns8 nr4（抬高收小让出原蓝宝石胸针）；暗飘带宽 0.020→0.028 至 (±0.038,1.344,0.182) + 金尾尖至 (±0.044,1.329,0.197) 厚 0.008；UV 取 cell ((c+0.5)/16,0.5)，joint3 UpperChest 权重1，材质6；104967 tri / 188 joints / 570 morph / 8 材质 / 31 prim；差分 0° 961px、35° 804px、90° 354px（row134-180 领结区）、180° 0px、walk_35 849px"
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



















