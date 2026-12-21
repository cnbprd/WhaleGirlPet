import json, hashlib, os, glob
mp = r"F:\WhaleGirlPet\3d\assets_manifest.json"
m = json.load(open(mp, encoding="utf-8"))
items = m["files"] if isinstance(m, dict) and "files" in m else m
print("before", len(items))
base = r"F:\WhaleGirlPet\3d\assets\models"
files = sorted(glob.glob(os.path.join(base, "whale_girl_b1_maid_v142_flukewide.*")))
new = [f for f in files if f.lower().endswith((".vrm", ".wgm", ".msz"))]
print(len(new), [os.path.basename(f) for f in new][:3])
prov = "v142 双叶拉大张角+加宽：沿用 v141 双叶沿 z 分离平面（N=[0.97,0.03,-0.24]），中心线控制点 (±0.070,0.270)→(±0.115,0.255)、叶尖 (±0.205,0.445)→(±0.240,0.430)，最大半宽 0.080→0.098、根宽 0.018→0.020；包围盒 x[0.284,0.404] y[1.177,1.597] z[-0.568,-0.095]；静态穿模命中仍只在 y<=1.082 尾干区、鳍片零命中；侧视近景可读出双叶缺口；cook 103871 tri / 188 joints / 570 morph / 36 springs / 8 材质"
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












