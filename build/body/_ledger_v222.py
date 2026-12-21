import io
p = r"F:\WhaleGirlPet\docs\b1-v22-audit-20261216\README.md"
sec = r"""## 236. 诊断 v222 — Toon 描边三档对比（object-space 默认 0.008 vs screen-space 1/2/3 px；v218 资产，只读）（2026-12-19）

**目的.** ⑥ 待拍板项“是否加 1–2 px 屏幕描边 outlinePixels”缺同机位对比图。本轮用 `Model::setToonStyle(ToonStyle)` 直接控制 `outline_width` / `outline_pixels`，在 0 号机位（eye 0,1.00,3.35 / center 0,0.88,0 / fovY 33° / 420×620）对 v218 渲染 5 档：none（outline_width=0, outline_pixels=0）、std（`ToonStyle()` 默认 outline_width=0.008 object-space, outline_pixels=0）、px1/px2/px3（outline_pixels=1/2/3，屏幕像素覆盖 outline_width）。

**脚本.** `build/body/outline_gallery.cpp`；输出 `build/route_b/v222_outline_{none,std,px1,px2,px3}.png`、对比拼图 `v222_outline_sheet.png`（全身 5 档缩放）、`v222_outline_head_sheet.png`（头肩 2× 原始像素裁剪），运行日志 `v222_outline_report.txt`（setToonStyle 全部返回 1，glerr=0）。

**实测（来源：PIL 对 none 帧的 diff>30 像素统计）.**

| 档 | 参数 | 与 none 差异像素（420×620） |
|---|---|---|
| none | outline_width=0, outline_pixels=0 | 0 |
| std（默认） | outline_width=0.008（object-space） | 20,963 |
| px1 | outline_pixels=1 | 8,723 |
| px2 | outline_pixels=2 | 13,156 |
| px3 | outline_pixels=3 | 17,427 |

**观察（目视 `v222_outline_sheet.png` / `v222_outline_head_sheet.png`）.**
- 0 号机位 3.35 m 下，默认 object-space 0.008 的描边墨量最大（20,963 px，比 px3 还多 20%）：在裙摆/围裙薄层处，膨胀壳把白围裙与蕾丝间的窄缝涂暗，远景下整体发黑偏重（std 面板裙身明显比 px1/px2 暗）。
- px1 最细且干净（8,723 px）；px2 线条更清晰、头饰蕾丝/发束分界最好（13,156 px）；px3 开始压暗细褶与围裙（17,427 px）。
- none 在亮色皮肤与白围裙边缘缺少分隔，发丝/袖口略糊。

**结论/建议.** 若产品壳要暴露描边参数，推荐 **screen-space outline_pixels=2**（可退 1 px 更轻）；不建议沿用当前 object-space 0.008 作为远景默认。注意：`outline_pixels` 需在私有仓壳设置 ToonStyle 才能生效；仅设 `WHALE3D_TOON=1` 走的是引擎默认 object-space 0.008，无法从公开仓改。资产无改动（仍 v218），本轮 docs-only。

**遗留.** ⑥ 待拍板“是否改描边为 2 px”（需改私有仓壳）；运行侧手势、⑤ 生产包/pre-release、㉙ 硬约束仍等用户拍板。下一节号 237。
"""
s = io.open(p, encoding="utf-8").read()
if "## 236. 诊断 v222" not in s:
    s = s.rstrip("\n") + "\n\n" + sec
    io.open(p, "w", encoding="utf-8", newline="\n").write(s)
    print("appended, lines", s.count("\n")+1)
else:
    print("already present")