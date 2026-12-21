import json, hashlib, os, glob
mp = r"F:\WhaleGirlPet\3d\assets_manifest.json"
m = json.load(open(mp, encoding="utf-8"))
items = m["files"] if isinstance(m, dict) and "files" in m else m
print("before", len(items))
base = r"F:\WhaleGirlPet\3d\assets\models"
files = sorted(glob.glob(os.path.join(base, "whale_girl_b1_maid_v169_sockslim.*")))
new = [f for f in files if f.lower().endswith((".vrm", ".wgm", ".msz"))]
print(len(new), [os.path.basename(f) for f in new][:3])
prov = ("v169 白袜贴体瘦身（sockslim）：v168 的袜筒是 30 层×24 列椭圆筒+20mm 余量，实测比真腿粗近一倍"
        "（踝 y0.13 真腿 x0.063..0.121/z-0.081..0.000 = 0.029×0.040，v168 袜 ring0 却 0.0531×0.0667；"
        "原因是 ring0 处 ±35mm 窗口不足 5 点触发'最近 12 点'回退把小 腿点拉进来，且椭圆盒在 45° 方向比截面角点少 16mm，"
        "只能靠 20mm 余量兜住）。另试并否掉'袜包鞋口'(_patch_v169_shoecuff.py 把鞋领口/鞋面点支撑成袜底喇叭，"
        "脚踝鼓成白靴筒吞掉鞋面)与'压低鞋帮'(_patch_v169_shoeflat.py 压平鞋顶到 y0.098，袜底成直切线像裤脚)。"
        "本版 _patch_v169_sockslim.py：删除旧袜重建，y 0.100..0.955 分 52 层（Δ16.8mm）×48 列；"
        "每层对'腿+脚皮肤三角形(mesh0 p0 c5/c7/c10-c13) ∩ 水平面'做精确求交，取交线点集凸包的方向支撑"
        "r_k=max(p-c)·u_k 作该层半径（先由截面点集算 bbox 中点、两轮 3 点平滑定环心，再以平滑后环心重算支撑，"
        "逐环 max(平滑, 原始) 后统一 +4mm，顶 3 环 +2mm）；法线=邻列×邻环叉积（仅 9 个退化点回落径向）；"
        "UV 仍 (0.09375,0.5)，权重仍最近 4 腿皮肤顶点反距离。中间高度线性插值保证包住（皮肤顶点/截面点 86 层复核穿出 n=0）。"
        "尺寸：踝(y0.15) 77×75mm（v168 约 115×130）、小腿肚(y0.23) 81×79、膝(y0.44) 118×111、大腿(y0.69) 122×116。"
        "面数 105532 -> 112540 tri，15 mesh/31 prim/8 材质/188 joints/570 morph/36 springs 不变。"
        "差分 vs v168：0°7312px、35°7603px、90°5677px、180°6536px、walk_35 7582px，全落 rows 288-547（腿部）。"
        "UDP 48086 happy/surprised/sad/neutral 全收。性能（静置复测）：idle 58.56/48.00/50.15 fps、walk 69.00/35.50 fps，"
        "p50 1.39..2.29ms，p95 2.82..5.50ms，rss 194MB。")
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