import io
p = r"F:\WhaleGirlPet\docs\b1-v22-audit-20261216\README.md"
sec = r"""## 237. 诊断 v223 — 发布态 Toon 描边复核与 v222 作用域纠正（v218 资产只读 + 壳 win-shell-0131 实拍对照）（2026-12-19）

**背景/纠正.** 复核私有仓 `hosts/win-shell/main.cpp` 的 `applyReleaseToon()`（444–460 行）发现：桌宠壳实际发布观感不是引擎 `ToonStyle()` 默认值，而是 host 侧覆盖的亮色 2-band 风格——`bands=2 / shadowStrength=0.10 / rimStrength=0.20 / faceLift=0.95 / outlineWidth=0 / outlinePixels=0`。因此 v222 节 236 中 “std（默认 object-space 0.008）” 实际是引擎默认 3-band、重阴影（shadow .65 / faceLift .55）下的观感，比壳层发布态暗得多；v222 的描边像素数仍有效（描边几何与着色参数无关），但其“画面发黑”部分应归因于默认 3-band 着色+粗描边叠加，不能直接等同于壳层发布态。本轮补做发布风格下的描边复核。

**壳层实拍验证（win-shell-0131，v218 wgm，0 号机位，420×620，headless）.**

| 运行方式 | 画面 | 与壳默认 diff>30 像素 |
|---|---|---|
| 默认（Release Toon） | 亮色、白围裙/白裙、无描边，高光清晰 | 0（基准） |
| `WHALE3D_TOON=0`（Standard） | 整体灰暗、阴影重 | 51,506 |

- 结论：`win-shell-0131` 确实已走 `applyReleaseToon` 亮色 2-band 无描边风格；`WHALE3D_TOON=0` 才退回 Standard。壳默认与 Standard 差异显著（51,506 px，mean_abs 7.46），与 v218_0 观感一致。
- 工具差异说明：探针 `release_toon_gallery.cpp` 与壳 headless 的取景尺寸略有不同（探针人物非黑 bbox 95–341×0–593，壳 102–335×12–576），两者画面不能逐像素对账（diff 约 40.5k 来自 1–2 px 边缘与取景差）；仅用于同探针内相对比较与目视对照。

**发布风格下五档（`build/body/release_toon_gallery.cpp`，机位/尺寸同 v222：0,1.00,3.35 → 0,0.88,0 / fovY 33° / 420×620，60 帧 idle 后抓帧；`setToonStyle` 全部返回 1，glerr=0）.**

| 档 | 基础风格 | 描边参数 | 与 rel_none 差异像素 |
|---|---|---|---|
| rel_none | 2-band / shadow .10 / rim .20 / lift .95 | outlineWidth=0, outlinePixels=0 | 0 |
| rel_px1 | 同上 | outlinePixels=1 | 8,872 |
| rel_px2 | 同上 | outlinePixels=2 | 13,269 |
| rel_px3 | 同上 | outlinePixels=3 | 17,469 |
| rel_ow008 | 同上 | outlineWidth=0.008（object-space） | 20,994 |

**目视（`v223_reltoon_sheet.png` / `v223_reltoon_head_sheet.png` / `v223_shell_cmp.png`）.**
- 亮色 2-band 基底本身已很干净：白围裙/白裙保持透亮，脸部无发灰（与 v222 默认 3-band 的暗沉观感完全不同）。
- `rel_px1` 最轻，仅在发束/头饰/袖口边缘加细线，围裙与裙摆仍然透亮；`rel_px2` 线条更明确但脸颈/蕾丝开始略重；`rel_px3` 已明显压暗细褶。
- `rel_ow008`（object-space 0.008）在发布风格下依然把白围裙与裙摆薄层涂成深色（第 5 格裙身发黑），确认这是物体空间膨胀壳在 3.35 m 远景下覆盖薄衣片的几何问题，与 3-band/2-band 着色无关。

**结论/建议（修订 236 的落点）.**
1. 壳层当前“亮色 Toon + 无描边”发布观感成立，保持默认即可；v222 “务必加 2 px 描边”建议不再作为必改项。
2. 若后续想在壳层加细描边，**在发布风格下优先 `outlinePixels=1`**（而不是 2/3）；不建议使用任何 object-space `outlineWidth`（0.008 会涂黑裙摆）。
3. 加 `outlinePixels` 仍需改私有仓壳的 `applyReleaseToon()` 并重编；本轮未改私有仓任何文件、未重编，仅读取源码并用现成 `win-shell-0131` 做只读对照。资产仍 v218，无改动；docs-only。

**遗留.** 描边是否进壳（px1）待拍板；运行侧手势、⑤ 生产包/pre-release、㉙ 36 springs/188 joints 硬约束仍待拍板。下一节号 238。
"""
s = io.open(p, encoding="utf-8").read()
if "## 237. 诊断 v223" not in s:
    s = s.rstrip("\n") + "\n\n" + sec
    io.open(p, "w", encoding="utf-8", newline="\n").write(s)
    print("appended, lines", s.count("\n")+1)
else:
    print("already present")