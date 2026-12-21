import json, hashlib, os, glob
mp = r"F:\WhaleGirlPet\3d\assets_manifest.json"
m = json.load(open(mp, encoding="utf-8"))
items = m["files"] if isinstance(m, dict) and "files" in m else m
print("before", len(items))
base = r"F:\WhaleGirlPet\3d\assets\models"
files = sorted(glob.glob(os.path.join(base, "whale_girl_b1_maid_v139_flukeyaw.*")))
new = [f for f in files if f.lower().endswith((".vrm", ".wgm", ".msz"))]
print(len(new), [os.path.basename(f) for f in new][:3])
prov = "v139 尾鳍改朝向：与 v138 同源（以 v136 为基座重建 FinTail 鳍片 226v/448tri、轮廓 14 点），只改两处——平面法线 [0.80,0.05,-0.60]→[0.55,0.05,-0.83]（更朝正后，尾后机位近正视），面内基 Q 随之为 [-0.834,0,-0.552]；轮廓整体缩放 1.10→1.16；根点 (0.356,1.177,-0.335) 内嵌 12mm、厚度边 2.5mm 腹 10.5mm、蒙皮/UV(cell12) 不变；包围盒 x[0.142,0.546] y[1.165,1.656] z[-0.451,-0.181]；静态穿模复测命中区仍只在 y<=1.08 的尾干区，鳍片零命中；cook 104039 tri / 188 joints / 570 morph / 36 springs"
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









