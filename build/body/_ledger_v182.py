import io
p = r"F:\WhaleGirlPet\docs\b1-v22-audit-20261216\README.md"
sec = r"""## 196. v182 cuff — 白袖口 + 金线（对照立绘补袖端，+720 tri）（2026-12-19）

**起点（读 v181 vrm 实测）.** 对照立绘 `ref_adult_small.png`：袖端是白色宽袖口带金边；v181 模型袖端只是 mesh6 p0 里一整块藏青钟形袖（|x|>0.43 共 120v 全为 palette cell0 (11,18,36) 藏青，joint 49 仅 6v / joint 50 114v），前臂（mesh0 p0 前臂环 x 0.4245/0.4432/0.4622/0.4792，中心 y1.3954/z−0.0278）从袖口顶伸出是光皮肤。

**本版改动（`build/body/_patch_v182_cuff.py`）.**
1. 只改 mesh6 p0（MaidOutfitMesh / MaidPalette 材质 index 6 / doubleSided）：末尾追加 2×200 v、2×360 tri。
2. 白袖口：沿前臂 x 0.434..0.466 套 10 环 × 20 列椭圆壳，中心 (y 1.3954, z −0.0278)，截面按上述前臂实测锥度（半高 23.3/20.8/18.3/16.7 mm，半宽 28.2/26.5/24.7/23.4 mm）线性插值；外套厚 4.5 mm、金线 5.2 mm，首末环各收 1.5 mm / 0.5 mm 埋进皮肤；环序 x=0.4340/0.4370/0.4430/0.4460/0.4475/0.4525/0.4540/0.4600/0.4630/0.4660。
3. UV：白 = cell11 (232,240,255) u=0.71875（邻 cell10/12 为蓝族，低 mip 向蓝灰混不发脏）；金线（x 0.4475..0.4525 两环）= cell2 (221,181,77) u=0.15625（邻 cell1/3 白，混色为浅金）；v=0.5。
4. 权重：x>0 → 100% joint 50 `LeftForeArm`；x<0 镜像（x 取反、nx 取反、三角反绕序）→ 100% joint 69 `RightForeArm`；法向按三角累加平滑并验证 100% 朝外（绕序判据：径向 (0, y−1.3954, z+0.0278) 点乘面法向）。
5. 三角 114091 → **114811（+720）**；网格/材质/关节/弹簧数不变。

**验收.** lint `meshes=15 prims=31 tris=114811 joints=188 morphs=95 | OK`；cook `114811 triangles, 188 joints, 570 morph targets`，36/36 springs mapped，3 spheres，25 个 `.texN.msz`。十六机位抓帧 `v182_{0,35,90,180,legs,legSide,walk_35,zBack,zF,z35,zSide,zSideR,z35…}.png` + `v182_four_views.png`；差分 vs v181：**只有手臂行有差** — 0 284 / 35 165 / 90 175 / 180 265 / walk_35 220 像素（全部落在 rows 225..249），其余 legs/legSide/sh0/sh35/sh90/sh270/zF/z35/zSide/zSideR/zBack 11 机位全 0 → 改动只作用于双腕袖口。UDP 48099：happy / surprised / sad / neutral 全收（`v182_udp.log`）。性能（Win32_Processor.LoadPercentage 实测 63–97%，机噪大）：idle 40.75 / 33.95 / 34.73 fps，walk 40.34 / 48.81 fps，p50 1.92–6.56 ms，p95 3.26–14.00 ms，p99 6.97–25.67 ms，hitch 1，rss 173.2–193.3 MB。

**尝试/排错记录.** ① 先想改既有袖口几何（把 x>0.44 那 26v 镶白）——实测那团 x 0.44..0.474 / y 1.255..1.301 / z 0.10..0.13 是袖子的下垂钟形袖腹，不在前臂轴上，改它不会落在腕口；② 改为新建外套环；③ 首版脚本拿关节名 `L_ForeArm` 断言失败（实为 `LeftForeArm`/`RightForeArm`）；④ 法向自检时把三角级 out 数组误与顶点级 NV 相乘（形状 360 vs 200）→ 改按顶点算 outV；弃用方案：白用 cell1（夹在藏青 cell0 与金 cell2 之间，低 mip 易发灰）。

**遗留.** ① 袖口是「贴前臂的窄白环」，立绘是「宽白翻边」，形态只是近似；② 袖子钟形袖腹仍为藏青无纹；③ 手为连指手套无分指（旧指骨 52..66/71..85 空挂）；④ 尾/裙动态穿模定量；⑤ 发布侧收尾（未签名安装包 SHA256 说明、B 类署名素材不入公开仓）；⑥ Toon 接壳定发布风格；⑦ 鞋底仍是外扩斜裙；⑧ 手部新顶点 UV 恒定色；⑨ m3 Face 6 prim 未压；⑩ PNG 贴图 6.9MB 未重编码；⑪ 领口金环 vs 立绘藏青蝴蝶结对照仍是差异项（未动）。

**入库.** 27 文件（vrm/wgm + tex0..24.msz），manifest 2978 → 3005，asset_guard 扫描 3003 文件 OK；vrm 15,218,724 B SHA256 `B26239441B668983F5ED83D96C81518B24E683634F7435295DD5A085C8BE465B`，wgm 3,622,989 B SHA256 `1B2A63358F35BF3681B0A7322AA6F75E60EFA47E4705A4ACB0FE908C51551964`。
"""
s = io.open(p, encoding="utf-8").read()
if "## 196. v182" not in s:
    s = s.rstrip("\n") + "\n\n" + sec
    io.open(p, "w", encoding="utf-8", newline="\n").write(s)
    print("appended, lines", s.count("\n")+1)
else:
    print("already present")
