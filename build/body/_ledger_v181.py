import io
p = r"F:\WhaleGirlPet\docs\b1-v22-audit-20261216\README.md"
sec = r"""## 195. v181 pack — 顶点压缩（去孤立+重复焊接）+ accessor/bufferView 垃圾回收（VRM 32.9MB → 14.3MB，像素级零变化）（2026-12-19）

**起点（读 v180 vrm 实测）.** 31 个 prim 中 25 个无 morph targets、6 个（m3 Face p0..p5）各带 95 targets；逐 prim 有大量未被索引引用的孤立顶点（m0 p0 1636 = v179 旧手 818/侧 + 其它、m4 p0 尾巴 114、m6 p5 鞋壳 254 等）与少量属性字节完全相同的重复顶点；且 v171..v180 每次 patch 都追加新 accessor 未回收旧数据：v180 文件 32,918,028 B 中 JSON 298,584 B、BIN 32,619,416 B（其中 images 25 张 PNG 6,934,649 B），bufferViews 1279、accessors 1243。

**本版改动（`build/body/_patch_v181_pack.py`）.**
1. 对 25 个无 targets 的 prim：① 只保留被 indices 引用的顶点（去孤立）；② 以 POSITION/NORMAL/TEXCOORD_0/JOINTS_0/WEIGHTS_0 的**逐字节**键（52B/顶点，无容差）把完全相同的顶点焊成一个；③ 重映射索引为新 uint16 accessor，5 个属性写新 accessor（POSITION 带 min/max）。m3 6 个带 95 targets 的 prim 整包跳过（未触碰）。
   逐 prim：m0 p0 5166→3530(孤 1636,焊 0)、m1 p0 62→61、m2 p0 62→61、m4 p0 619→505(孤 114)、m5 p0 27214→26961(孤 251,焊 2)、m6 p0 14444→14088(焊 356)、m6 p2 343→293(焊 50)、m6 p3 1762→1670(焊 92)、m6 p5 1492→1232(孤 254,焊 6)、m6 p6 63→50(焊 13)、m8 p0 46→45、m11 p0 202→198(焊 1)；合计 69098→**66317v（−2781）**；全模(含 Face 27000v) 70426v；**三角数不变 114091**。
2. GC：先从 meshes.primitives(attributes/indices/targets)+skins.inverseBindMatrices 求可达 accessor 并重映射 accessor id（1393→**529**），再只保留被引用/图片的 bufferView 重建 BIN（1279→**554** 个，bin 36,709,172→**14,103,984** B；25 张 PNG 6,934,649 B 原样保留）；JSON 298,584→196,160 B。
3. 产物体积：**VRM 32,918,028 → 14,300,172 B（−18,617,856 B，−56.5%）**；WGM 3,704,410 → **3,604,269 B**（−100,141）。

**验收.** lint `meshes=15 prims=31 tris=114091 joints=188 morphs=95 | OK`；cook `114091 triangles, 188 joints, 570 morph targets`。抓帧同 v180 十六机位（`v181_four_views.png`）：**十六机位与 v180 逐像素 |Δ|>30 的像素数全为 0**，通道和最大差 2–3（8bit 舍入级）→ 像素级零变化；不做观感补图。UDP 48098：happy / surprised / sad / neutral 全收（`v181_udp.log`）。性能（Win32_Processor.LoadPercentage 实测 73%）：idle 27.38 / 49.05 / 55.73 fps，walk 40.20 / 40.97 fps，p50 1.56–2.94ms，p95 3.86–23.22ms，p99 6.17–26.88ms，hitch 1，rss 173.4–192.5MB。

**尝试/排错记录.** ① 首版只追加新 accessor 不做 GC → 文件反涨到 37,029,332 B（旧 accessor 未回收），弃；② GC 首版把「所有 accessors」当根求 bufferView → 只回收了 view 未回收 accessor，BIN 仍 36,118,540 B，弃；③ 改为可达性求根（meshes+skins）并重映射 accessor id 后 BIN 14.1MB。注意：v181 之后的 patch 若以「未 GC 的旧版」为源不会受影响——新链以 v181 为源体量减半，追加 accessor 的增量不变。

**遗留.** ① 手为连指手套无分指（旧指骨 52..66/71..85 空挂）；② 尾/裙动态穿模定量；③ 发布侧收尾（未签名安装包 SHA256 说明、B 类署名素材不入公开仓）；④ Toon 接壳定发布风格；⑤ 鞋底仍是外扩斜裙；⑥ 手部新顶点 UV 恒定色；⑦ m3 Face 6 prim 未压（顶点/属性未动，其 accessor 已 GC 保留）；⑧ PNG 贴图 6.9MB 未重编码（保持像素不动）。

**入库.** 27 文件（vrm/wgm + tex0..24.msz），manifest 2951 → 2978，asset_guard 扫描 2976 文件 OK；vrm 14,300,172 B SHA256 `C2377AE9A7C698D8E1B02198E449E85DA9CAFD984524A681EC7E286CE7979EB1`，wgm 3,604,269 B SHA256 `59D3862A7D3FF6364D4BF88C17F176DEAC501097E07DAF441884027257B821A8`。
"""
s = io.open(p, encoding="utf-8").read()
if "## 195. v181" not in s:
    s = s.rstrip("\n") + "\n\n" + sec
    io.open(p, "w", encoding="utf-8", newline="\n").write(s)
    print("appended, lines", s.count("\n")+1)
else:
    print("already present")