import json, hashlib, os, glob
mp = r"F:\WhaleGirlPet\3d\assets_manifest.json"
m = json.load(open(mp, encoding="utf-8"))
items = m["files"] if isinstance(m, dict) and "files" in m else m
print("before", len(items))
base = r"F:\WhaleGirlPet\3d\assets\models"
files = sorted(glob.glob(os.path.join(base, "whale_girl_b1_maid_v156_cuffslim.*")))
new = [f for f in files if f.lower().endswith((".vrm", ".wgm", ".msz"))]
print(len(new), [os.path.basename(f) for f in new][:3])
prov = "v156 袖口荷叶边收小：沿用 v153 环生成器在 v155 基座上先删去旧 400v/640tri（prim3，joint 50/69，|x|>0.35）再重建，参数 R1 0.056→0.051、褶幅 A 0.011→0.009、轴向外端 T1 0.030→0.025、轴向波 B 0.009→0.008（贴环 R0=0.032、T0=−0.028 不变），仍 400v/640tri、cell3 白、joint50/69；104831 tri / 188 joints / 570 morph / 8 材质 / 31 prim 不变；差分 0° 587px、35° 537px、90° 282px、180° 330px（row239-283 两腕袖口区）、walk_35 523px；另附静坐姿三角面相交体检：尾 vs 围裙/裙摆荷叶/围裙荷叶 0 命中，尾根 vs 躯干 prim0 93tri（row 尾从腰后开口穿出的出口），发丝 vs 躯干 prim0 1004/753/311tri"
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



















