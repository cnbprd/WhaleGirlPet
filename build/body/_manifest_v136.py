import json, hashlib, os, glob
mp = r"F:\WhaleGirlPet\3d\assets_manifest.json"
m = json.load(open(mp, encoding="utf-8"))
items = m["files"] if isinstance(m, dict) and "files" in m else m
print("before", len(items))
base = r"F:\WhaleGirlPet\3d\assets\models"
files = sorted(glob.glob(os.path.join(base, "whale_girl_b1_maid_v136_flukenotch.*")))
new = [f for f in files if f.lower().endswith((".vrm", ".wgm", ".msz"))]
print(len(new), [os.path.basename(f) for f in new][:3])
prov = "v136 尾鳍改形：仅动 FinTail(mesh4 prim0) 76v/148tri 封闭双壳鳍片顶点——在鳍片自身 SVD 平面内横向展宽 x1.08、中段中央 V 形缺口向尾根加深 +0.045m、两侧叶尖外延 -0.030m(|s|^1.8)；三角/蒙皮/UV/材质不变（含 v132 那 38 个历史未用点），cook 103739 tri / 188 joints / 570 morph / 36 springs"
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






