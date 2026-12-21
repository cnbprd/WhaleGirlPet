import json, hashlib, os, glob
mp = r"F:\WhaleGirlPet\3d\assets_manifest.json"
m = json.load(open(mp, encoding="utf-8"))
items = m["files"] if isinstance(m, dict) and "files" in m else m
print("before", len(items))
base = r"F:\WhaleGirlPet\3d\assets\models"
files = sorted(glob.glob(os.path.join(base, "whale_girl_b1_maid_v184_shoulder.*")))
new = [f for f in files if f.lower().endswith((".vrm", ".wgm", ".msz"))]
print(len(new))
prov = ("v184 肩部荷叶边（shoulder）：对照立绘 ref_ear_crop2x.png，肩上（领侧到肩头）补一圈白色细褶荷叶边。"
        "前一版「绕上臂 armhole flounce」（m6 p0 x0.145..0.20，半径 0.046..0.041 × mult 0.94..1.78，joint49）试做后前视差分 0px（被躯干完全遮住）、仅侧视 360px，已弃并删文件。"
        "定稿：在 m6 p0 追加 4 行×26 列网格（每侧 104v/150tri，两侧 208v/300tri）铺在 J3 肩帽顶上：x=0.060/0.095/0.130/0.166，z −0.075..+0.105；"
        "y=ys(x,z)+0.002+amp_i*pleat(z)，ys 按实测肩顶包络（台面 z∈[−0.04,0.07] y=1.432，前后坡斜率 1.45），amp=0/0.005/0.013/0.024，"
        "pleat=0.5+0.5cos(2π(z+0.075)/0.024)（5 波）；外行 x 随褶 +0.004*pleat、z 端随褶 ±0.004；UV cell3 (250,248,241) u=0.21875；权重 100% joint3 UpperChest（与肩帽同骨）。"
        "三角 115195→115495(+300)；lint OK 15/31/188 joints/95 morphs；cook 115495 triangles/188 joints/570 morph/36 springs。"
        "差分 vs v183：仅肩部行 rows 131..167 — 0 821 / 35 876 / 90 348 / walk_35 841 像素，180 背面及 legs/legSide/sh0/sh35/sh90/sh270/zF/z35/zSide/zSideR/zBack 11 机位全 0。"
        "UDP 48101 happy/surprised/sad/neutral 全收；性能(Win32_Processor.LoadPercentage 85-100%) idle 44.34/33.88/48.27 fps、walk 39.16/49.39 fps，"
        "p50 1.86-2.56ms, p95 5.63-9.26ms, p99 6.48-14.61ms, hitch=1, rss 173.9-193.2MB。")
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
