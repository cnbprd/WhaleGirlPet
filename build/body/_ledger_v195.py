import io
p = r"F:\WhaleGirlPet\docs\b1-v22-audit-20261216\README.md"
sec = r"""## 209. v195 hemskin — 围裙下摆白带 p7 接裙摆骨：p1+p7 双层联合平滑权重场（0 顶点增减，119341 tris 不变）（2026-12-19）

**起点.** 台账 208 遗留⑫「围裙 p7 结随根骨（joint 0）不动」：m6 p7 围裙下摆白带 1308v/1690tri 全 joint 0，walk 时裙摆摆动而白带静止。

**改动（`build/body/_patch_v195_hemskin.py`，读 v194）.** 只改 m6 p1 / p7 的 JOINTS_0 + WEIGHTS_0 accessor，位置/拓扑/数量不变。
- 节点 = p1 下摆区（y<0.90，358v）+ p7（1308v）= 1666；边 = 各自网格边 + p7 每个顶点↔最近 2 个 p1 顶点的跨层边。
- 初值：p1 用原权重；p7 拷最近 p1 顶点权重。联合 Laplacian 平滑 15 轮（0.5 自 + 0.5 邻均，每轮归一）→ 两层收敛到同一平滑场。
- 剪枝 top4（<0.02 清零）归一；p7 主骨分布：105（右前裙）412 / 92（左前裙）422 / root 474；p1 下摆区 358 行同步改写（root 均权 p1hem 0.439 / p7 0.324）。
- 写回：p7 全量 + p1 全量（仅下摆区行变化）。

**排错（5 轮方案迭代）.** ① 以 p0 裙身+p1 最近 4 顶点逆距离迁移 → root 均值 0.74 过重；② 仅 p1 最近邻直拷（K=1）→ 荷叶齿间最近邻跳变，权重不连续；③ 高斯核 σ=0.030 平均 p1 → 仍相对滑动；④ p1 开放边界顶点直拷 → p7 到边界平均距 115mm（p1 下摆并非开放边，语义错位）；⑤ 振幅试点：p7 = F·边界权重 + (1−F)·root，walk 近景暗像素 F=0/0.6/0.8/1.0 → 263/301/368/420 线性随振幅 → 证明是 p1/p7 权重场不一致而非权重给错 → 终版采用双层联合平滑把两层拉到同一场。

**验收.** lint `meshes=15 prims=31 tris=119341 joints=188 morphs=95 | OK`；cook `119341 triangles, 188 joints, 570 morph targets`，36/36 springs，31 prim/30 batches。十六机位 `v195_*.png` + `v195_four_views.png`；**差分 vs v194：0° 1040（rows303..357 cols157..269）/ 35° 978 / 90° 426 / 180° 0 / legs 720（rows0..32）/ legSide 0 / sh0..zBack 全 0 / walk_35 950；TOTAL 4114**，全部落在围裙下摆带。`dbg_hemskin_zoom.png`（左 v194 / 右 v195，walk 尾帧 0.95m 近景）：v195 白带随裙摆左右摆，v194 静止。**残留**：该贴脸近景下荷叶齿缝露出藏青底裙像素 263→427（取样颜色均为 (11,18,36)=palette cell0 藏青，非透明背景），判为百褶开合观感；标准 16 机位差分仅落在下摆带，未在常规取景可见。UDP 48112 happy / surprised / sad / neutral 全收（`v195_udp.log`）。性能（LoadPercentage 实测 100% 满载、噪声大）：idle 33.76 / 34.30 / 50.89 fps，walk 23.82 / 35.08 fps，p50 2.04–4.76 ms，p95 2.77–16.39 ms，p99 7.56–96.09 ms，hitch 1–2，rss 169.7–174.5 MB。

**入库.** 27 文件（vrm/wgm + tex0..24.msz），manifest 3329 → 3356；vrm 15,669,532 B SHA256 `E014B531801E55968B2724F420DAC3B9812CD6B675499558C6DF18CE4F3ABE82`，wgm 3,754,860 B SHA256 `AB0E11A088B7ABFC119517779C61BF673B41A0493AB7DD9D652263B792CCBFD4`。

**遗留.** ③ 手指为刚体；④ 尾/裙动态穿模定量；⑤ 发布侧收尾（未签名包 SHA256 说明、B 类署名素材不入公开仓）；⑥ Toon 发布风格是否加描边待用户拍板；⑧ 手部 UV 恒定色；⑨ m3 Face 6 prim 属性未压；⑩ PNG 贴图 6.9MB 未重编码；⑬ 肩荷叶边无物理；⑭ 鞋尖正前 7mm 端帽小舌（仅 zF 极端近景可见）；⑮ walk 贴脸近景荷叶齿缝少量露藏青（263→427 暗像素，标准机位不可见）。
"""
s = io.open(p, encoding="utf-8").read()
if "## 209. v195" not in s:
    s = s.rstrip("\n") + "\n\n" + sec
    io.open(p, "w", encoding="utf-8", newline="\n").write(s)
    print("appended, lines", s.count("\n")+1)
else:
    print("already present")