import json, hashlib, os, glob
mp = r"F:\WhaleGirlPet\3d\assets_manifest.json"
m = json.load(open(mp, encoding="utf-8"))
items = m["files"] if isinstance(m, dict) and "files" in m else m
print("before", len(items))
base = r"F:\WhaleGirlPet\3d\assets\models"
files = sorted(glob.glob(os.path.join(base, "whale_girl_b1_maid_v141_flukeforkx.*")))
new = [f for f in files if f.lower().endswith((".vrm", ".wgm", ".msz"))]
print(len(new), [os.path.basename(f) for f in new][:3])
prov = "v141 双叶改沿 z 分离：与 v140 同脚本同源重建（删旧 148 tri、两枚独立薄叶 144v/280tri），仅改平面法线 [0.62,0.05,-0.78]→[0.97,0.03,-0.24]，随之 Q=[-0.24,0,-0.971]、P=[-0.029,1,0.007]，两叶分离方向改为基本沿 z，使 +x 侧视机位能正对 V 形分叉；根点/轮廓/厚度/蒙皮/UV(cell12) 不变；包围盒 x[0.292,0.395] y[1.181,1.612] z[-0.534,-0.129]；静态穿模命中仍只在 y<=1.082 尾干区；cook 103871 tri / 188 joints / 570 morph / 36 springs"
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











