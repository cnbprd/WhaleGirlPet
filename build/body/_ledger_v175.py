# -*- coding: utf-8 -*-
import io
p = r"F:\WhaleGirlPet\docs\b1-v22-audit-20261216\README.md"
sec = r"""## 189. v175 strap — 鞋壳追加玛丽珍横带 + 外侧空心金扣（p5 只追加几何，不改原顶点/图集/骨骼）（2026-12-18）

**起点（读 v174 vrm 实测）.** 鞋壳 = mesh6 p5：15 站 × 36 列（ring0..14, z −0.0915..0.1460）+ 3 圆顶环 + 2 顶点 = 650v/侧，2520 tri；ring0..7 为开口环（顶缘 y 0.0855..0.094 截断），ring8（z 0.0442，顶 y 0.0873，x 0.0476..0.1430）起为整圈闭合，ring9 z 0.0612（顶 y 0.0745）。UV：鞋面 cell5 (13,16,22)，y<0.030 cell4 (25,29,36) 鞋底沿；joints 97（x>0 左脚）/110（右脚）。立绘 `ref_legs.png` / `ref_shoeR.png`：藏青圆头玛丽珍，横带自鞋侧近底沿跨过脚背，外侧一枚金扣。另核实：白袜 (mesh12) 底环 y=0.100、鞋口前缘 y≈0.0855..0.094，静止时袜已插入鞋口内，v171 渲染里的「黑脚」在 v172 补 skin 后已不可见（删 p0 脚部三角的 `_dbg_v175a` 对照渲染 zSide 无差异）。

**本版改动（`build/body/_patch_v175_strap.py`，只向 mesh6 p5 追加顶点/三角；原 1300v/2520tri、UV 图集、骨骼、morph 不动）.** 
1. 横带：沿 ring8→ring9 之间的鞋面规则曲面（线性插值，与壳面重合），列 k=8..27（20 列，覆盖 190°：外侧 y≈0.038 跨脚背到内侧 y≈0.038，距底沿约 9mm），z 0.0458..0.0604（宽 14.6mm）；4 行截面：`(ZA, −0.6mm) → (ZA+1.0mm, +2.4mm) → (ZB−1.0mm, +2.4mm) → (ZB, −0.6mm)`，外法向取环心（bbox 中点）xy 径向，两端封口；UV cell4，关节沿用鞋壳 97/110，权重 1。
2. 带扣：横带外侧面（外侧列 f 11.0..12.4，z 0.0480..0.0582）上 +1.0mm 的 3×3 网格挖去中心格 → 8 格空心金框（bar≈2.3mm），UV cell2 (221,181,77)。
3. 左右脚对称：左脚（x>0）ring 索引 k 为绝对角；右脚 ring k 与左脚是 `k_R = 35 − k_L` 的镜像（实测 ring8/9 镜像 max 差 1.1mm；早期误用 `36−f` 会让右扣错位约 1.4mm 且 y 偏 8mm，已改 `35−f`，改为后左右金扣 bbox 精确镜像：右脚 x −0.1413..−0.1318 / y 0.0591..0.0716）。
4. 每侧 +96v（带 80 + 扣 16）/ +134 tri → p5 1492v / 2788 tri；全模 **114936 tri**，15 mesh / 31 prim / 8 材质 / 188 joints / 570 morph / 36 springs。

**验收.** lint `meshes=15 prims=31 tris=114936 joints=188 morphs=95 | OK`；cook `114936 triangles, 188 joints, 570 morph targets`。抓帧四机位 0/35/90/180（`v175_four_views.png`）、walk_35、legs/legSide、鞋特写 8 机位（sh0/sh35/sh90/sh270/zF/z35/zSide/zBack）+ 右外侧 zSideR（`-0.58,0.17,0.03,-0.095,0.10,0.03`），对比拼图 `v175_shoe_sheet.png`（上排 v174、下排 v175；列 zF | z35 | zSide | sh90）。差分 vs v174：zF 775px、z35 467px、zSide 386px、sh0 156px、sh35 167px、sh90 316px、sh270 57px、zBack 0px；四视图 0°/35°/90°/180° 仅 12/8/8/2 px，legs 34px、legSide 0px、walk_35 12px（1.5cm 级的带/扣在 3.35m 全身机位只占 2–4px，符合比例）。观感：z35/zSide/sh90 可见藏青横带跨过脚背并带一枚金色菱形框扣；zF 正视可见鞋面上沿多出一圈弧形带；idle 右腿负重略转，右鞋外侧 zSideR 仅露带边一窄条，属姿态遮挡而非几何缺失（光线投射校验：带外表面采样 11 点对相机无遮挡）。UDP 48092：happy / surprised / sad / neutral 全收（`v175_udp.log`）。性能（`Win32_Processor.LoadPercentage` 实测 99–100%，Doubao/Tabbit/OpenWrite 占满主机，仅作下限）：idle 22.76 / 26.90 / 32.45 fps，walk 20.92 / 34.57 fps，p50 2.11–7.29ms，p95 2.68–16.77ms，p99 16.56–24.33ms，hitch 1，rss 169.7–194.8MB。

**同时修正.** 上轮 `_manifest_v174.py` 模板文本替换未命中，manifest 中 27 条 v174 文件的 provenance 误写成 v173 frill 文案；本轮已改回 v174 apron 文案（27 条），并在 `_manifest_v175.py` 内固化。

**遗留.** ① 鞋口后跟/踝部一圈「翼状」截断边仍不规则（ring0..7 开口弧端点随 rim y 跳变形成锯齿，zBack/zSide 可见），若要更像低口玛丽珍需重做鞋口 ring0..8；② 鞋面缺鞋底分层台阶（WELT_W=0，只靠 cell4/cell5 色带）；③ 后跟中心暗点；④ 手部仍为简化尖锥；⑤ 尾/裙动态穿模仅有关节幅度有界 + 目视；⑥ 发布侧收尾；⑦ 更早遗留：认知链路 `surprised` 白名单、Toon 接壳。

**入库.** 27 文件（vrm/wgm + tex0..24.msz），manifest 2789 → 2816（含 v174 27 条 provenance 修正），asset_guard 扫描 2814 文件 OK；vrm 31,921,420 B SHA256 `94AC2EE770DBD2EDF426B512567E4E64AFFC820DEADDFE16B7FEE8CB3C48926D`，wgm 3,669,304 B SHA256 `8B6D0D739DF7A8498C289A7ACE5226877B62FA0E4B740585EB0D74C6F5429D56`。
"""
s = io.open(p, encoding="utf-8").read()
if "## 189. v175" not in s:
    s = s.rstrip("\n") + "\n\n" + sec
    io.open(p, "w", encoding="utf-8", newline="\n").write(s)
    print("appended, lines", s.count("\n")+1)
else:
    print("already present")