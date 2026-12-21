import io
p = r"F:\WhaleGirlPet\docs\b1-v22-audit-20261216\README.md"
sec = r"""## 192. v178 sole — 鞋底/跟块外扩台阶（把有色带无台阶的平底做出底沿+跟块几何层）（2026-12-19）

**起点（读 v177 vrm 实测）.** 鞋壳 mesh6 p5 前 1300v/2520tri：15 站 × 36 列 + 3 圆顶环 + 2 封口点（650v/侧），底 y=YFLOOR=0.015 截平；底/跟层次只靠 UV cell4(25,29,36) / cell5(13,16,22) 色带（v171 起），几何上无任何台阶（WELT_W=0）→ 鞋底是一块斜平收的壳，立绘 `ref_legs.png` 的厚底/跟块读不出来。

**本版改动（`build/body/_patch_v178_sole.py`，只改 mesh6 p5 前 1300v 的 POSITION/NORMAL/TEXCOORD_0；顶点数/索引/关节/权重/横带+金扣(1300..1491) 不动）.**
1. 鞋底沿线 Y_W(z)：z ≤ −0.036 取 **0.050**（跟块），z ≥ −0.020 取 **0.038**，之间线性过渡。
2. 对 y < Y_W(z) 的壳顶点（每侧每环取该环 36 列 x 均值做环心 cx），沿水平径向（x−cx 的符号方向）外扩 w = WELT_W·clip((Y_W−y)/(Y_W−0.015), 0, 1)，**WELT_W = 5.0mm**；y=0.015 底缘外扩满 5mm，Y_W 处收缩到 0 → 底沿与跟块成外扩斜裙。实测侧+ 底（y<0.02）顶点 x 0.0536..0.1381 → **0.0486..0.1429**。
3. 同批 652 个被外扩顶点 UV 置 **cell4**（底沿/跟色带），其余保持 cell5；鞋壳 UV 统计：cell4 654v / cell5 646v（另 2v 在 y<Y_W 但 dx≈0 不动）。
4. 法向按引用 <1300 的三角重算。
5. 规模：**116028 tri**（与 v177 同），15 mesh / 31 prim / 8 材质 / 188 joints / 570 morph / 36 springs。

**验收.** lint `meshes=15 prims=31 tris=116028 joints=188 morphs=95 | OK`；cook `116028 triangles, 188 joints, 570 morph targets`。抓帧同 v177 十六机位（`v178_four_views.png`、`v178_sole_zoom.png` 上排 v177/下排 v178，列 legs|legSide|zSide|zSideR|zBack|z35 局部放大 3×、gamma0.5）。差分 vs v177：四视图 255/248/106/109 px（rows 536–577 鞋底带）、legs 839、legSide 222、walk_35 249；zF 5946、z35 5848、zSide 3378、zSideR 7259、zBack 1919、sh0 6345、sh35 5950、sh90 2034、sh270 5650（小窗含 idle 关节微动）。观感：zSide/zSideR/legs 鞋底外缘多出一圈偏浅藏青底沿；后跟段底沿抬高到 0.050 成更厚楔形跟块，侧视底边出现可见外扩台阶；无异常色带/锯齿。UDP 48095：happy / surprised / sad / neutral 全收（`v178_udp.log`）。性能（Win32_Processor.LoadPercentage 实测 100%，机噪大）：idle 42.22 / 46.34 / 43.47 fps，walk 40.75 / 49.17 fps，p50 2.02–3.64ms，p95 4.72–10.09ms，p99 7.61–16.68ms，hitch 1，rss 173.8–194.4MB。

**尝试记录（未采用）.** ① 底沿色带改 cell12(58,74,112) → 调色板每格 32px，小屏低 mip 下与相邻 cell11(232,240,255)/cell13(150,170,208) 串色，鞋沿出现蓝/白/橙彩虹条纹（当轮 zoom 图已覆盖，未留档），弃，回 cell4 同族深色；② 整步外扩（y<Y_W−6mm 顶点整体外移 4.8mm 成水平搁板）→ 逐顶点阈值在不同环/列间跳变，底沿成锯齿阶梯，弃；③ 首版 3.2mm / 跟线 0.042 在 zBack 几乎不可辨，加粗到 5.0mm / 0.050。

**遗留.** ① 手部简化尖锥；② 尾/裙动态穿模定量；③ 发布侧收尾（未签名安装包 SHA256 说明、B 类署名素材不入公开仓）；④ Toon 接壳定发布风格；⑤ v177 过渡列（夹到 rim）的零面积退化三角；⑥ 鞋底仍是「外扩斜裙」而非真搁板（整步方案失败后的折中），底沿可读但非硬折线。

**入库.** 27 文件（vrm/wgm + tex0..24.msz），manifest 2870 → 2897，asset_guard 扫描 2895 文件 OK；vrm 32,378,808 B SHA256 `DE1B3131F18EB2430F512BF0A298BE5F011B0E10D6A23CAF469AB512579A4065`，wgm 3,696,567 B SHA256 `11CC5B54EA572FD9971D90B80CE6DA3518119FF96DBC46945AF51EB418A4764B`。
"""
s = io.open(p, encoding="utf-8").read()
if "## 192. v178" not in s:
    s = s.rstrip("\n") + "\n\n" + sec
    io.open(p, "w", encoding="utf-8", newline="\n").write(s)
    print("appended, lines", s.count("\n")+1)
else:
    print("already present")