import json, hashlib, os, glob
mp = r"F:\WhaleGirlPet\3d\assets_manifest.json"
m = json.load(open(mp, encoding="utf-8"))
items = m["files"] if isinstance(m, dict) and "files" in m else m
print("before", len(items))
base = r"F:\WhaleGirlPet\3d\assets\models"
files = sorted(glob.glob(os.path.join(base, "whale_girl_b1_maid_v171_shoe2.*")))
new = [f for f in files if f.lower().endswith((".vrm", ".wgm", ".msz"))]
print(len(new), [os.path.basename(f) for f in new][:3])
prov = ("v171 鞋型收敛（shoe2）：v170 鞋壳的圆顶锚点原在 (cx, YFLOOR) 底线上，收缩时底缘 e0/e1 仍贴地、"
        "apex 在 y=floor+0.18h，正视鞋尖底部成锯齿、侧视鞋尖成楔块。本版 _patch_v171_shoe2.py 在 v170 基础上改："
        "① 圆顶锚点抬到 (cx, YFLOOR+0.45h)，圆顶同时收底 -> 鞋尖圆收上翘，去锯齿；"
        "② 后跟封口心 z 外凸 0.8mm（去背面暗点尝试，残留一个极小的后跟中心点，仅 zBack 近景可见）；"
        "③ 试过并关掉的模块（脚本内开关，默认关，留代码不生效）：收鞋头 TOE_NARROW=0.20（z>0.075 绕环心收 x）"
        "与鞋底沿 WELT_W=2.5mm（y<0.030 水平外扩）-> 收窄把鞋壳压进脚趾皮肤，zF 鞋尖两侧露皮，关掉；"
        "玛丽珍横带 STRAP_ON（沿 ring8 顶部弧段 13..23 列建 9mm 宽 4mm 厚矩形管，88v/168tri，绕序按参考法向自动翻）"
        "-> 正视为一道淡带、侧视只成鞋面上一块小凸块，观感不增益，关掉；试过用 cell4 给鞋底分层再加窄减料，同样关掉。"
        "结果：p5 仍 1300v/2520tri（与 v170 同拓扑同面数），全模 114668 tri，15 mesh/31 prim/8 材质/188 joints/570 morph/36 springs 不变。"
        "差分 vs v170：0°68px、35°25px、90°17px、180°0px、walk_35 26px，全落 rows 548–582 cols 159–259（鞋尖）。"
        "UDP 48088 happy/surprised/sad/neutral 全收。性能（CPU 负载 93%）：idle 46.55/45.19/34.89 fps、walk 41.12/41.86 fps，"
        "p50 1.70–3.33ms，p95 4.33–8.80ms，rss 194MB。")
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