import io
p = r"F:\WhaleGirlPet\docs\b1-v22-audit-20261216\README.md"
sec = r"""## 216. v202 cuffspring — 袖口三层环饰接 SpringBone（再复用 spring 8/11 各 3 节，1408v，差分 2167 px）（2026-12-19）

**起点.** 台账 215 遗留⑲「还剩 6 条零权重死链」+ 下一步建议「拿 2 条给袖口荷叶边挂 spring」。

**实测（v201）.** 袖口三层环饰是 m6 p0 的 6 个独立 comp：左 1393(袖口带 364v, uv0.0312)/3924(白环 200v)/8836(外白环 140v)，右 1421/3972/8876，各侧 704v，原 100% 绑 Left/RightForeArm（slot50/69）；腕部 x 范围 ±0.4057..±0.4828，轴线 y≈1.3944、z≈−0.0275（前臂骨中轴 y1.3944 z−0.0255）。

**改动（`build/body/_patch_v202_cuffspring.py`，读 v201）.** 复用 2 条死链：
- spring 8 `[138,137,136]` → 左袖口，spring 11 `[171,170,169]` → 右袖口；根节点从 LowerLeg(148/181) 改挂 LeftForeArm(92)/RightForeArm(111)，改名 `J_Sec_L/R_CuffFrill_01..03`，局部旋转归零。
- 链沿前臂轴：L (±0.408,1.3944,−0.0255)→(±0.447,1.3944,−0.0255)→(±0.478,1.3944,−0.0255)（R 镜像 x）；6 关节 `IBM = inv(W_new)`。
- m6 p0：每侧 704v 按 `s=clamp((|x|−0.4057)/0.0771)` 两段线性混合：s≤0.45 根→中 `(1−s/0.45, s/0.45)`；s>0.45 中→梢 `(1−(s−0.45)/0.55, (s−0.45)/0.55)`；原 slot50/69 替换为链 slots 155–157 / 175–177。
- spring 8/11：name `CuffFrill`、stiffness 0.45 / dragForce 0.25 / gravityPower 0；center 184 不变，无 colliderGroups（避让手臂球碰撞）。
- 数量全不变：15 mesh / 31 prim / 119661 tris / 188 joints / 95 morph / 36 springs / 551 acc / 398 bv / BIN 12,628,320 B；vrm 12,816,232 → **12,815,544 B**（−688）；wgm 3,763,955 → **3,764,001 B**（+46）。

**验收.** lint `meshes=15 prims=31 tris=119661 joints=188 morphs=95 | OK`；cook `119661 triangles, 188 joints, 570 morph targets`，`Springs mapped: 36/36 chains (noRoot=0, noSelf=0)`、31 prim/30 batches。`v202_*.png` 16 机位 + `v202_four_views.png`；差分 vs v201：0 511（x107–312 y222–255）/ 35 386 / 90 341 / 180 488 / walk_35 441，合计 **2167 px**，bbox 全在双腕，其余 11 机位 0。观感：`dbg_cuff_cmp_35R.png` / `dbg_cuff_cmp_walk.png`（左 v201 / 右 v202）三层环更松、外白环略外倾，随前臂摆动无撕裂。UDP 48119 happy / surprised / sad / neutral 全收（`v202_udp.log`）。性能（LoadPercentage 76/62/77/56/63%）：idle 50.26 / 60.07 / 68.28 fps，walk 58.22 / 60.85 fps，p50 1.31–1.91 ms，p95 3.00–4.81 ms，p99 3.97–9.84 ms，hitch 1，rss 194.6–198.7 MB。

**入库.** 27 文件（vrm/wgm + tex0..24.msz），manifest 3518 → 3545；vrm SHA256 `DD2453A7242AF392B9AB4FD2A9C823D156D7BA0055D101A0F245CA0A74E7B08F`，wgm SHA256 `2A6E2EFD59639179BE4B4CD2728990CC47374EB7E1FED5DDA8E6F02A0B9E3C4B`。

**遗留.** ③ 手指为刚体；④ 尾/裙动态穿模定量；⑤ 发布侧收尾；⑥ Toon 描边待拍板；⑧ 手部 UV 恒定色；⑭ 鞋尖小舌（用户已回「就行」）；⑱ 肩荷叶未挂碰撞体（模型仅 idle/walk，无 Wave 可验）；⑳ 后腰垂带摆动很小。新增：㉑ 复用后仅剩 4 条零权重死链（spring 9/10/12/13，CoatSkirtFront_02 与 Side_02 L/R）；㉒ 袖口 spring 未挂 colliderGroups，举手/弯肘时袖口环与手臂球体无碰撞约束，待有手势 clip 时复核；㉓ 袖口 s>0.45 区段中→梢只给两影响，外环硬边处可能出现轻微折线（35 放大可见环缘略直），可改平滑曲线。
"""
s = io.open(p, encoding="utf-8").read()
if "## 216. v202" not in s:
    s = s.rstrip("\n") + "\n\n" + sec
    io.open(p, "w", encoding="utf-8", newline="\n").write(s)
    print("appended, lines", s.count("\n")+1)
else:
    print("already present")