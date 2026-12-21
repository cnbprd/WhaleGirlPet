import io
p = r"F:\WhaleGirlPet\docs\b1-v22-audit-20261216\README.md"
sec = r"""## 212. v198 soletip — 鞋尖端帽小舌收窄（m6 p5 toe cap B_CAP_T 3.0→2.2mm、rad_t 下限 1.8mm；差分仅鞋区 547 px）（2026-12-19）

**起点.** 台账 211 遗留⑭「鞋尖正前 7mm 端帽小舌（仅 zF 极端近景可见）」。

**实测（v197）.`v197_zF.png` 极端近景（相机距鞋尖 ~0.4m）鞋尖正中可见一条竖立「小舌」：即鞋底台鞋尖端帽椭圆 wall 正对相机形成的端面，宽约 7mm、高约 3–4mm。**

**改动（`build/body/_patch_v198_soletip.py`，由 v194 脚本派生）.** 不改原鞋壳，仅调 m6 p5 鞋底台在鞋尖端的 2 个端帽参数：
- `B_CAP_T` 0.0030 → **0.0022**（端帽短半轴，−26.7%）；`rad_t` 由 `0.5*(f(rmax_t,zt0)−f(rmin_t,zt0))+WMM` 改为 `max(同上, 0.0018)`（原约 0.0035，现下限 0.0018 收拢到鞋尖两侧）。
- 其余 19 个 z 站包络、外壁 3.5mm、鞋底台网格拓扑（1944v/3012tri）、joint 97/110、uv cell4 全部沿用 v194。
- 排错：首次直接以 v197 为 SRC 补丁 → soletab 被二次叠加（tris 120051）；改为链式管道 v193→s1 soletip→s2 hemskin→s3 pngopt→s4 morphzero 重放，最终 tris 回到 119341。

**验收.** lint `meshes=15 prims=31 tris=119341 joints=188 morphs=95 | OK`；cook `119341 triangles, 188 joints, 570 morph targets`，36/36 springs。十六机位 `v198_*.png` + `v198_four_views.png`；差分 vs v197：zF 271 / sh35 100 / zSideR 57 / z35 56 / zSide 23 / sh0 19 / sh270 15 / walk_35 4 / 90 2，合计 **547 px**，其余 7 机位 0，全部落在鞋区。观感：`dbg_soletip_cmp_zoom.png`（左 v195/右 v198）端帽舌宽约减半，缩成鞋尖下一条细立边，标准 4 视与全身机位不可见。UDP 48115 happy / surprised / sad / neutral 全收（`v198_udp.log`）。性能（LoadPercentage 99/90/71/71/85%）：idle 29.02 / 44.40 / 50.05 fps，walk 53.50 / 47.35 fps，p50 1.92–4.00 ms，p95 5.67–15.44 ms，p99 6.94–34.93 ms，hitch 1，rss 170.5–194.7 MB。

**入库.** 27 文件（vrm/wgm + tex0..24.msz），manifest 3410 → 3437；vrm 12,726,704 B SHA256 `B32898868D485727F0C73977A2CA4DA0C5F0505723037F205C13AE0BFF936F6A`，wgm 3,754,860 B SHA256 `E3551A7C60725B46CAE27A9A93177416B028C35880A412D0784694828A18D389`。

**遗留.** ③ 手指为刚体；④ 尾/裙动态穿模定量；⑤ 发布侧收尾（未签名包 SHA256 说明、B 类署名素材不入公开仓）；⑥ Toon 发布风格是否加描边待用户拍板；⑧ 手部 UV 恒定色；⑬ 肩荷叶边无物理；⑭ 鞋尖端帽小舌收窄后极端近景仍留细立边（再收会低于鞋底台外壁壁厚 3.5mm 致端帽出现断口，需改端帽结构而非调椭圆）；⑮ walk 贴脸近景荷叶齿缝少量藏青（263→427 暗像素，标准机位不可见）。
"""
s = io.open(p, encoding="utf-8").read()
if "## 212. v198" not in s:
    s = s.rstrip("\n") + "\n\n" + sec
    io.open(p, "w", encoding="utf-8", newline="\n").write(s)
    print("appended, lines", s.count("\n")+1)
else:
    print("already present")