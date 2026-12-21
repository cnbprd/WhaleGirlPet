import json, hashlib, os, glob
mp = r"F:\WhaleGirlPet\3d\assets_manifest.json"
m = json.load(open(mp, encoding="utf-8"))
items = m["files"] if isinstance(m, dict) and "files" in m else m
print("before", len(items))
base = r"F:\WhaleGirlPet\3d\assets\models"
files = sorted(glob.glob(os.path.join(base, "whale_girl_b1_maid_v174_apron.*")))
new = [f for f in files if f.lower().endswith((".vrm", ".wgm", ".msz"))]
print(len(new), [os.path.basename(f) for f in new][:3])
prov = ("v174 裙摆蒙皮（frill）：ApronFrill (mesh13, 1152v) 原全部只绑 J_Bip_C_Hips，整片白色荷叶边裙摆刚性跟胯，"
        "走路时上方褶边 (mesh6 p3) 在摆、下摆不动。本版 _patch_v174_frill.py 做蒙皮权重转移：参考点云 = mesh6 p0/p3 中"
        "裙骨 (J_Sec_{L,R}_Skirt{Front,Side,Back}_01 三级) 权重合计>0.3 的顶点 1437 个，对 mesh13 每顶点取最近 4 点反距离加权、"
        "合并同关节取前 4 大归一化写回 JOINTS_0/WEIGHTS_0（kNN 距离 max 70mm / mean 32mm）。结果权重：Hips 25.8%，"
        "SkirtFront 三级合计约 54.7%，SkirtSide 约 10.1%，SkirtBack 0（该荷叶边只在前半圈 z>0.056）。"
        "拓扑/面数不变：114668 tri，15 mesh/31 prim/8 材质/188 joints/570 morph/36 springs。"
        "lint OK；cook 114668 tri/188 joints/570 morph；差分 vs v172：0°952px、35°958px、90°920px、180°267px、walk_35 930px"
        "（全落 rows 337–391 裙摆带）；特写机位 idle 5045px、walk1.0 5193px。UDP 48090 happy/surprised/sad/neutral 全收；"
        "性能 idle 65.91/47.91/43.42 fps、walk 41.74/49.86 fps，p50 1.10–2.74ms，p95 2.16–9.17ms，rss 194–198MB。")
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
