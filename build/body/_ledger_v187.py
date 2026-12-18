import io
p = r"F:\WhaleGirlPet\docs\b1-v22-audit-20261216\README.md"
sec = r"""## 201. v187 pack — 顶点压缩 + accessor GC（vrm 18.3MB → 14.4MB，−21.4%，像素级零变化）（2026-12-19）

**起点（读 v186 vrm 实测）.** v182–v186 五版均以「追加新 accessor 重写 5 属性 + indices」方式改 m6 p0 / m0 p0，旧 accessor 留在文件里不回收，vrm 从 v181 的 14.3MB 涨到 18.3MB；v186 删连指圆顶还留下 194 个未引用顶点。台账 200 节遗留⑫⑬。

**改动（`build/body/_patch_v187_pack.py`，读 v186；沿用 v181 流程，仅换 SRC/DST）**
1. 对 25 个无 targets 的 prim：保留被索引引用的顶点 → 占位 194 个 → 按 POSITION/NORMAL/TEXCOORD_0/JOINTS_0/WEIGHTS_0 五属性字节逐字节完全相同的顶点焊接（0 对）→ 重排索引；m3 Face 6 prim（各 95 targets）保持不动；
2. GC：accessor 列表只保留被 mesh/skin 引用的；bufferView 只保留被 accessor/image 引用的，BIN 重建并 4 字节对齐；
3. 结果：m0 p0 4132→3938v（孤立 194 → 0），全部无 morph prim 顶点 68063→67869；accessors 711→529，bufferViews 736→554，BIN 22,308,872→**14,199,928 B**；vrm 18,323,900→**14,396,116 B（−3,927,784 B，−21.4%）**；三角 116631 不变。

**验收.** lint `meshes=15 prims=31 tris=116631 joints=188 morphs=95 | OK`；cook `116631 triangles, 188 joints, 570 morph targets`，36/36 springs。十六机位抓帧 `v187_*.png` + `v187_four_views.png`。差分 vs v186：**16 机位（0/35/90/180/legs/legSide/walk_35/sh0/sh35/sh90/sh270/zF/z35/zSide/zSideR/zBack）全部 0 px**，像素级一致。UDP 48104 happy / surprised / sad / neutral 全收（`v187_udp.log`）。性能（Win32_Processor.LoadPercentage 实测 72%）：idle 43.69 / 47.79 / 27.17 fps，walk 46.14 / 42.88 fps，p50 1.92–2.57 ms，p95 4.08–6.53 ms，p99 6.16–13.15 ms，hitch 1，rss 173.4–194.5 MB。

**说明/未做.** ① 焊接按严格字节相等，不融合法线不同的接缝顶点（与 v181 同口径）；② m3 Face 6 prim 仍保留原顶点与 targets 未压；③ PNG 贴图 6.9MB 未重编码（仍在 BIN 里）。

**遗留.** ① 肩荷叶边无厚度片、无物理；② 蝴蝶结金边偏粗；③ 钟形袖腹纯藏青（立绘袖端有藏青底金纹饰带）；④ 手指为刚体（无指骨驱动）；⑤ 尾/裙动态穿模定量；⑥ 发布侧收尾（未签名包 SHA256 说明、B 类署名素材不入公开仓）；⑦ Toon 接壳定发布风格；⑧ 鞋底仍是外扩斜裙；⑨ 手部 UV 恒定色；⑩ m3 Face 6 prim 未压；⑪ PNG 贴图 6.9MB 未重编码。

**入库.** 27 文件（vrm/wgm + tex0..24.msz），manifest 3113 → 3140，asset_guard 扫描 3138 文件 OK；vrm 14,396,116 B SHA256 `EC02E606F13FEF82C16CBAD5BC136D6CFC170BED723AACBCD4AC6224F7A01F60`，wgm 3,675,381 B SHA256 `1D73F29465E70AF3C521450F66C7C0491B6B8FCA46010958FC37ED10B2822DF8`。
"""
s = io.open(p, encoding="utf-8").read()
if "## 201. v187" not in s:
    s = s.rstrip("\n") + "\n\n" + sec
    io.open(p, "w", encoding="utf-8", newline="\n").write(s)
    print("appended, lines", s.count("\n")+1)
else:
    print("already present")
