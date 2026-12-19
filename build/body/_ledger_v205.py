import io
p = r"F:\WhaleGirlPet\docs\b1-v22-audit-20261216\README.md"
sec = r"""## 219. v205 ribbonspring — 领口蝴蝶结飘带接 SpringBone（死链 2→0，36/36 全活，差分 431 px）（2026-12-19）

**起点.** 台账 218 遗留㉖「剩余 2 条零权重死链 spring 9 `[141,140,139]` / spring 12 `[174,173,172]`（CoatSkirtFront_02 L/R，各 3 节）」。

**选型.** 剩余 3 节短链只够挂 ~10cm 的垂件：v204 拍完 16 个 prim 后筛到 m10 p0 领口蝴蝶结飘带（`chest` 近景可见）——藏青带 comp 101/174（20v，uv u0.781）+ 金边尾 comp 26/99（12v，uv u0.156），各侧 32v，y1.323..1.417、z0.128..0.201，原 100% UpperChest(slot3)。围裙面板 m6 p1 因已有 6 类权重（Hips/Spine/Chest/UpperChest + 裙 spring 92/105）再叠链会超 4 影响，放弃；手部/鞋已定稿不动。

**改动（`build/body/_patch_v205_ribbonspring.py`，读 v204）.**
- spring 9 `[141,140,139]` 左、spring 12 `[174,173,172]` 右：根从 LowerLeg(148/181) 改挂 **UpperChest(114)**，改名 `J_Sec_L/R_CollarRibbon_01..03`，局部旋转归零；链世界点 (±0.022,1.417,0.128)→(±0.031,1.374,0.158)→(±0.042,1.324,0.192)；6 关节 IBM 同步。
- 权重：`s=clamp((1.417−y)/0.093)`；原 UpperChest 权重 ×(1−s)，s 按 [0,1/3,2/3,1] 线性分给 3 节链；每侧 32v 中 30v 改动（顶部 2v s=0 不动）。
- spring name `CollarRibbon`，stiffness 0.55 / dragForce 0.3 / gravityPower 0。不碰顶点/面数/UV/材质/骨骼数(188)/节点数/spring 数(36)。

**验收.** lint `meshes=15 prims=31 tris=119661 joints=188 morphs=95 | OK`；cook `119661 triangles, 188 joints, 570 morph targets`，`Springs mapped: 36/36 chains (noRoot=0,noSelf=0)`、31 prim/30 batches。差分 vs v204：0 78（x191–222 y149–176）/ 35 128（x159–186 y149–178）/ 90 101 / walk_35 124（x162–190 y155–182），合计 **431 px**，其余 12 机位 0，全部落在领口飘带区。观感 `dbg_v205_collar_cmp.png`（左 v204 / 右 v205，领口近景 2×）：飘带沿胸前微摆、金边尾完整、无撕裂。**权重普查：全模型 36 条 spring 总权重均 >0.5，死链 0**（spring 9/12 各 27.06，spring 10/13 各 67.30 / 66.17）。UDP 48122 四情绪全收。性能（LoadPercentage 81/73/68/62/71%）：idle 45.21 / 50.80 / 55.39 fps，walk 54.88 / 49.39 fps，p50 2.25–4.21 ms，p95 4.82–10.40 ms，p99 6.17–12.65 ms，hitch 1，rss 194.7–199.3 MB（负载 68–81%，介于 v203/v204 之间）。

**入库.** 27 文件，manifest 3599 → 3626；vrm SHA256 `A98053166863454E1C1E7B760932A48EBD79E71999AE7BA600EC36593C9182E1`，wgm SHA256 `CA7B98636F81CF79153E51B326875A01BF0C55A2E24F3E05F694AC74A638B00B`。

**遗留.** ③ 手指为刚体；④ 尾/裙动态穿模定量；⑤ 发布侧收尾；⑥ Toon 描边待拍板；⑧ 手部 UV 恒定色（同皮肤带，色差 <0.015）；⑭ 鞋尖小舌（用户已回「就行」）；⑱ 肩荷叶未挂碰撞体（仅 idle/walk 无手势 clip）；㉒ 袖口 spring 不挂 colliderGroups（链心在前臂 collider 半径内，挂上会把袖口推离 3cm，已定论）；㉔ 垂带 stiffness 0.22 强加速摆幅未做拖拽实测；㉕ 袖腹链未挂 colliderGroups；㉖ 已由 v205 闭环（死链清零）。新增：㉘ 飘带链未挂 colliderGroups（贴在胸兜表面，idle/walk 无穿插目视）；㉙ 死链清零后若要再加物理附件只能新增 spring/joint（需破 36/188 硬约束，未获授权不动）。
"""
s = io.open(p, encoding="utf-8").read()
if "## 219. v205" not in s:
    s = s.rstrip("\n") + "\n\n" + sec
    io.open(p, "w", encoding="utf-8", newline="\n").write(s)
    print("appended, lines", s.count("\n")+1)
else:
    print("already present")