import io
p = r"F:\WhaleGirlPet\docs\b1-v22-audit-20261216\README.md"
sec = r"""## 227. 诊断 v213 — 已打包安装包的渲染一致性验收（v205 包 vs 源码基线，像素级）（2026-12-19）

**目的.** 补 v212 自评「只验了 headless summary，未验画面」。对静默安装后的 `3.4.2-maid-v205-dev` 包内 `whale3d.exe` + 包内 `whale_girl.wgm` 走与 v205 基线相同的 0 号机位 idle 抓帧（1.2s / fixed-dt 0.016 / camera `0,1.00,3.35,0,0.88,0`），与 `build/route_b/v205_0.png` 做逐像素对比。

**实测（来源：本轮脚本 + PIL 对比）.**
- 安装 exit 0；包内 exe 离屏运行 exit 0；输出 420×620 RGBA。
- 与 v205 基线 `v205_0.png` 对比：**diff>30 像素 = 0**（alpha>20 前景像素两边均 260,400）→ 打包件（canonical 重新 cook 的 `whale_girl.wgm` + 25 sidecar + win-shell-0130 / wg3d 0.130.0）在 0 号机位 idle 与源码基线逐像素一致。
- 抓帧另存 `build/route_b/v213_pkg_0.png`（诊断图不入库）。安装目录已卸载清理。
- 残余差异说明：canonical 重新 cook 的 wgm 字节数 3,763,265 vs v205 `whale_girl_b1_maid_v205_ribbonspring.wgm` 3,763,915（差 650 B = 内嵌 25 个 sidecar 文件名变短），渲染结果无差异。

**遗留.** ⑤ 剩生产包与正式 pre-release 上传（需用户拍板）；③⑧⑭ 不变；⑥两问、㉙硬约束仍等用户拍板。
"""
s = io.open(p, encoding="utf-8").read()
if "## 227. 诊断 v213" not in s:
    s = s.rstrip("\n") + "\n\n" + sec
    io.open(p, "w", encoding="utf-8", newline="\n").write(s)
    print("appended, lines", s.count("\n")+1)
else:
    print("already present")