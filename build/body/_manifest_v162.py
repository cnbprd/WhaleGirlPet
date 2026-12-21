import json, hashlib, os, glob
mp = r"F:\WhaleGirlPet\3d\assets_manifest.json"
m = json.load(open(mp, encoding="utf-8"))
items = m["files"] if isinstance(m, dict) and "files" in m else m
print("before", len(items))
base = r"F:\WhaleGirlPet\3d\assets\models"
files = sorted(glob.glob(os.path.join(base, "whale_girl_b1_maid_v162_bowredo.*")))
new = [f for f in files if f.lower().endswith((".vrm", ".wgm", ".msz"))]
print(len(new), [os.path.basename(f) for f in new][:3])
prov = "v162 背腰白色蝴蝶结重建：近景发现 v161 背腰白结在 mesh6 p0 白色 UV（u0.09425）里由 1 个 26v 中心结 + 2 个 72v 实心蛋形环（bbox 17.4cm×10cm×5.6cm，无收腰折痕）+ 2 条 20v 灰平直矩形垂带（延到 y0.849）组成。做法：删掉除中心结外的 4 个白分量（184v/352tri）并压缩顶点（14270→14086v，26344→25992tri），再追加 358v/672tri：①两只压扁厚壁 torus 环（每只 18×8=144v，Rx0.064、Ry0.022、管径 rt0.0165、z 向 rz0.015，中心 ±0.086,1.046,-0.186，外端上翘 +0.010），为布带折返环而非空心去油圈；②两条垂带 7 行×5 列（每 35v），宽 0.034→0.048，y 1.030→0.905，z 随裙面向后弓 −0.185→−0.209→−0.189，底端 25% 段 V 形燕尾缺口。全部白 u0.09425，权重取最近旧蝴蝶结顶点。p0 14444v/26664tri，总 104829 tri（+320），lint/cook OK 15 mesh/31 prim/188 joints/570 morph/36 springs 不变。差分 0° 0px、35° 48px、90° 139px、180° 3994px、walk_35 0px（仅背腰结区 rows 246-321）；近景垂带连续无断块、燕尾可见，双环收窄为厚壁折返。性能 idle 62.83/70.46/65.10，walk 62.81/60.75 fps"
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