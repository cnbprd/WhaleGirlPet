import io
p = r"F:\WhaleGirlPet\docs\b1-v22-audit-20261216\README.md"
sec = r"""## 198. v184 shoulder — 肩部白色荷叶边（先弃 armhole flounce，改铺肩顶，+300 tri）（2026-12-19）

**起点（读 v183 vrm 实测）.** 立绘 `ref_ear_crop2x.png` 肩上（领侧到肩头）有一圈白色纵向细褶荷叶边。v183 肩顶为纯藏青（m6 p0 里 J3 肩帽 y_max 台面 ≈1.432，z∈[−0.04,+0.07]，前坡 z>0.07 与前/后坡斜率 ≈1.45；J49 袖筒从 x≈0.12 起在 y≈1.33 轴线下方）。

**方案一（弃）：绕上臂 armhole flounce** — 以实测袖筒轴线 yc(x)=1.331−0.69(x−0.13)、z=0.0047、r(x)=0.046−0.05(x−0.13) 做 5 环×48 列（x 0.145..0.198，mult 0.94→1.78，12 褶）挂 joint 49。抓帧后与 v183 差分：**正面 0 px、背面 0 px、侧面 90° 仅 360 px**（rows 176..212）——该位置在收臂后的造型里被躯干挡死，弃并删除该版脚本/模型文件。

**方案二（定稿，`build/body/_patch_v184_shoulder.py`，读 v183）.** 在 m6 p0 追加 4 行 × 26 列网格铺在 J3 肩帽顶上（每侧 104v / 150tri，两侧 208v / 300tri）：
1. x 行 = 0.060 / 0.095 / 0.130 / 0.166；z 列 −0.075..+0.105 等距 26 列；
2. y = ys(x,z) + 0.002 + amp_i·pleat(z)，ys 按实测肩顶包络（台面 y 1.432，前坡 z>0.07 与后坡 z<−0.04 斜率 1.45）；amp = 0 / 0.005 / 0.013 / 0.024；
3. pleat(z) = 0.5+0.5·cos(2π(z+0.075)/0.024)（≈5 个波）；外行 x 随褶 +0.004·pleat，外两行 z 端随褶 ±0.004（扇形缘）；
4. UV cell3 (250,248,241) u=0.21875；权重 100% joint 3 UpperChest（与肩帽同骨，随胸不随臂）；法向朝上（面法向 y>0 判据 1.000）。
5. 三角 115195 → **115495（+300）**；m6 p0 14744→14952v；网格 15 / prim 31 / 材质 8 / 关节 188 / 弹簧 36 不变。

**验收.** lint `meshes=15 prims=31 tris=115495 joints=188 morphs=95 | OK`；cook `115495 triangles, 188 joints, 570 morph targets`，36/36 springs。十六机位抓帧 `v184_*.png` + `v184_four_views.png`；近景 `v184_dbg_upper.png` / `v184_dbg_sh.png`（不入库）。差分 vs v183：**只有肩部行 rows 131..167 有差** — 0 821 / 35 876 / 90 348 / walk_35 841 像素；180 背面（被头发盖住）与 legs/legSide/sh0/sh35/sh90/sh270/zF/z35/zSide/zSideR/zBack 11 机位全 0。观感：两肩在蝴蝶结两侧出现白色波浪缘荷叶边，与立绘位置一致。UDP 48101：happy / surprised / sad / neutral 全收（`v184_udp.log`）。性能（Win32_Processor.LoadPercentage 实测 85–100%，机噪大）：idle 44.34 / 33.88 / 48.27 fps，walk 39.16 / 49.39 fps，p50 1.86–2.56 ms，p95 5.63–9.26 ms，p99 6.48–14.61 ms，hitch 1，rss 173.9–193.2 MB。

**尝试/排错记录.** ① 方案一首版 amp 全部为 0（纯圆环）→ 再改前后加褶都无意义，因前视 0 px 直接弃；② 方案二首版 amp 0/0.004/0.009/0.015 → 正面看像「白纸片/肩章」（褶起伏不够、前后缘为直线），改 amp 0/0.005/0.013/0.024 + 外两行 z 端 ±4 mm 扇形缘后呈波浪边；③ 面法向首版即 1.000（参数化方向天然朝上，无需翻面）。未做：荷叶边无独立骨/物理（随胸刚性）；边缘无厚度（doubleSided 片）。

**遗留.** ① 肩荷叶边为无厚度片、无物理；② 蝴蝶结金边偏粗；③ 袖口是窄白环非宽翻边；④ 钟形袖腹纯藏青；⑤ 手为连指手套无分指（旧指骨 52..66/71..85 空挂）；⑥ 尾/裙动态穿模定量；⑦ 发布侧收尾（未签名包 SHA256 说明、B 类署名素材不入公开仓）；⑧ Toon 接壳定发布风格；⑨ 鞋底仍是外扩斜裙；⑩ 手部新顶点 UV 恒定色；⑪ m3 Face 6 prim 未压；⑫ PNG 贴图 6.9MB 未重编码。

**入库.** 27 文件（vrm/wgm + tex0..24.msz），manifest 3032 → 3059，asset_guard 扫描 3057 文件 OK；vrm 17,102,612 B SHA256 `B92A6307A625873C303DBDB4BF23FD5F519603587A9054D2D128D3D4E71477F9`，wgm 3,643,897 B SHA256 `AC87774877257B1E3F6A967BAD9F47996B145D2A6E0F4139077EA09630825BB0`。
"""
s = io.open(p, encoding="utf-8").read()
if "## 198. v184" not in s:
    s = s.rstrip("\n") + "\n\n" + sec
    io.open(p, "w", encoding="utf-8", newline="\n").write(s)
    print("appended, lines", s.count("\n")+1)
else:
    print("already present")
