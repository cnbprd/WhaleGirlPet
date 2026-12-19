import io
p = r"F:\WhaleGirlPet\docs\b1-v22-audit-20261216\README.md"
sec = r"""## 207. v193 bowtrim — v189 蝴蝶结金边收细：环带内插藏青中环（+20v/+40tri，金边只占外 20% 宽）（2026-12-19）

**起点.** 台账 206 遗留②「蝴蝶结金边偏粗」：v189 两个围裙下摆藏青底金边小蝴蝶结，每环的环带从内环（0.60 缩放，藏青）到外环（1.00 缩放，金）只有一圈 10 三角，顶点色线性渐变 → 金色铺满整条环带，0° 视图上只剩"金圈包藏青心"。

**改动（`build/body/_patch_v193_bowtrim.py`，读 v192）.** 只动 m6 p0。
- 定位：v192 经 pack 后顶点已重排，改用几何+UV 筛选：|x| 0.06..0.16 / y 0.755..0.835 / z 0.268..0.328 且 uv 为藏青 (0.03125,0.5) 或金 (0.15625,0.5) → **86v / 92tri**；连通块 10 个，尺寸 `[6,6,6,6,9,9,11,11,11,11]`（每结：环×2 = 11v、垂尾×2 = 6v、结心 = 9v）。
- 只在 4 个 11v 环块内操作：块内 6 藏青 = 1 心 + 5 内环，5 金 = 外环，环带三角 10 个（5×(藏青,金,金) + 5×(藏青,金,藏青)）。
- 配对：内环点 p 的配对的外环点 P = 与 p 相对环心 c 同向（cos>0.99）的那个金顶点；Q = 同三角里的另一金顶点；q = 1 金三角里的另一藏青顶点。与绕序/镜像无关（左结是镜像反绕序，不依赖顺序）。
- 新顶点：每内环点 1 个中环点 M = p + 0.80·(P − p)（整体 0.92 缩放），法向 = normalize(N_p + 0.80·(N_P − N_p))，uv 藏青 (0.03125,0.5)，JOINTS/WEIGHTS 拷自 p。
- 重划：每 quad 原 2 三角 (p,P,Q)+(p,Q,q) → 4 三角 内环带 (p,Mp,Mq)+(p,Mq,q) 纯藏青 + 外环带 (Mp,P,Q)+(Mp,Q,Mq) 藏青→金 → 金只占环带外 20% 宽。每 quad 4 新三角朝向以原 row1 法向为参考逐个校正（80/80 同向，frac 1.000）。
- 数量：m6 p0 16254→**16274v**，30508→**30548tri**；总三角 118591→**118631**。

**排错.** ① 初版按「同三角内第 1 个金 = P」配对，左结（镜像）row1 存储顺序反了 → `assert len(cand)==1` 空；② 改「同三角 2 金 + 1 金混判」，一个内环点在两块环带里都出现（上一 quad 的 q）→ t2 有 2 个候选；③ 终版：t1 唯一（2 金），P 用「相对环心同向」定、Q 取另一金，t2 用「含 p 与 Q 的 1 金三角」唯一定 q；④ 首版朝向自检 frac 0.500（镜像侧新三角反绕）→ 改为每 quad 以原 row1 法向为参考翻面，frac 1.000。

**验收.** lint `meshes=15 prims=31 tris=118631 joints=188 morphs=95 | OK`；cook `118631 triangles, 188 joints, 570 morph targets`，36/36 springs，draw plan 31 prim/30 batches。十六机位 `v193_*.png` + `v193_four_views.png`；**差分 vs v192：0° 255px（rows328..344 cols165..257）/ 35° 202px（rows328..343 cols125..198）/ 90° 56px（rows325..339 cols115..126）/ walk_35 196px（rows333..350 cols124..197），其余 12 机位 0；TOTAL 709**——全部落在两个蝴蝶结区域。6× 放大对照 `dbg_bowtrim_cmp.png`（上 v192 / 下 v193）：v192 环带整条黄，v193 环面主体藏青、仅外缘细金线。UDP 48110 happy / surprised / sad / neutral 全收（`v193_udp.log`）。性能（LoadPercentage 实测 96%，机噪大）：idle 55.27 / 37.38 / 34.93 fps，walk 34.02 / 36.62 fps，p50 2.23–4.23 ms，p95 3.83–14.68 ms，p99 9.09–20.35 ms，hitch 1，rss 169.6–194.6 MB。

**入库.** 27 文件（vrm/wgm + tex0..24.msz），manifest 3275 → 3302，asset_guard 扫描 3300 文件 OK；vrm 15,491,424 B SHA256 `119777E9973089F5CA28B2E6A3BBA92AACEFF3A2DB28EE7471E02B761EB7E5A5`，wgm 3,724,968 B SHA256 `37EC59EEA78CA8FF75EF412DBE3C08404566063A7CD1CA5B1E08BBB81C6DAFAE`。

**遗留.** ③ 手指为刚体（无指骨驱动）；④ 尾/裙动态穿模定量；⑤ 发布侧收尾（未签名包 SHA256 说明、B 类署名素材不入公开仓）；⑥ Toon 发布风格是否加描边待用户拍板；⑦ 鞋底仍是外扩斜裙；⑧ 手部 UV 恒定色；⑨ m3 Face 6 prim 属性未压；⑩ PNG 贴图 6.9MB 未重编码；⑫ 围裙 p7 结随根骨不动；⑬ 肩荷叶边已加厚但无物理。
"""
s = io.open(p, encoding="utf-8").read()
if "## 207. v193" not in s:
    s = s.rstrip("\n") + "\n\n" + sec
    io.open(p, "w", encoding="utf-8", newline="\n").write(s)
    print("appended, lines", s.count("\n")+1)
else:
    print("already present")