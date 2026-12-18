import json, hashlib, os, glob
mp = r"F:\WhaleGirlPet\3d\assets_manifest.json"
m = json.load(open(mp, encoding="utf-8"))
items = m["files"] if isinstance(m, dict) and "files" in m else m
print("before", len(items))
base = r"F:\WhaleGirlPet\3d\assets\models"
files = sorted(glob.glob(os.path.join(base, "whale_girl_b1_maid_v178_sole.*")))
new = [f for f in files if f.lower().endswith((".vrm", ".wgm", ".msz"))]
print(len(new))
prov = ("v178 鞋底/跟块分层台阶（sole）：v177 鞋壳网格本身是平底(y=YFLOOR=0.015 截平)，底/跟层次只靠 cell4/cell5 色带，无几何台阶。"
        "本版 _patch_v178_sole.py 只改 mesh6 p5 前 1300v 的 POSITION/NORMAL/TEXCOORD_0（顶点数/索引/关节/权重/横带+金扣(1300..1491) 不动）："
        "鞋底沿线 Y_W(z)：z<=-0.036 为 0.050(跟块)、z>=-0.020 为 0.038、之间线性过渡；对 y<Y_W 的壳顶点沿水平径向(x-环心x 朝外)外扩 "
        "w=WELT_W*clip((Y_W-y)/(Y_W-0.015),0,1)，WELT_W=5.0mm → 底沿/跟块形成外扩斜裙，底部轮廓比鞋面外扩 5mm（侧+ 底 y<0.02 顶点 x 0.0536..0.1381→0.0486..0.1429），"
        "同批顶点 UV cell5→cell4(25,29,36) 作为底沿/跟色带，其余保持 cell5(13,16,22)；法向按引用 <1300 的三角重算。"
        "排错：① 曾试 cell12(58,74,112) 做底沿色 → 小屏低 mip 下与相邻 cell11/13 串色，鞋沿现蓝白橙彩虹条纹，弃；② 曾试 y<Y_W-6mm 整步外扩(SHELF 方案) → 逐顶点阈值在不同环/列间跳变，"
        "底沿成锯齿阶梯，弃；③ 首版 RAMP 3.2mm 太弱，加到 5.0mm 并把跟块沿线抬到 0.050。"
        "全模 116028 tri（与 v177 同），15 mesh/31 prim/8 材质/188 joints/570 morph/36 springs；lint OK；cook 116028 tri/188 joints/570 morph。"
        "差分 vs v177：0°/35°/90°/180° 255/248/106/109px(rows 536-577 鞋底)，legs 839、legSide 222、walk_35 249；"
        "zF 5946、z35 5848、zSide 3378、zSideR 7259、zBack 1919、sh0 6345、sh35 5950、sh90 2034、sh270 5650。"
        "观感：zSide/zSideR/legs 鞋底外缘各多出一圈偏浅藏青底沿、后跟段底沿更高更厚形成跟块楔形，侧视底边出现可见外扩台阶，无彩虹条纹/锯齿。"
        "UDP 48095 happy/surprised/sad/neutral 全收；性能（Win32_Processor.LoadPercentage 实测 100%）idle 42.22/46.34/43.47 fps、walk 40.75/49.17 fps, "
        "p50 2.02-3.64ms, p95 4.72-10.09ms, p99 7.61-16.68ms, hitch=1, rss 173.8-194.4MB。")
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