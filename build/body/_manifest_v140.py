import json, hashlib, os, glob
mp = r"F:\WhaleGirlPet\3d\assets_manifest.json"
m = json.load(open(mp, encoding="utf-8"))
items = m["files"] if isinstance(m, dict) and "files" in m else m
print("before", len(items))
base = r"F:\WhaleGirlPet\3d\assets\models"
files = sorted(glob.glob(os.path.join(base, "whale_girl_b1_maid_v140_flukefork.*")))
new = [f for f in files if f.lower().endswith((".vrm", ".wgm", ".msz"))]
print(len(new), [os.path.basename(f) for f in new][:3])
prov = "v140 尾鳍改双叶分叉：删旧鳍片 148 tri（76v 留作未引用历史），新增两枚独立闭合薄叶共 144v/280tri——每叶 9 段×4 列截面、顶底双层+周圈封边，中心线为面内二次贝塞尔：根 (±0.015,0.020)→控制 (±0.070,0.270)→尖 (±0.205,0.445)，宽度 根 18mm→中段最大 80mm→尖 4mm，厚度 根 8mm→尖 2.2mm 且按截面 u 收薄；平面法线 [0.62,0.05,-0.78]、Q=[-0.783,0,-0.622]、P=[-0.031,0.999,0.039]，根点 (0.356,1.177,-0.335) 内嵌 12mm；蒙皮/权重取最近旧鳍片点、UV cell12；cook 103871 tri（-168）/188 joints/570 morph/36 springs；静态穿模命中仍只在 y<=1.08 尾干区"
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










