import json, hashlib, os, glob
mp = r"F:\WhaleGirlPet\3d\assets_manifest.json"
m = json.load(open(mp, encoding="utf-8"))
items = m["files"] if isinstance(m, dict) and "files" in m else m
print("before", len(items))
base = r"F:\WhaleGirlPet\3d\assets\models"
files = sorted(glob.glob(os.path.join(base, "whale_girl_b1_maid_v155_earcolor.*")))
new = [f for f in files if f.lower().endswith((".vrm", ".wgm", ".msz"))]
print(len(new), [os.path.basename(f) for f in new][:3])
prov = "v155 耳鳍改色（上深蓝下白腹）：EarFinL/R（mesh1/mesh2，各两片 62v/60tri 平面片）prim0 上表面原用 cell10 (90,108,172) 灰紫蓝，改为 cell12 (58,74,112) 深藏青蓝，UV→((12+0.5)/16,0.5)；prim1 下表面保持 cell11 (232,240,255) 白腹不变；不改几何、joint、材质；104831 tri / 188 joints / 570 morph / 8 材质 / 31 prim 不变；差分 0° 659px、35° 559px、90° 406px、180° 586px（row90-127 耳鳍区）、walk_35 607px"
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



















