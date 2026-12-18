# -*- coding: utf-8 -*-
import io
p = r"F:\WhaleGirlPet\docs\b1-v22-audit-20261216\README.md"
sec = r"""## 190. v176 sock — 白袜 tube 向下延展 6 环（脚轮廓 + 4mm 法向偏置），填满鞋口/鞋喉缝，消除露黑脚（2026-12-18）

**起点（读 v175 vrm 实测）.** 白袜 mesh12 = 2 侧 × 52 环 × 48 列（侧+ 0..2495，侧− 2496..4991；环 r 顶点区间 `[r*48,(r+1)*48)`），底环 y=0.100、中心 (0.0922,−0.0286)、列角 φ_k 在 k0≈−3.8° / k12≈90.5°(前) / k36≈−90.5°(后)，UV 全 cell1 (0.09375,0.5)，底环三角模式 `[L0,U1,L1] / [L0,U0,U1]`；底环 J/W 为 96/97 与 109/110 的混合权重（k0 [0.78,0.22] … k30 [0.882,0.118] … k42 [0.844,0.156]）。鞋壳 mesh6 p5 开口环只到 y≈0.0855..0.0936。**更正第 189 节**「v172 后黑脚已不可见」只对 zBack 成立：本轮以 `_dbg_v175a`（v174 删 y<0.143 脚部 844 tri）对 `v174_zSide` 差分 3692px（rows 282–487, cols 180–419）+ 提亮放大确认——袜底 y=0.100 与鞋口之间 6mm 段、鞋喉（鞋面与后跟块之间缝）竖缝内均为黑脚，`v175dbg_nofoot_zBack` 对 zBack 差分 3838px 也说明鞋口内黑洞原为脚。

**本版改动（`build/body/_patch_v176_sock.py`，只向 mesh12 p0 追加顶点/三角；原 4992v/9792tri、UV、骨骼、morph 不动）.**
1. 对同侧脚 body mesh0 p0 三角（x>0.02 / x<−0.02 且 y<0.20，各 506 tri）在 y = 0.100(参考行)/0.093/0.085/0.076/0.065/0.053/0.041 切水平面，截面点按 φ 分 5° 桶取 max r、圆周插值 → 每列 φ_k 的精确轮廓半径（早先用 ±12° 角窗取 max，脚尖舌形轮廓把 k6..k15 列撑到 r 0.14+，袜面在鞋外鼓出白色「翼」，已弃用）。
2. 网格 (行 × 48 列) 上用 dφ × dy 切向叉积求外法向（符号取背离 (cx,cz) 轴），新顶点 = 脚轮廓点 + 4mm·N（与鞋壳「脚+7mm 法向偏置」同路，留 3mm 间隙；水平切片+径向 +4mm 会在斜面脚背上抬离鞋面，已弃用）。
3. 每侧 +6 环 × 48 列 = 288v / 576 tri（段间沿用底环三角模式），J/W 逐列复制底环（`np.tile(底环48v, 6)`）；UV 全 (0.09375,0.5)；新顶点法向由新三角累计。
4. 规模：2 侧共 +576v / +1152 tri → mesh12 5568v / 10944 tri；全模 **116088 tri**，15 mesh / 31 prim / 8 材质 / 188 joints / 570 morph / 36 springs。新几何 bbox x ±0.1415（鞋壳 x 到 0.143 内）、y 0.040..0.0956、z −0.0955..0.1363（鞋壳 z 到 ~0.16 内）。

**验收.** lint `meshes=15 prims=31 tris=116088 joints=188 morphs=95 | OK`；cook `116088 triangles, 188 joints, 570 morph targets`（25 tex.msz）。抓帧 0/35/90/180（`v176_four_views.png`）、walk_35、legs/legSide、鞋特写 sh0/sh35/sh90/sh270/zF/z35/zSide/zSideR/zBack；对比拼图 `v176_sock_sheet.png`（提亮 gamma0.55，上排 v175 / 下排 v176，列 zF | z35 | zSide | zBack | sh90 | sh270）与 `v176_legs_cmp.png`（v175 legs | v176 legs | v176 legSide）。差分 vs v175：四视图仅 323/446/497/717 px（rows 532–566 脚踝带）、legs 2152、legSide 1062、walk_35 447；zF 4958（rows 294–442）、z35 11974、zSide 12563（rows 280–459）、zSideR 12336、zBack 20284（rows 325–490）、sh0 6029、sh35 7492、sh90 11569、sh270 11587。观感：zF 正上视鞋口内白袜直落入鞋、无黑带；zSide/sh90 鞋喉竖缝内为白袜面（原黑脚条）；zBack 后跟「V 形洞」填白，袜面在鞋跟后缘略外鼓（脚廓+4mm 对鞋壳后跟小圆凸包多出约 4–5mm，呈袜跟观感）；legs 全身下视袜踝连续。UDP 48093：happy / surprised / sad / neutral 全收（`v176_udp.log`，产出 `v176_udp_{surprised,surprised2,sad,neutral}.png`）。性能（`Win32_Processor.LoadPercentage` 实测 64–97%）：idle 41.99 / 29.64 / 46.64 fps，walk 44.15 / 37.44 fps，p50 1.91–3.00ms，p95 4.70–13.83ms，p99 6.58–233.48ms（walk2 受主机负载尖峰），hitch 1–2，rss 169.9–195.0MB。

**遗留.** ① 鞋口后跟/踝部「翼状」截断边与后跟小圆暗点仍在（鞋壳 ring0..7 自身形态，需重做 ring0..8）；② 鞋底分层台阶（WELT_W=0）；③ 手部简化尖锥；④ 尾/裙动态穿模定量；⑤ 发布侧收尾（未签名安装包 SHA256 说明、B 类署名素材不入公开仓）；⑥ Toon 接壳定发布风格。

**入库.** 27 文件（vrm/wgm + tex0..24.msz），manifest 2816 → 2843，asset_guard 扫描 2841 文件 OK；vrm 32,277,660 B SHA256 `4126708B0C14E909E97925A48AF9EB2A3FA52A22E3F7498E88300F118D265FE8`，wgm 3,696,927 B SHA256 `63B36688137DF95FA8B269EF1846EE9AAEF9DA5F5E28DAE1C05FA43A4DD99395`。
"""
s = io.open(p, encoding="utf-8").read()
if "## 190. v176" not in s:
    s = s.rstrip("\n") + "\n\n" + sec
    io.open(p, "w", encoding="utf-8", newline="\n").write(s)
    print("appended, lines", s.count("\n")+1)
else:
    print("already present")