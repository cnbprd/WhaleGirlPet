import json, hashlib, os, glob
mp = r"F:\WhaleGirlPet\3d\assets_manifest.json"
m = json.load(open(mp, encoding="utf-8"))
items = m["files"] if isinstance(m, dict) and "files" in m else m
print("before", len(items))
base = r"F:\WhaleGirlPet\3d\assets\models"
files = sorted(glob.glob(os.path.join(base, "whale_girl_b1_maid_v179_hand.*")))
new = [f for f in files if f.lower().endswith((".vrm", ".wgm", ".msz"))]
print(len(new))
prov = ("v179 重做双手（hand）：旧手（mesh0 p0, |x|>0.499, 818v/1202tri/侧）实测只是 2.6cm 小团块(x 0.499..0.5245)+4 根 1cm 细指桩(Ø5.5mm)+一根 3cm 针状拇指(基 12mm→尖 0) → "
        "渲染中双手读作白色尖锥/刀片。本版 _patch_v179_hand.py 只改 mesh0 p0：删旧手三角(任一顶点 |x|>0.499，每侧 1202 → 共 2404)，"
        "在腕环(x≈0.4966, 13v, 中心 y1.396/z−0.0278, 半高 15.5mm/半宽 22.6mm)外新建「连指手套」式手：手掌 7 段超椭圆截面(x 0.487..0.549, 半高 15.5→12.0mm, 半宽 22.6→29.0mm, 指数 2.2→2.7, 16 列) "
        "+ 指套圆顶 6 环(x 0.549..0.601, sc=(1−u^3)^0.5 钝顶) + 拇指胶囊(基 (0.517,1.390,−0.006) 方向 (0.50,−0.10,0.86) 化, 长 3.2cm, R 6.4→5.8mm 半球帽, 10 列)；每手 270 新顶点 / 510 新三角。"
        "新顶点权重 100% 挂手骨（x>0: joint 51 J_Bip_L_Hand；x<0: joint 70 J_Bip_R_Hand），UV 固定 (0.86,0.55)（body 图集 _10 实测 (250,235,222) 肤色）；法向按三角面积加权平滑重算，"
        "绕序按外法向自动校正（掌/指外翻率 1.000→翻, 拇指 0.000→不翻），左手为镜像+反绕序。旧手 818v/侧 留作孤立顶点不再被索引。"
        "新右手 bbox x 0.487..0.601 y 1.3805..1.4115 z −0.054..0.0221（总长 10.4cm, 宽 5.8cm）。全模 114644 tri(−1384)，15 mesh/31 prim/8 材质/188 joints/570 morph/36 springs；"
        "lint OK；cook 114644 triangles/188 joints/570 morph targets。"
        "差分 vs v178：0°/35°/90°/180° 473/540/508/257 px（rows 243–281 双手区，cols 左右手），walk_35 552；legs/legSide/sh0/sh35/sh90/sh270/zF/z35/zSide/zSideR/zBack 全 0（未波及）。"
        "观感：双手从短尖锥变为更宽更长、末端圆钝的手套形掌（90° 视角最清楚：圆头长圆板；35° 见掌面 5cm 宽），不再有针状拇指。"
        "排错：① 初版顶点基址误用环数(count)而非顶点数 → cap/拇指索引错位，改 nr*COLS 基址；② 镜像三角忘加 n0 偏置指向旧身体顶点段，已补；③ 拇指外法向判据首版仅径向，端帽半球一半判负(0.527)，改为端帽区叠加 +td。"
        "UDP 48096 happy/surprised/sad/neutral 全收；性能（Win32_Processor.LoadPercentage 实测 93%）idle 26.93/55.50/44.22 fps、walk 38.17/38.64 fps, "
        "p50 2.05-5.11ms, p95 2.90-21.86ms, p99 7.29-25.72ms, hitch=1, rss 173.4-173.5MB（idle1/walk1 抖动来自机噪）。")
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