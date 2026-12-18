import json, hashlib, os, glob
mp = r"F:\WhaleGirlPet\3d\assets_manifest.json"
m = json.load(open(mp, encoding="utf-8"))
items = m["files"] if isinstance(m, dict) and "files" in m else m
print("before", len(items))
base = r"F:\WhaleGirlPet\3d\assets\models"
files = sorted(glob.glob(os.path.join(base, "whale_girl_b1_maid_v188_sleeveband.*")))
new = [f for f in files if f.lower().endswith((".vrm", ".wgm", ".msz"))]
print(len(new))
prov = ("v188 袖口饰带（sleeveband）：对照立绘 ref_front_torso.png，白袖口之前有一圈藏青底金纹饰带。"
        "实测 v187 m6 p0 上臂袖筒（joint49）到 x≈0.34 止、悬垂钟形袖腹 y1.25..1.36/z 到 0.137，前臂轴 (y1.3954,z−0.0278) 上 x0.36..0.434 是裸露皮肤（半径 0.026→0.022）。"
        "在 m6 p0 末尾追加 13 环×28 列（每侧 364v/672tri，两侧 728v/1344tri）：x 0.4040..0.4340，截面用 v182 前臂椭圆表线性外推，a=interp+t / b=interp+t；"
        "首尾收口 t=0.0005 埋入皮肤（末环 = 白袖口首环 x0.4340 t0.0005），外套 t 从 2.0mm 渐到 3.2mm；两道金线边 (0.4070/0.4085 与 0.4305/0.4320, cell2) + 中段 3 行 (0.4140/0.4190/0.4240) 斜向金纹 ((k+r)%3==0 取金 cell2，其余藏青 cell0)。"
        "绕序径向判据翻面（0.000→1.000），顶点法向朝外 1.000；x>0 100% joint50 LeftForeArm，x<0 镜像反绕序 100% joint69 RightForeArm。"
        "三角 116631→117975(+1344)；m6 p0 15232→15960v；lint OK 15/31/188 joints/95 morphs；cook 117975 triangles/188 joints/570 morph/36 springs。"
        "差分 vs v187：仅臂部行 rows 208..241 — 0 304 / 35 195 / 90 160 / 180 244 / walk_35 252 像素，其余 11 机位全 0。"
        "UDP 48105 happy/surprised/sad/neutral 全收；性能(CPU LoadPercentage 83%) idle 38.67/59.75/41.93 fps、walk 47.12/47.68 fps，"
        "p50 1.93-5.37ms, p95 2.88-13.84ms, p99 7.22-15.76ms, hitch=1, rss 173.4-198.5MB。")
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
