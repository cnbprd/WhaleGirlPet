import io
p = r"F:\WhaleGirlPet\docs\b1-v22-audit-20261216\README.md"
sec = r"""## 215. v201 bowspr — 后腰白蝴蝶结接 SpringBone（再复用 4 条零权重死链，结环 4 节×2 + 垂带 3 节×2，差分 858 px）（2026-12-19）

**起点.** 台账 214 遗留⑰「复用后仍剩 10 条零权重 CoatSkirt 死链可留给后续刚性附件挂物理」。另注：按 214 建议尝试 `--clip=Wave` 复核肩荷叶，但本模型 cook 仅产出 idle/walk 两个自带动画（`self animator ready: 188 joints, clips=idle/walk`），`--clip=Wave` 5 个时刻帧逐像素相同（差分 0），判定为不可用，⑱ 留待有 wave/手势数据的阶段再复核。

**实测（v200）.** 后腰白蝴蝶结 4 片为独立 comp、原 100% 绑 slot1 = J_Bip_C_Spine(node116)：结环 m6 p0 comp15856(+x)/15857(−x) 各 144v（uv 0.0942，x 0.0055..0.1665 / 镜像，y 1.0065..1.0855，z −0.201..−0.171）；垂带 comp6991(+x)/6989(−x) 各 35v（y 0.909..1.030，z −0.211..−0.185）。

**改动（`build/body/_patch_v201_bowspr.py`，读 v200）.** 复用 4 条死链，36 springs / 188 joints 不变：
- spring 4 `[135,134,133,132]` → 左结环（4 节）、spring 7 `[168,167,166,165]` → 右结环（4 节）；spring 3 `[131,130,129]` → 左垂带（3 节）、spring 6 `[164,163,162]` → 右垂带（3 节）。4 个根节点从 LowerLeg(148/181) 改挂 Spine(116)，改名 `J_Sec_L/R_BowLoop_01..04` / `J_Sec_L/R_BowTail_01..03`，局部旋转归零。
- 链世界点：结环 (±0.012,1.046,−0.186)→(±0.052,1.043,−0.186)→(±0.104,1.047,−0.186)→(±0.158,1.052,−0.186)；垂带 (±0.004,1.022,−0.188)→(±0.026,0.974,−0.200)→(±0.050,0.914,−0.207)。
- 14 个关节 `IBM = inv(W_new)`（吸取 v200 教训，本次一次写入）。
- m6 p0：结环 288v 按 `s=|x|/0.1665` 四锚点 (0/0.33/0.64/1.0) 分段权重；垂带 70v 按 `s=(1.025−y)/0.120` 三锚点 (0/0.45/1.0)；原 slot1 → 链 slots（151–154 / 171–174 / 148–150 / 168–170）。
- spring 4/7 name `BowLoop`、3/6 name `BowTail`；stiffness 0.4 / dragForce 0.25 / gravityPower 0；center 184 不变，无 colliderGroups。
- 数量：15 mesh / 31 prim / 119661 tris / 188 joints / 95 morph / 36 springs / 551 acc / 398 bv / BIN 12,628,320 B 全不变；vrm 12,817,708 → **12,816,232 B**（−1,476）；wgm 3,764,221 → **3,763,955 B**（−266）。

**验收.** lint `meshes=15 prims=31 tris=119661 joints=188 morphs=95 | OK`；cook `119661 triangles, 188 joints, 570 morph targets`，`Springs mapped: 36/36 chains (noRoot=0, noSelf=0)`、31 prim/30 batches。`v201_*.png` 16 机位 + `v201_four_views.png`；差分 vs v200：180 766（bbox x158–261 y245–302，后腰白蝴蝶结）/ 90 51 / 35 39 / walk_35 2，合计 **858 px**，其余 12 机位 0。观感：`dbg_bowspr_cmp_back.png`（左 v200 / 右 v201）结环外缘略垂、环口更松，后腰不再完全硬板；垂带变化极小。UDP 48118 happy / surprised / sad / neutral 全收（`v201_udp.log`）。性能（LoadPercentage 70/83/68/94/87%）：idle 43.48 / 53.42 / 40.96 fps，walk 45.67 / 64.94 fps，p50 1.57–2.29 ms，p95 2.71–5.50 ms，p99 5.42–8.77 ms，hitch 1，rss 194.6–198.7 MB。

**入库.** 27 文件（vrm/wgm + tex0..24.msz），manifest 3491 → 3518；vrm SHA256 `DA6E84271E2557F331ED24A2D5FBDC8421B7B5124AD5BD3F627E1BF279BAB95E`，wgm SHA256 `69C076B3380E5734ECE9260FB25B7CC43D41E81D24904EE0633C7DD2E3D248B0`。

**遗留.** ③ 手指为刚体；④ 尾/裙动态穿模定量；⑤ 发布侧收尾；⑥ Toon 描边待拍板；⑧ 手部 UV 恒定色；⑭ 鞋尖小舌（用户已回「就行」）；⑱ 肩荷叶未挂碰撞体，`--clip=Wave` 复核不可用（模型只有 idle/walk），待有手势 clip 再验。新增：⑲ 复用后还剩 6 条零权重死链（spring 8,9,10,11,12,13；已用 2,5,3,4,6,7）可继续挂物理；⑳ 后腰垂带 35v×2 在 idle 下位移极小（仅 2px@walk_35），若想让垂带更明显摆动可单独降 stiffness 或加 gravityPower 0.05，需复验静止姿态不跑偏。
"""
s = io.open(p, encoding="utf-8").read()
if "## 215. v201" not in s:
    s = s.rstrip("\n") + "\n\n" + sec
    io.open(p, "w", encoding="utf-8", newline="\n").write(s)
    print("appended, lines", s.count("\n")+1)
else:
    print("already present")