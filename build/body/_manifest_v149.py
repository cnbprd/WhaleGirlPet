import json, hashlib, os, glob
mp = r"F:\WhaleGirlPet\3d\assets_manifest.json"
m = json.load(open(mp, encoding="utf-8"))
items = m["files"] if isinstance(m, dict) and "files" in m else m
print("before", len(items))
base = r"F:\WhaleGirlPet\3d\assets\models"
files = sorted(glob.glob(os.path.join(base, "whale_girl_b1_maid_v149_waistbow2.*")))
new = [f for f in files if f.lower().endswith((".vrm", ".wgm", ".msz"))]
print(len(new), [os.path.basename(f) for f in new][:3])
prov = "v149 后腰白蝴蝶结重做（v146 蝴蝶结上半被长发遮住）：从 MaidOutfitMesh prim0 剥掉 v146 追加的末 150 顶点/280 三角形，改加更大的蝴蝶结 210v/400tri——结心仍 (0,1.062,-0.170) r(0.021,0.027,0.017)；双环中心 (±0.092,1.012,-0.187) 半径 (0.090,0.050,0.019) ns14 nr6 绕 y ±0.24rad 贴合裙背圆柱（裙背 z 在 x=0 为 -0.194、x=0.155 为 -0.154）；飘带 (±0.014,1.050,-0.186)→(±0.064,0.855,-0.202) 宽 0.036→0.052 厚 0.010 nb4；UV cell1 白、joint1 Spine 权重1、材质6 不变；104271 tri / 188 joints / 570 morph / 8 材质 / 31 prim；180° 差分 3029px 集中于 row241-321 col158-264，正面 0px"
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

















