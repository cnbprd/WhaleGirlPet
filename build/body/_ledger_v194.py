import io
p = r"F:\WhaleGirlPet\docs\b1-v22-audit-20261216\README.md"
sec = r"""## 208. v194 soletab — 鞋底外扩斜裙改为独立「鞋底台」几何（+712v/+710tri，118631→119341）（2026-12-19）

**起点.** 台账 206 遗留⑦「鞋底仍是外扩斜裙」：v178 把鞋壳底缘（y<Y_W）沿 x 线性外扩 WELT_W=5.0mm，侧面看是圆鼓斜坡而非「竖直边 + 水平底沿」的厚底搁板。

**改动（`build/body/_patch_v194_soletab.py`，读 v193）.** 只动 m6 p5；不改原鞋壳，在其外追加一圈独立鞋底台（每侧）：
- 周边轮廓 71 点：+r 侧 26 段（z -0.0915→0.157，19 个 z 站 `[-0.0915,-0.0745,...,0.1460,0.1490,0.1520,0.1550,0.1570]` 线性插值 rmax/rmin 包络；z>=0.144 用 1.2mm 窄窗跟随鞋尖收窄，其余 3.0mm 窗）+ 鞋尖端帽椭圆 NA=10（短半轴 B_CAP_T 3.0mm，半长轴 rad_t=(半宽+WMM)=3.5mm）+ −r 侧 26 段 + 鞋跟端帽椭圆 NA=10（B_CAP 6.0mm，rad_h 9.0mm）。
- 台面高度 ywt = min(Y_W(z), 站顶−0.0045)，下限 0.0185；Y_W：z≤−0.036→0.044（跟块），z≥−0.020→0.038，之间线性。
- 每周边点 5 顶点：A(ledge 内, y=yw−0.2mm, 法向 +y) / Bt(ledge 外, ro, y=yw) / Bw(壁顶, ro, y=yw, 水平外法向) / Cw(壁底, ro, y=0.015) / D(底内, y=0.0149, 内缩 BOT_IN 2.0mm)；外壁外扩 WMM 3.5mm，ledge 内缩 LEDGE_IN 1.5mm。
- 面：ledge quad（+y）+ wall quad（水平外法向）+ 底面 D 环→圆心 cv（每鞋 1 个）三角扇封底（−y）；uv 全 cell4 (0.28125, 0.5)，J=97（右）/110（左）权重 1。
- 数量：每侧 71×5+1=356v / 355tri → 两侧 **+712v / +710tri**；m6 p5 1232→**1944v**，2302→**3012tri**；总 118631→**119341**。new bbox x[−0.1497,0.1509] y[0.0149,0.0440] z[−0.0975,0.1600]；退化三角 0。

**排错.** ① 站列表误含横带/圆顶 z 站、`zs[:20]` 截错 → 硬编码 19 站；② 有站无底顶点 → 分开 zb_t 插值；③ +r 侧 rb 符号写反（`+BOT_IN` → `−BOT_IN`）；④ 环闭合时跟弧末点与首点重合产生 12 个退化三角 → 跟弧取 `[1:-1]`；⑤ 端帽包络 rb 用底轮廓半宽导致 D 点外飘（0.1195）→ 改 `rc+(rad−0.0012)·sin`；⑥ 首版端帽为半径 10.5mm 圆 → 鞋尖前凸成鸭嘴 ledge → 改椭圆短半轴 B_CAP=3.5mm；⑦ 底面只做 1.2mm 宽环、中间有洞（透出黑月牙）→ 改 D 环→cv 三角扇封底；⑧ ledge 高度在鞋尖骤降成台阶 → ywt 改 ytop−0.0045（自 0.010）；⑨ 鞋尖前脸读成方形凸块 → ① 鞋尖站用 1.2mm 窄窗跟随鞋壳收窄（rad_t 10.5→3.5mm）；② 鞋尖端帽鼓出独立 B_CAP_T 3.0mm（跟端帽 6.0mm）；③ 端帽点数 NA 8→10。

**验收.** lint `meshes=15 prims=31 tris=119341 joints=188 morphs=95 | OK`；cook `119341 triangles, 188 joints, 570 morph targets`，36/36 springs，draw plan 31 prim / 30 batches。十六机位 `v194_*.png` + `v194_four_views.png`；**差分 vs v193：0 470（rows549..576 cols173..262）/ 35 526 / 90 374 / 180 496 / legs 68（rows605..619）/ legSide 0 / sh0 10622 / sh35 11029 / sh90 7613 / sh270 10133 / zF 11609 / z35 13156 / zSide 9603 / zSideR 11587 / zBack 11310 / walk_35 538；TOTAL 99134**（鞋特写近景几乎全鞋区属预期）。观感（`dbg_soletab_sh0.png` / `dbg_soletab_z35.png` / `dbg_soletab_zF_zoom.png`）：侧面已读成「竖直边 + 水平底沿」的厚底搁板，明显优于 v193 的圆鼓斜坡；zF 极端近景鞋尖正前仍见 7mm 宽的极窄小舌（端帽椭圆所致，全身/半身机位不可见）。UDP 48111 happy / surprised / sad / neutral 全收（`v194_udp.log`）。性能（LoadPercentage 实测 56/53/62/79/46%，机噪大）：idle 39.43 / 73.99 / 68.71 fps，walk 55.52 / 60.88 fps，p50 1.34–2.00 ms，p95 2.47–3.73 ms，p99 4.19–5.56 ms，hitch 1，rss 194.6–194.8 MB。

**入库.** 27 文件（vrm/wgm + tex0..24.msz），manifest 3302 → 3329，asset_guard 扫描结果见提交说明；vrm 15,611,408 B SHA256 `061CECCA1915C39DB133DBCFFAEFA83E81F184A5A2E67075BB643CD89F950C20`，wgm 3,754,860 B SHA256 `F0A63FBA8C6FB469AA6E01DD0255ABCF54B497EDF42FCC150198098F49C6CFB1`。

**遗留.** ③ 手指为刚体；④ 尾/裙动态穿模定量；⑤ 发布侧收尾（未签名包 SHA256 说明、B 类署名素材不入公开仓）；⑥ Toon 发布风格是否加描边待用户拍板；⑧ 手部 UV 恒定色；⑨ m3 Face 6 prim 属性未压；⑩ PNG 贴图 6.9MB 未重编码；⑫ 围裙 p7 结随根骨不动；⑬ 肩荷叶边无物理；⑭ 鞋尖正前 7mm 端帽小舌（仅 zF 极端近景可见）。
"""
s = io.open(p, encoding="utf-8").read()
if "## 208. v194" not in s:
    s = s.rstrip("\n") + "\n\n" + sec
    io.open(p, "w", encoding="utf-8", newline="\n").write(s)
    print("appended, lines", s.count("\n")+1)
else:
    print("already present")