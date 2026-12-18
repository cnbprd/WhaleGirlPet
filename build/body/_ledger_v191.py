import io
p = r"F:\WhaleGirlPet\docs\b1-v22-audit-20261216\README.md"
sec = r"""## 205. v191 rufflethick — 肩荷叶边单面片 → 2.5mm 双面壳（下表面 + 56 边侧壁，+524 tri）（2026-12-19）

**起点（读 v190 vrm + 实测定位）.** 台账 198/204 遗留①：v184 铺在肩顶的白色荷叶边是单面片（doubleSided）。实测 v190 m6 p0：uv=(0.21875,0.5)、joint 3 100%、x 同侧 0.05..0.19 / y 1.30..1.50 / z −0.09..0.12 的三角每侧恰好 **104v / 150tri**，边界为 **56 边单闭合环**（每顶点度 2），且这 104 顶点不被荷叶边以外的任何三角引用。

**改动（`build/body/_patch_v191_rufflethick.py`，读 v190，只改 m6 p0 末尾追加）.** 对每侧荷叶边：
1. 下表面：104 顶点沿自身法向 −**2.5mm** 复制（法向取反、权重/UV/joint 原样拷贝），150 个三角按反绕序复制 → 面法向朝 −y（实测均值 (0.07,−0.69,−0.02) / (−0.07,−0.69,−0.02)）；
2. 侧壁：按原三角绕序取 56 条边界有向边 (a→b)，各补 2 个三角 (a, a', b') + (a, b', b)（外法向 = (a'−a)×(b'−b)，推导：y 朝上纸面，有向边右侧即外侧）；实测侧向朝外占比 **0.946 / 0.955**（均值点积 0.682 / 0.696，余下少数是内凹褶处质心判据的噪声）；
3. 每侧 104v + 150+112 tri = 262 tri；两侧 **+208v / +524tri**；m6 p0 16046 → **16254v**，三角 118067 → **118591**；网格 15 / prim 31 / 材质 8 / 关节 188 / 弹簧 36 不变；新增 bbox x ±(0.060..0.171) / y 1.382..1.456 / z −0.073..0.103。

**验收.** lint `meshes=15 prims=31 tris=118591 joints=188 morphs=95 | OK`；cook `118591 triangles, 188 joints, 570 morph targets`，36/36 springs。十六机位 `v191_*.png` + `v191_four_views.png`；近景 6×（不入库）`v191_dbg_sh90.png` / `v191_dbg_sh35.png` 对照 `v190_dbg_sh90.png` / `v190_dbg_sh35.png`：90° 与 35° 下褶边外沿能看到灰色厚边与下表面，不再像纸片。差分 vs v190：**0 14px（cols 155..258 rows 136..160）/ 35 252 / 90 328 / walk_35 216**，全部落在肩部行；其余 12 机位（180/legs/legSide/sh*/z*）全 0（正 0° 正视时荷叶边几乎正对镜头上方，只差 14px）。UDP 48108 happy / surprised / sad / neutral 全收（`v191_udp.log`）。性能（LoadPercentage 实测 94%，首轮冷启）：idle 24.68 / 38.89 / 31.17 fps，walk 40.67 / 57.62 fps，p50 2.04–9.09 ms，p95 2.87–34.99 ms，p99 7.69–50.24 ms，hitch 1–2，rss 169.6–173.7 MB。

**尝试/排错记录.** ① 首版把下表面索引基址写成 `base = n0 + len(newP)`（newP 是分块数组列表，len 恒为 1）→ 左侧下表面错指到右侧顶点（边长 0.34–0.37m、左右侧向朝外 0.946/0.634 不对称）；改 `sum(len(x) for x in newP)` 后恢复对称（0.946/0.955）。② 首版下表面三角未反绕序（面法向均值 +y，与上表面同向）→ 交换第 2/3 顶点后 −y。③ 侧壁三角与下表面角点共用下表面顶点（不新增），全壳为闭合壳。未做：荷叶边仍随 joint 3 UpperChest 刚性、无 SpringBone。

**遗留.** ② 蝴蝶结金边偏粗；③ 手指为刚体（无指骨驱动）；④ 尾/裙动态穿模定量；⑤ 发布侧收尾（未签名包 SHA256 说明、B 类署名素材不入公开仓）；⑥ Toon 发布风格是否加描边待用户拍板；⑦ 鞋底仍是外扩斜裙；⑧ 手部 UV 恒定色；⑨ m3 Face 6 prim 属性未压；⑩ PNG 贴图 6.9MB 未重编码；⑪ v191 追加 accessor 未 GC（vrm 14.45→15.48MB）；⑫ 围裙 p7 结随根骨不动；⑬ 肩荷叶边已加厚但无物理。

**入库.** 27 文件（vrm/wgm + tex0..24.msz），manifest 3221 → 3248，asset_guard 扫描 3246 文件 OK；vrm 15,476,184 B SHA256 `C6E6970F438FEBF07DB0865A3927ED078683380AC790329147065C52D32A3D4F`，wgm 3,724,108 B SHA256 `DA5F5BC901ABE36DBB61E88D9FE237EF48AD6ECBBA00D290045E734AF3F0D8E3`。
"""
s = io.open(p, encoding="utf-8").read()
if "## 205. v191" not in s:
    s = s.rstrip("\n") + "\n\n" + sec
    io.open(p, "w", encoding="utf-8", newline="\n").write(s)
    print("appended, lines", s.count("\n")+1)
else:
    print("already present")