import io
p = r"F:\WhaleGirlPet\docs\b1-v22-audit-20261216\README.md"
sec = r"""## 217. v203 cuffsmooth — 袖口权重改 smoothstep + 后腰垂带调软（差分 206 px）（2026-12-19）

**起点.** 台账 216 遗留㉓「袖口权重两段线性、外环硬边处轻微折线」+ 遗留⑳「后腰垂带摆动很小」。

**改动（`build/body/_patch_v203_cuffsmooth.py`，读 v202）.**
- 袖口 1408v（6 comp）权重：两段线性 → `smoothstep(t)=3t²−2t³`（s≤0.45 段 t=s/0.45，s>0.45 段 t=(s−0.45)/0.55），槽位 155–157 / 175–177 不变。
- spring 3/6（BowTail）stiffness 0.4 → **0.22**、dragForce 0.25 → **0.20**、gravityPower 0。
- 不碰顶点/面数/UV/材质/骨骼/节点/IBM；数量全不变（15/31/119661/188/95/36/551/398，BIN 12,628,320 B）；vrm 12,815,544 B、wgm 3,764,001 B 字节数与 v202 相同（仅权重与 spring 浮点值变，JSON 等长）。

**验收.** lint `meshes=15 prims=31 tris=119661 joints=188 morphs=95 | OK`；cook `119661 triangles, 188 joints, 570 morph targets`，`Springs mapped: 36/36 chains (noRoot=0, noSelf=0)`、31 prim/30 batches。`v203_*.png` 16 机位 + `v203_four_views.png`；差分 vs v202：0 56 / 35 26 / 90 18 / 180 69（y224–301，含双腕与后腰垂带）/ walk_35 37，合计 **206 px**，其余 11 机位 0。观感：`dbg_cuffsmooth_cmp_35R.png`（左 v202 / 右 v203）腕部环缘更圆顺；`dbg_cuffsmooth_cmp_back.png` 右垂带略内摆、与左垂带错开一点。UDP 48120 四情绪全收（`v203_udp.log`）。性能（LoadPercentage 91/69/48/87/57%）：idle 58.35 / 60.47 / 60.31 fps，walk 58.93 / 66.66 fps，p50 1.58–2.03 ms，p95 3.48–5.01 ms，p99 4.24–6.47 ms，hitch 1，rss 194.6–198.6 MB。

**入库.** 27 文件，manifest 3545 → 3572；vrm SHA256 `57D7DF7B7915AFAAE84AF0B40094F3940AFDD53AA8DBBE8C638A8B07F57F103B`，wgm SHA256 `FCC76C3111103125172E74CB3D90C446379EB6669C7C75A241E16259F6B0AC06`。

**遗留.** ③ 手指为刚体；④ 尾/裙动态穿模定量；⑤ 发布侧收尾；⑥ Toon 描边待拍板；⑧ 手部 UV 恒定色；⑭ 鞋尖小舌（用户已回「就行」）；⑱ 肩荷叶未挂碰撞体（模型仅 idle/walk，无 Wave 可验）；㉑ 剩 4 条零权重死链（spring 9/10/12/13）；㉒ 袖口 spring 未挂 colliderGroups，待手势 clip 复核；㉓ 已由 v203 闭环；⑳ 已由 v203 部分缓解（垂带从 2px→180 视角可见错开，但 idle 下位移仍小，属正常）。新增：㉔ 垂带 stiffness 0.22 下若遇强加速（拖拽/跳跃）需观测是否摆幅过大。
"""
s = io.open(p, encoding="utf-8").read()
if "## 217. v203" not in s:
    s = s.rstrip("\n") + "\n\n" + sec
    io.open(p, "w", encoding="utf-8", newline="\n").write(s)
    print("appended, lines", s.count("\n")+1)
else:
    print("already present")