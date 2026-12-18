import json, hashlib, os, glob
mp = r"F:\WhaleGirlPet\3d\assets_manifest.json"
m = json.load(open(mp, encoding="utf-8"))
items = m["files"] if isinstance(m, dict) and "files" in m else m
print("before", len(items))
base = r"F:\WhaleGirlPet\3d\assets\models"
files = sorted(glob.glob(os.path.join(base, "whale_girl_b1_maid_v182_cuff.*")))
new = [f for f in files if f.lower().endswith((".vrm", ".wgm", ".msz"))]
print(len(new))
prov = ("v182 白袖口+金线（cuff）：对照立绘 ref_adult_small.png 的「白袖口带金边」，v181 袖端只有一整块藏青钟形袖（mesh6 p0 |x|>0.43 共 120v 全为 palette cell0 藏青），前臂从袖口顶伸出是光皮肤。"
        "本版在 mesh6 p0（MaidOutfitMesh / MaidPalette / doubleSided）末尾追加 2×200v/2×360tri：沿前臂 x 0.434..0.466 套 10 环×20 列椭圆白袖口"
        "（中心 y1.3954/z-0.0278，截面按 v179 实测前臂锥度 0.425→0.444→0.463→0.479 半高 23.3/20.8/18.3/16.7mm、半宽 28.2/26.5/24.7/23.4mm 线性插值，"
        "外套厚 4.5mm、金线 5.2mm，两端各收 1.5mm/0.5mm 埋进皮肤）；UV 白=cell11 (232,240,255) u0.71875（邻 cell10/12 为蓝族，低 mip 不发脏）、"
        "金=cell2 (221,181,77) u0.15625（邻 cell1/3 白）；权重 x>0 100% joint50 LeftForeArm、x<0 镜像反绕序 100% joint69 RightForeArm。"
        "三角 114091→114811(+720)；lint OK 15 mesh/31 prim/188 joints/95 morphs；cook 114811 triangles/188 joints/570 morph/36 springs。"
        "差分 vs v181：仅 arm 行有差 — 0 284 / 35 165 / 90 175 / 180 265 / walk_35 220 像素(rows 225..249)，其余 11 机位全 0。"
        "UDP 48099 happy/surprised/sad/neutral 全收；性能(Win32_Processor.LoadPercentage 63-97%) idle 40.75/33.95/34.73 fps、walk 40.34/48.81 fps，"
        "p50 1.92-6.56ms, p95 3.26-14.00ms, p99 6.97-25.67ms, hitch=1, rss 173.2-193.3MB。")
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
