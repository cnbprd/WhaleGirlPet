import io
p = r"F:\WhaleGirlPet\docs\b1-v22-audit-20261216\README.md"
sec = r"""## 206. v192 pack — v190 式顶点压缩 + accessor/bufferView GC（vrm 15.48→14.46MB，−6.6%，0 差分）（2026-12-19）

**起点.** v191 交付后台账 205 遗留⑪：v191 追加 5 个属性 accessor 未回收，vrm 14.45→15.48MB。复用 `_patch_v190_pack.py`（仅换 SRC/DST/注释）。

**改动（`build/body/_patch_v192_pack.py`，读 v191）.** 25 个无 morph targets 的 prim：去孤立 + 逐字节焊接 → 68,891v → 68,891v（无孤立、0 焊接）；m3 Face 6 prim 不动；GC：accessors 685→529，bufferViews 710→554，BIN 19,529,732→14,264,832 B；JSON 重序列化、4 字节对齐。三角/关节/morph/弹簧 118591/188/570/36 不变。

**验收.** lint `meshes=15 prims=31 tris=118591 joints=188 morphs=95 | OK`；cook `118591 triangles, 188 joints, 570 morph targets`，36/36 springs。十六机位 `v192_*.png` + `v192_four_views.png`；**差分 vs v191 16 机位全 0 px（TOTAL 0）**。UDP 48109 happy / surprised / sad / neutral 全收（`v192_udp.log`）。性能（LoadPercentage 实测 99%，机噪大）：idle 24.99 / 24.40 / 33.29 fps，walk 33.90 / 28.84 fps，p50 2.16–8.45 ms，p95 3.13–31.59 ms，p99 24.29–34.67 ms，hitch 1，rss 169.6–174.2 MB。

**说明.** 纯容器重排，无几何/权重/UV 改动；未动 m3 Face 属性与 PNG 贴图。

**遗留.** ② 蝴蝶结金边偏粗；③ 手指为刚体（无指骨驱动）；④ 尾/裙动态穿模定量；⑤ 发布侧收尾（未签名包 SHA256 说明、B 类署名素材不入公开仓）；⑥ Toon 发布风格是否加描边待用户拍板；⑦ 鞋底仍是外扩斜裙；⑧ 手部 UV 恒定色；⑨ m3 Face 6 prim 属性未压；⑩ PNG 贴图 6.9MB 未重编码；⑫ 围裙 p7 结随根骨不动；⑬ 肩荷叶边已加厚但无物理。

**入库.** 27 文件（vrm/wgm + tex0..24.msz），manifest 3248 → 3275，asset_guard 扫描 3273 文件 OK；vrm 14,461,020 B SHA256 `D632C894E76047A3B4877F76C5BFCDC8BF373555844B25F0DD3939CC187F9733`，wgm 3,723,933 B SHA256 `234A4F799484BADC9090CE6DD0BC3ECF9C5C9270D8D7C0E297CDFB43FBDC3ACF`。
"""
s = io.open(p, encoding="utf-8").read()
if "## 206. v192" not in s:
    s = s.rstrip("\n") + "\n\n" + sec
    io.open(p, "w", encoding="utf-8", newline="\n").write(s)
    print("appended, lines", s.count("\n")+1)
else:
    print("already present")