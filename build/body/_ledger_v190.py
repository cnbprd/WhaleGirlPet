import io
p = r"F:\WhaleGirlPet\docs\b1-v22-audit-20261216\README.md"
sec = r"""## 204. v190 pack — v187 式顶点压缩 + accessor/bufferView GC（vrm 16.42→14.45MB，−12.0%）（2026-12-19）

**起点.** v189 交付后台账 203 遗留⑪：v188/v189 各追加 5 个属性 accessor 未回收，vrm 15.41→16.42MB。v187 的 GC 方案（`_patch_v187_pack.py`）可直接复用。

**改动（`build/body/_patch_v190_pack.py`，读 v189，仅 v187 脚本换 SRC/DST/注释）.** 25 个无 morph targets 的 prim：保留被索引引用顶点 + 逐字节同属性焊接 → 实测 68,683v → 68,683v（无孤立顶点、0 焊接）；m3 Face 6 prim（各 95 targets）不动；随后 GC：accessors 691→529，bufferViews 716→554，BIN 20,460,140→14,250,872 B；JSON 重序列化、4 字节对齐重建。三角/关节/morph/弹簧 118067/188/570/36 不变。

**验收.** lint `meshes=15 prims=31 tris=118067 joints=188 morphs=95 | OK`；cook `118067 triangles, 188 joints, 570 morph targets`，36/36 springs。十六机位 `v190_*.png` + `v190_four_views.png`；**差分 vs v189 16 机位全 0 px（TOTAL 0）**——纯容器重排，画面逐像素一致。UDP 48107 happy / surprised / sad / neutral 全收（`v190_udp.log`）。性能（LoadPercentage 实测 100%，首轮为冷启）：idle 27.04 / 41.83 / 37.86 fps，walk 41.07 / 42.20 fps，p50 2.01–5.43 ms，p95 2.93–16.50 ms，p99 10.81–54.65 ms，hitch 1–2，rss 170.1–194.5 MB。

**说明.** 未做新的几何/权重/UV 改动；未动 m3 Face 属性（遗留⑨仍在）；PNG 贴图未重编码（遗留⑩仍在）。

**遗留.** ① 肩荷叶边无厚度片、无物理；② 蝴蝶结金边偏粗；③ 手指为刚体（无指骨驱动）；④ 尾/裙动态穿模定量；⑤ 发布侧收尾（未签名包 SHA256 说明、B 类署名素材不入公开仓）；⑥ Toon 发布风格是否加描边待用户拍板；⑦ 鞋底仍是外扩斜裙；⑧ 手部 UV 恒定色；⑨ m3 Face 6 prim 属性未压；⑩ PNG 贴图 6.9MB 未重编码；⑫ 围裙 p7 结随根骨不动，不随裙摆 SpringBone 摆动。

**入库.** 27 文件（vrm/wgm + tex0..24.msz），manifest 3194 → 3221，asset_guard 扫描 3219 文件 OK；vrm 14,447,060 B SHA256 `E67F2DE0E89C05A249C669F6150CF51D978707E1AA02B570DB63767EEDC6C74F`，wgm 3,713,301 B SHA256 `3F746726B2D7C76C218DD1E1DD24FB60C1FB4B3C1A3683C78C313B879537FD4A`。
"""
s = io.open(p, encoding="utf-8").read()
if "## 204. v190" not in s:
    s = s.rstrip("\n") + "\n\n" + sec
    io.open(p, "w", encoding="utf-8", newline="\n").write(s)
    print("appended, lines", s.count("\n")+1)
else:
    print("already present")