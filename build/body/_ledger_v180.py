import io
p = r"F:\WhaleGirlPet\docs\b1-v22-audit-20261216\README.md"
sec = r"""## 194. v180 clean — 全模零面积退化三角清理（删 553 tri，视觉零变化）（2026-12-19）

**起点（读 v179 vrm 逐 prim 实测）.** 对 31 个 prim 逐个算三角面积（0.5·|(b−a)×(c−a)|）：共 553 个面积 <1e-10 m² 的退化三角 —— m6 p5 鞋壳 **426**（v177 夹列把多列夹到 rim 同一点所致，v177 遗留 ⑥）、m5 p0 头发 **121**（最小 1.6e-13）、m1 p0 耳鳍L 1、m2 p0 耳鳍R 1、m8 p0 呆毛 1、m11 p0 鲸鱼标 3；其余 25 个 prim 为 0。另 m4 p0 尾巴 619v 只用了 505v、m0 p0 手部旧手 818v/侧孤立（v179 起未索引），不影响渲染。

**本版改动（`build/body/_patch_v180_clean.py`，只换 6 个有退化三角的 prim 的 indices accessor；顶点/attribute/关节/权重/材质/节点/网格结构全不动）.**
1. 逐 prim 删面积 <1e-10 的三角，索引重写为新的 uint16 accessor。
2. 规模：114644 → **114091 tri**（−553），15 mesh / 31 prim / 8 材质 / 188 joints / 570 morph / 36 springs。

**验收.** lint `meshes=15 prims=31 tris=114091 joints=188 morphs=95 | OK`；cook `114091 triangles, 188 joints, 570 morph targets`。抓帧同 v179 十六机位（`v180_four_views.png`）。差分 vs v179：**十六个机位逐像素 |Δ|>30 的像素数全部为 0**，通道和最大差 2–3（8bit 舍入级）→ 视觉零变化，反证删掉的确是不渲染的退化三角；不涉及观感，不做观感补图。UDP 48097：happy / surprised / sad / neutral 全收（`v180_udp.log`）。性能（Win32_Processor.LoadPercentage 实测 91–100%，机噪大；同一轮 idle/walk 各跑 4/3 次）：idle 27.48 / 35.64 / 24.78 / 24.68 fps，walk 27.89 / 30.63 / 45.11 fps，p50 2.12–6.78ms，p95 6.74–54.09ms，p99 7.38–105.12ms，hitch 1–4，rss 173.5–195.5MB（低值与 hitch 随主机抢占抖动；本版三角更少且画面像素级一致，无结构性回退证据，但本轮未能测得干净的高帧数）。

**遗留.** ① 手为连指手套无分指（旧指骨 52..66/71..85 空挂）×2；② 尾/裙动态穿模定量；③ 发布侧收尾（未签名安装包 SHA256 说明、B 类署名素材不入公开仓）；④ Toon 接壳定发布风格；⑤ 鞋底仍是外扩斜裙；⑥ 手部新顶点 UV 恒定色；⑦ 孤立/未用顶点（手旧手 818v/侧、尾巴 114v、鞋壳 96v 等）仍在 accessor 中，如需压缩可留待发布前统一 compact。

**入库.** 27 文件（vrm/wgm + tex0..24.msz），manifest 2924 → 2951，asset_guard 扫描 2949 文件 OK；vrm 32,918,028 B SHA256 `8935908B469767221894C25A555A6FEEF813B18FBB7DBC4A87C33FCB0678E07F`，wgm 3,704,410 B SHA256 `8C1770EEB2EFB6E02A96928CD90D6A16CFBE5F0CFDD1A3D9A2CA6E215D770079`。
"""
s = io.open(p, encoding="utf-8").read()
if "## 194. v180" not in s:
    s = s.rstrip("\n") + "\n\n" + sec
    io.open(p, "w", encoding="utf-8", newline="\n").write(s)
    print("appended, lines", s.count("\n")+1)
else:
    print("already present")