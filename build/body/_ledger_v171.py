# -*- coding: utf-8 -*-
import io
p = r"F:\WhaleGirlPet\docs\b1-v22-audit-20261216\README.md"
sec = r"""## 185. v171 shoe2 — 鞋尖圆顶锚点抬到中高（圆收上翘去锯齿）+ 三项试过关掉的模块（2026-12-18）

**起点.** v170 鞋壳（1300v/2520tri，见 184 节）遗留：鞋尖圆顶锚点压在 `(cx, YFLOOR)` 底线上、apex 在 `y=floor+0.18h` → 正视鞋尖底部成锯齿、侧视成楔块；鞋型偏鼓无分层。

**本版改动（`build/body/_patch_v171_shoe2.py`，读 v170 vrm 重建 p5）.** 
1. **圆顶锚点抬到中高**：`anchor = (cx, YFLOOR + 0.45*h)`（h = 末站环高 0.0723 → 锚点 y≈0.0475），3 个圆顶环绕该点等比收缩 0.80/0.56/0.28、apex=(anchor, Z1+0.011) —— 圆顶同时收底，鞋尖底部圆收并微微上翘，锯齿消失（zF/z35 近景复核）。
2. **后跟封口心外凸 0.8mm**（`cen[2] -= 0.0008`）：想消掉 v170 zBack 里的后跟中心暗点，**没消掉**，残留一个直径约 15px 的小圆点，仅 zBack 近景可见（四视图/常规机位不可见）。
3. p5 拓扑不变：仍 1300v/2520tri，全模 **114668 tri**，15 mesh / 31 prim / 8 材质 / 188 joints / 570 morph / 36 springs 不变。

**试过并关掉的模块（代码留在脚本里、开关默认 False/0，不生效）.**
- **收鞋头** `TOE_NARROW=0.20`（z>0.075 起绕环心收 x 至 Z1 处 0.80）+ **鞋底沿** `WELT_W=2.5mm`（y<0.030 水平外扩）+ 鞋底 y<0.030 改 cell4 分层：实测**收窄把壳压进脚趾皮肤**，zF/z35 鞋尖两侧出现肉色露皮、底沿在鞋尖处成碎锯齿 → 全部归零关闭。
- **玛丽珍横带** `STRAP_ON`：沿 ring8（z=0.0442）顶部弧段列 13..23 建 9mm 宽×4mm 厚矩形管（每侧 44v/84tri，绕序按参考法向自动翻，UV cell4，JOINTS 97/110）→ 正视只是一道几乎同色的淡带，**侧视在鞋面上成一小块凸起方块**，不像带子；关掉（合计 88v/168tri 未写入最终产物）。

**验收.** lint `meshes=15 prims=31 tris=114668 joints=188 morphs=95 | OK`；cook `114668 triangles, 188 joints, 570 morph targets`。抓帧：四机位 0/35/90/180（`v171_four_views.png`）、鞋特写 zF/z35/zSide/zBack（`v171_shoezoom.png`）、sh0/sh35/sh90/sh270（`v171_shoe2.png`）、legs/legSide/walk_35（`v171_legs.png`）、对比 `v171_vs_v170.png`。差分 vs v170：0° 68px、35° 25px、90° 17px、180° 0px、walk_35 26px，全落 rows 548–582 / cols 159–259（鞋尖）。UDP 48088：happy / surprised / sad / neutral 全收（`v171_udp.log`）。性能（实测 CPU 负载 93%）：idle 46.55/45.19/34.89 fps、walk 41.12/41.86 fps，p50 1.70–3.33ms、p95 4.33–8.80ms、rss 194MB。

**遗留.** ① 鞋面仍缺玛丽珍横带与鞋底分层（两者都在 v171 试过被关：横带需贴着鞋面弧线"贴片式"而非外凸管，鞋底分层不能用收窄实现）；② 鞋型仍偏鼓、无后跟高差；③ 后跟中心暗点（zBack 近景）；④ −x 侧引擎遮挡问题（184 节）未定位；⑤ 手部尖锥、尾/裙穿模定量为既有技术债。

**入库.** 27 文件（vrm/wgm + tex0..24.msz），manifest 2681 → 2708，asset_guard 扫描 2706 文件 OK；vrm 31,826,044 B SHA256 `F8D74062D79CC228398E23B65D84A0035696FB14C99C28E8A740FB3E418E9F90`，wgm 3,660,784 B SHA256 `79F1D9B868782F4A968CCC51502E4C14C8ECE452A8D3AD2238E2733557FA5DB2`。
"""
s = io.open(p, encoding="utf-8").read()
if "## 185. v171" not in s:
    s = s.rstrip("\n") + "\n\n" + sec
    io.open(p, "w", encoding="utf-8", newline="\n").write(s)
    print("appended, lines", s.count("\n")+1)
else:
    print("already present")