import json, hashlib, os, glob
mp = r"F:\WhaleGirlPet\3d\assets_manifest.json"
m = json.load(open(mp, encoding="utf-8"))
items = m["files"] if isinstance(m, dict) and "files" in m else m
print("before", len(items))
base = r"F:\WhaleGirlPet\3d\assets\models"
files = sorted(glob.glob(os.path.join(base, "whale_girl_b1_maid_v185_cuffwide.*")))
new = [f for f in files if f.lower().endswith((".vrm", ".wgm", ".msz"))]
print(len(new))
prov = ("v185 宽翻边白袖口（cuffwide）：对照立绘 ref_adult_small.png / ref_ear_crop2x.png，把 v182 的窄白袖口（x0.434..0.466 贴前臂环）外翻成宽袖口。"
        "在 m6 p0 末尾追加 7 环×20 列 = 140v/240tri（每侧），两侧 280v/480tri：接缝环(0.4660,t0.0005 与 v182 末环重合) → 外扩 (0.4700,t6.0mm) (0.4760,t11.5mm) → "
        "外缘金边环 (0.4825,t17.8mm,cell2 u0.15625) → 折边 (0.4830,t15.2mm) → 内壁 (0.4770,t9.0mm) → 收口贴回皮肤 (0.4700,t0.0005)；"
        "截面沿用 v182 椭圆公式 中心 (y1.3954,z−0.0278)，a=interp(0.425:0.0233/0.444:0.0208/0.463:0.0183/0.479:0.0167)+t，b 同理；白 cell11 u=0.71875；"
        "绕序按外扩段（前 3 段）径向判据翻面（翻前后向占比 0.000→1.000），内壁段朝内 0.000；x>0 100% joint50 LeftForeArm，x<0 镜像反绕序 100% joint69 RightForeArm。"
        "三角 115495→115975(+480)；m6 p0 14952→15232v；lint OK 15/31/188 joints/95 morphs；cook 115975 triangles/188 joints/570 morph/36 springs。"
        "差分 vs v184：仅臂部行 rows 235..256 — 0 195 / 35 147 / 90 120 / 180 173 / walk_35 162 像素，其余 11 机位全 0。"
        "UDP 48102 happy/surprised/sad/neutral 全收；性能(CPU LoadPercentage 51%) idle 40.22/25.16/49.57 fps、walk 46.20/42.61 fps，"
        "p50 1.54-4.79ms, p95 3.65-14.74ms, p99 9.15-20.78ms, hitch=1, rss 173.3-193.1MB。")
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