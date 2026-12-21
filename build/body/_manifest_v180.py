import json, hashlib, os, glob
mp = r"F:\WhaleGirlPet\3d\assets_manifest.json"
m = json.load(open(mp, encoding="utf-8"))
items = m["files"] if isinstance(m, dict) and "files" in m else m
print("before", len(items))
base = r"F:\WhaleGirlPet\3d\assets\models"
files = sorted(glob.glob(os.path.join(base, "whale_girl_b1_maid_v180_clean.*")))
new = [f for f in files if f.lower().endswith((".vrm", ".wgm", ".msz"))]
print(len(new))
prov = ("v180 零面积三角清理（clean）：全模 31 个 prim 逐一按面积 <1e-10 m^2 删退化三角，共删 553 个（m6 p5 鞋壳 426 = v177 夹列遗留；m5 p0 头发 121；"
        "m1 p0 耳鳍L 1、m2 p0 耳鳍R 1、m8 p0 呆毛 1、m11 p0 鲸鱼标 3）；只换各 prim 的 indices accessor，顶点/属性/关节/权重/材质/节点/网格结构全不动。"
        "全模 114644 → 114091 tri(−553)，15 mesh/31 prim/8 材质/188 joints/570 morph/36 springs；lint OK；cook 114091 triangles/188 joints/570 morph targets。"
        "差分 vs v179：十六机位（0/35/90/180/legs/legSide/walk_35/sh0/sh35/sh90/sh270/zF/z35/zSide/zSideR/zBack）逐像素 |Δ|>30 的像素数全为 0，"
        "通道和最大差 2–3（8bit 舍入级）→ 视觉零变化，确认删的确实都是不渲染的退化三角。"
        "UDP 48097 happy/surprised/sad/neutral 全收；性能（Win32_Processor.LoadPercentage 实测 91–100%，机噪大）idle 27.48/35.64/24.78/24.68 fps、walk 27.89/30.63/45.11 fps, "
        "p50 2.12-6.78ms, p95 6.74-54.09ms, p99 7.38-105.12ms, hitch 1-4, rss 173.5-195.5MB（低值与 hitch 随主机抢占抖动，与 v179 无结构性差异）。")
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