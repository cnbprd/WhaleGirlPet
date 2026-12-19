import io
p = r"F:\WhaleGirlPet\docs\b1-v22-audit-20261216\README.md"
sec = r"""## 232. 资产 v218 — 双手四指 rest 自然微卷（relaxedhands，v215 基线 + 24 指骨预旋 6°/20°/14°）（2026-12-19）

**目的.** v215/v216 证明指骨与权重可被 IK 驱动，但产品壳 idle/walk 不调用手指手势，桌宠默认仍是直指纸片手。v217 扫出自然微卷档 d≈0.95（累计约 40°）等参考值后，本轮直接把这一微卷烘进资产 rest 姿态：不改权重、不改 IBM，只旋 24 根指骨的局部 rotation，让任何加载 v218 的壳（无需改私有仓）默认呈现放松手型。

**脚本.** `build/body/_patch_v218_relaxedhands.py`（读 v215 VRM → 写 v218 VRM）。
- 对象：L/R × Index/Middle/Ring/Little 共 8 链 24 根指骨（L slots 52–63，R slots 71–82）；拇指 6 根仍零权重不动。
- 弯曲方向：世界 `v=(0,−0.90,+0.435)`（掌心向下偏前）；旋转轴 `a_w = normalize(x_dir × v)`，L `x_dir=+x`、R `x_dir=−x`（左右镜像）。
- 角度：骨1 6° / 骨2 20° / 骨3 14°，累计 40°；节点局部旋转按 `R_local' = R_parent^T · Rot(a_w, θ) · R_parent · R_local`，按 1→2→3 顺序用已更新的父世界矩阵计算。
- 不变：节点 translation、24+166 个 IBM、568v 权重、全部顶点/面/UV/材质/节点数/188 joints/36 springs/570 morph；`JOINTS_0/WEIGHTS_0` 不动。

**蒙皮核算（脚本打印）.** 全模型 3938v 中仅 568 个指管顶点移动（8×71=568，其余 3370v 位移 0），最大位移 29.6 mm：
| 指 | 顶点 | 最大位移 | 指尖 7 点均值 Δ (mm) |
|---|---|---|---|
| L Index | 71 | 26.9 mm | (−10.5, −22.3, +10.8) |
| L Middle | 71 | 29.6 mm | (−10.8, −24.8, +12.0) |
| L Ring | 71 | 28.0 mm | (−9.4, −23.7, +11.5) |
| L Little | 71 | 24.2 mm | (−7.7, −20.6, +10.0) |
R 各指 x 取镜像（+10.5 / +10.8 / +9.4 / +7.7），y/z 同左。

**验收（资产版发布链）.**
- lint：`meshes=15 prims=31 tris=119661 joints=188 morphs=95 | OK`；cook：`119661 triangles, 188 joints, 570 morph targets`、`Springs mapped: 36/36 (noRoot=0,noSelf=0)`、`31 primitives / 30 batches`；产物 27 文件（vrm+wgm+tex0..24）。
- 16 机位差分 vs v215：`0` 253 px、`35` 311 px、`90` 269 px、`180` 100 px、`walk_35` 327 px（TOTAL 1260），包围盒全部落在全机身手指带（如 `0` 机位 y261–281、`walk_35` y243–261）；`legs/legSide/sh0/sh35/sh90/sh270/zF/z35/zSide/zSideR/zBack` 全 0。
- 近景：`v218_handL_cmp.png`（左 v215 直指 / 右 v218 微卷，fovY 22° 同机位）diff>30 10694 px，目视四指成自然弧、指管连续无撕裂/断口；`v218_hands_band_cmp.png` 为 `0` 机位双手带 3× 放大对比（v215 伸直外张 → v218 略微内收下卷）。
- UDP 48124：happy 0.90 / surprised 0.90 / sad 0.80 / neutral 0.40 全部入账并抓帧 `v218_udp_*.png`。
- 性能 `v218_perf_*`：idle 66.62 / 70.86 / 67.58 fps（p50 1.61–1.86 ms，p95 2.56–4.15 ms，p99 3.60–5.67 ms）；walk 65.40 / 74.03 fps（p50 1.27–1.36 ms，p99 3.79–5.24 ms）；hitch 全 1；rss 194.7–198.7 MB。

**入库.** 27 文件 `whale_girl_b1_maid_v218_relaxedhands.{vrm,wgm,tex0..24.msz}`；manifest 3653→3680；vrm 12,814,212 B SHA256 `2F3FE070FAB3565FCDB1BC02634E3047694F306722DD803A108176B458E9D394`；wgm 3,763,915 B SHA256 `7EC74A39D68A6B02F6BB13DB4F63061E8BD33DC95D67934A9C8594DFAD38BEEF`；guard 扫描 3678 文件 / manifest 3680 条 OK。**当前资产基线 = v218**（v215 保留作直指对照）。

**结论与边界.** 默认手型从“直指纸片”变为自然放松微卷，资产侧即可生效，无需动私有仓；IK 仍可随时拉直或握拳（v216 链名/骨名不变）。这只是 rest 姿态，不是动画：idle/walk 下手指保持该微卷，不随呼吸摆动；若要张指/挥手/握拳切换仍待运行侧接入。

**遗留.** 运行侧手势/私有仓壳接入待拍板；拇指无指管未绑；⑤ 生产包/pre-release、⑥ 默认 Toon/描边、㉙ 破 36 springs/188 joints 硬约束仍等用户拍板。下一节号 233。
"""
s = io.open(p, encoding="utf-8").read()
if "## 232. 资产 v218" not in s:
    s = s.rstrip("\n") + "\n\n" + sec
    io.open(p, "w", encoding="utf-8", newline="\n").write(s)
    print("appended, lines", s.count("\n")+1)
else:
    print("already present")