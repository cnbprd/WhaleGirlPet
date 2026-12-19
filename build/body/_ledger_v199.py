import io
p = r"F:\WhaleGirlPet\docs\b1-v22-audit-20261216\README.md"
sec = r"""## 213. v199 hemslot — 围裙褶边齿缝加白色衬带（p7 +205v/+320tri，齿缝暗像素 walk 131→1 / idle 196→0，16 机位差分 1012 px）（2026-12-19）

**起点.** 台账 212 遗留⑮「walk 贴脸近景荷叶齿缝少量露藏青（263→427 暗像素，标准机位不可见）」。

**实测（v198）.** apron 近景机位 `0,0.86,0.95 → 0,0.80,0.18`：褶边 p7 前弧 comp（483v，y0.745..0.791）顶环 r 0.272–0.285（绕中心 z=0.02），比围裙面板 p1 外表面（y0.791 处 r≈0.257–0.262）外悬 14.5–26.5 mm；从斜俯视角可透过褶裥齿缝看到后方藏青底 p0 comp369（navy，r≈0.25）与金饰 p0 comp82（gold，r≈0.25），形成 4 个深色三角缺口（walk 131 px / idle 196 px，色 (10,16,33) 即 palette cell0 藏青）。

**改动（`build/body/_patch_v199_hemslot.py`，读 v198）.** 只动 m6 p7：
- 追加「白色衬带」：41 列（θ −37.0°..+37.4°，绕 (0, 0.02)）× 5 行（y 0.780 / 0.760 / 0.740 / 0.720 / 0.700）= **205v / 320 tri**，半径 = 褶边顶环逐列去重均值 r_rim(θ)+4.5 mm；uv cell1 (0.09375,0.5) 与褶边同白；法向径向朝前外；JOINTS_0/WEIGHTS_0 逐列拷自最近 rim 顶点（权重和 1.000）。
- 5 个属性 accessor（旧 1308 + 新 205 = **1513v**）+ indices accessor（旧 1690 + 新 320 = **2010 tri**）全量重写，旧 accessor 留原地；不碰原顶点/权重/材质/骨骼/spring。
- 数量：总 tris 119341 → **119661**（+320）；vrm 12,726,704 → **12,818,384 B**（+91,680）；wgm 3,754,860 → **3,764,160 B**（+9,300）。

**排错.** ① 先试「把 rim 161 顶点径向内缩 18.5–30.5 mm 藏进围裙后」（in-place 改 POSITION）→ 齿缝暗像素 131/196 完全不变，只改了围裙下缘轮廓约 106 px，弃；② 衬带首版 4 行 y0.770..0.745 → dark walk 131→101 / idle 196→121 未清完：斜俯视射线到达 r=0.288 柱面时已降到 y≈0.70–0.74，延到 y0.700 后 walk→1 / idle→0；③ 首次追加把属性 accessor 只装 164 新顶点（lint 报 `index max 1471 >= verts 164`），改全量重写后通过。

**验收.** lint `meshes=15 prims=31 tris=119661 joints=188 morphs=95 | OK`；cook `119661 triangles, 188 joints, 570 morph targets`，36/36 springs，31 prim/30 batches。`v199_*.png` 16 机位 + `v199_four_views.png` + `v199_apron_walk.png` / `v199_apron_idle.png`；差分 vs v198：legs 736（仰视可见衬带由内挡住原齿缝暗区）/ 35 93 / walk_35 79 / 0 73 / 90 31，合计 **1012 px**，其余 11 机位 0，变化全在围裙下摆缝线区。观感：`dbg_hemslot_apron_walk_cmp.png`（上 v198 / 下 v199）三角缺口消失，褶顶读成柔和白色褶峰。UDP 48116 happy / surprised / sad / neutral 全收（`v199_udp.log`）。性能（LoadPercentage 60/71/48/71/59%）：idle 61.27 / 61.53 / 65.96 fps，walk 64.30 / 64.50 fps，p50 1.32–1.92 ms，p95 2.52–5.30 ms，p99 4.44–7.98 ms，hitch 1，rss 173.9–194.8 MB。

**入库.** 27 文件（vrm/wgm + tex0..24.msz），manifest 3437 → 3464；vrm SHA256 `F16532B7F26B0AA3521FA57181EA60B51DFFB282645D149C29FB92F0FF671A5D`，wgm SHA256 `EF8AF1E34BF7F94F1D70983ADD724DC5EE1DFB326166AD809844BA125B359C94`。

**遗留.** ③ 手指为刚体；④ 尾/裙动态穿模定量；⑤ 发布侧收尾（未签名包 SHA256 说明、B 类署名素材不入公开仓）；⑥ Toon 发布风格是否加描边待用户拍板；⑧ 手部 UV 恒定色；⑬ 肩荷叶边无物理；⑭ 鞋尖端帽小舌收窄后极端近景仍留细立边（需改端帽结构）。⑮ 已由 v199 闭环（遗留项取消）。新增：⑯ p7 衬带随 p7 现有裙骨权重场（与下摆白带同权，walk 同步摆动），仰视机位 legs 可透过镂空看到衬带内侧面（浅灰、无纹理，属正常遮挡）。
"""
s = io.open(p, encoding="utf-8").read()
if "## 213. v199" not in s:
    s = s.rstrip("\n") + "\n\n" + sec
    io.open(p, "w", encoding="utf-8", newline="\n").write(s)
    print("appended, lines", s.count("\n")+1)
else:
    print("already present")