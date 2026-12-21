import io
p = r"F:\WhaleGirlPet\docs\b1-v22-audit-20261216\README.md"
sec = r"""## 211. v197 morphzero — m3 Face 全零 morph target 共享全零 bufferView（bufferViews 570→392，vrm 13.55→12.73MB −827KB，570 targets 数值 0 差）（2026-12-19）

**起点.** 台账 210 遗留⑨「m3 Face 6 prim 各带 95 targets 属性未压」。

**实测（v196）.** m3 Face 6 prim：p0 1053v（95 targets 中 63 非零）/ p1 290v（62）/ p2 2266v（85）/ p3 240v（13）/ p4 60v（24）/ p5 200v（25）→ **298 个 target 全零**（POSITION/NORMAL 均 0），对应 184 个孤儿 accessor / 184 个 bufferView / 867,804 B（占 m3 morph 4,684,260 B 的 18.5%、整个 BIN 13.36MB 的 6.5%）。

**改动（`build/body/_patch_v197_morphzero.py`，读 v196）.** 570 morph 硬约束不变，accessor 索引/target 索引/count 全不变。
- 全零 target 的 accessor 不删，只把 `bufferView` 改指向「同 count 的共享全零 bufferView」；count 去重后共 6 个（60/200/240/290/1053/2266），合计 49,308 B，追加到 bufferView 末尾，accessor `byteOffset` 置 0。
- 原 184 个孤儿 bufferView 删除并重映射 bufferView 索引（accessors[].bufferView、images[].bufferView 同步）；按新顺序 4 字节对齐重建 BIN。
- 结果：bufferViews 570 → **392**；accessors 545 → 545；BIN 13,356,080 → **12,537,584 B**（−818,496 B）；vrm 13,554,388 → **12,726,704 B**（−827,684 B，含 JSON 变短）；wgm 3,754,835 → 3,754,910 B（+75 B，wgm 侧未受益）。

**校验（重点）.** 逐 mesh / prim 对比 v196 与 v197：全部 attribute、indices、**570 个 target 的每个通道** `np.array_equal` 全部相等（0 mismatch）；skins / nodes / materials / textures / samplers / extensionsUsed / extensions / scenes JSON 串完全一致（仅 images 因 bufferView 索引重映射而文本不同）。

**验收.** lint `meshes=15 prims=31 tris=119341 joints=188 morphs=95 | OK`；cook `119341 triangles, 188 joints, 570 morph targets`，36/36 springs，31 prim/30 batches。十六机位 `v197_*.png` + `v197_four_views.png`；差分 vs v196：合计 1775 px、最大通道差 sum≤3（1/255 量级，属渲染器 1-LSB 抖动，v195 重渲基线 272 px/view）。UDP 48114 happy / surprised / sad / neutral 全收（`v197_udp.log`）。性能（LoadPercentage 83/99/65/77/65%）：idle 39.05 / 30.72 / 52.52 fps，walk 41.07 / 46.79 fps，p50 1.48–3.88 ms，p95 4.77–18.62 ms，p99 6.31–23.94 ms，hitch 1，rss 173.8–194.8 MB。

**入库.** 27 文件（vrm/wgm + tex0..24.msz），manifest 3383 → 3410；vrm 12,726,704 B SHA256 `0A22E0C1F7BF70931ACD435F5CD1215EE7735E880D4FA69DC0442E0A97EEB649`，wgm 3,754,910 B SHA256 `124460D991D94679B510437A9FADDBF31C8877DDADF792CC81ABED18B7AA39B8`。

**遗留.** ③ 手指为刚体；④ 尾/裙动态穿模定量；⑤ 发布侧收尾（未签名包 SHA256 说明、B 类署名素材不入公开仓）；⑥ Toon 发布风格是否加描边待用户拍板；⑧ 手部 UV 恒定色；⑬ 肩荷叶边无物理；⑭ 鞋尖正前 7mm 端帽小舌（仅 zF 极端近景可见）；⑮ walk 贴脸近景荷叶齿缝少量露藏青（263→427 暗像素，标准机位不可见）。
"""
s = io.open(p, encoding="utf-8").read()
if "## 211. v197" not in s:
    s = s.rstrip("\n") + "\n\n" + sec
    io.open(p, "w", encoding="utf-8", newline="\n").write(s)
    print("appended, lines", s.count("\n")+1)
else:
    print("already present")