import json, hashlib, os, glob
mp = r"F:\WhaleGirlPet\3d\assets_manifest.json"
m = json.load(open(mp, encoding="utf-8"))
items = m["files"] if isinstance(m, dict) and "files" in m else m
print("before", len(items))
base = r"F:\WhaleGirlPet\3d\assets\models"
files = sorted(glob.glob(os.path.join(base, "whale_girl_b1_maid_v164_buttonseat.*")))
new = [f for f in files if f.lower().endswith((".vrm", ".wgm", ".msz"))]
print(len(new), [os.path.basename(f) for f in new][:3])
prov = "v164 围裙六颗纽扣贴面：正面近景（v164_probe_bibF vs v163_probe_bibF）发现六颗纽扣排在一张近垂直平面 z0.189..0.208，而围裙胸片是斜曲面 z0.15->0.218：下两颗悬空 2cm 多，最上一颗被胸片上缘折边盖住只剩半月。做法（_patch_v164_buttonseat.py，仅改 mesh6 p4 POSITION）：按连通分量逐个纽扣求中心 (x,y)，取胸片 p1 在中心 ±2.2cm(x)/±1.6cm(y) 邻域内的最大 z 作为布面高度，整体平移使纽扣背面前移到 布面+3mm，六颗 dz 依次 -0.0202/-0.0096/+0.0028/+0.0184/+0.0145/+0.0235。面数不变 103165 tri，15 mesh/31 prim/8 材质/188 joints/570 morph/36 springs 不变。差分 vs v163：0°45px、35°204px、90°10px、180°0px、walk_35 192px（仅 rows 189-238 纽扣列）。首次按 zmax 对齐时最上纽扣仍被折边半遮呈月牙，改为按 zmin 对齐（整颗浮出布面 3mm）后六颗均为完整圆形。性能 idle 65.36/60.04/67.59，walk 70.37/66.71 fps（首测 idle2 28.68、walk2 54.75 属瞬时异常，静置 2 秒复测得上述值）。"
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