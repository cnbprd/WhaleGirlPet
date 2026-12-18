import json, hashlib, os, glob
mp = r"F:\WhaleGirlPet\3d\assets_manifest.json"
m = json.load(open(mp, encoding="utf-8"))
items = m["files"] if isinstance(m, dict) and "files" in m else m
print("before", len(items))
base = r"F:\WhaleGirlPet\3d\assets\models"
files = sorted(glob.glob(os.path.join(base, "whale_girl_b1_maid_v189_skirtbows.*")))
new = [f for f in files if f.lower().endswith((".vrm", ".wgm", ".msz"))]
print(len(new))
prov = ("v189 裙摆/围裙下角小蝴蝶结（skirtbows）：对照立绘 ref_adult_small.png，白围裙下缘左右各有一个藏青底金边小蝴蝶结。"
        "实测 0° 视图 v188：藏青裙面被白围裙(1474v)+褶边(m13)+围裙下摆白带(m6 p7 z0.224..0.325)遮住，前裙只露约 10px 窄条；故结改贴在朝向镜头的围裙下摆白带 m6 p7 上（外法向 n≈(0.39,0.35,0.85)）。"
        "在 m6 p0 末尾追加 2 个贴片蝴蝶结（右侧建模 + x 镜像左侧）：单结 43v/46tri，两侧 +86v/+92tri；"
        "局部系由 p7 区域最小二乘拟合平面 z=0.6619−0.4528x−0.4155y (|res| 4.4mm)，eu=(0.911,0,−0.412)、ew=(0,0.923,−0.384)、en=(0.386,0.354,0.852)，结心 (0.102, 0.800, 0.2833)；"
        "每侧 1 心+5 内环(藏青)+5 外环(金) 心 fan+环带 15tri，结心 1+8 边穹顶金 8tri，两条垂尾各 3 行×2 列 4tri（末行金尖）；整体 S=1.28 放大、离面基准 HBASE=10mm（跨过 p7 褶皱 ±10mm）；分部件绕序校正后朝外 1.000；"
        "权重原样拷 p7 顶点（全 joint0 刚挂根骨）；三角 117975→118067(+92)，m6 p0 15960→16046v；lint OK 15/31/188/95；cook 118067 triangles/188 joints/570 morph/36 springs。"
        "差分 vs v188：0 592(rows328..353) / 35 485 / 90 134 / walk_35 490 / legs 146(rows0..10 结底露在画面上缘)，其余 10 机位 0。"
        "UDP 48106 happy/surprised/sad/neutral 全收；性能(CPU 82%) idle 26.33/45.61/54.34 fps、walk 41.41/47.34 fps，p50 1.94-4.08ms, p95 4.40-83.89ms, p99 5.41-114.46ms, hitch 1-4(首轮冷启动), rss 169.5-194.4MB。")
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
