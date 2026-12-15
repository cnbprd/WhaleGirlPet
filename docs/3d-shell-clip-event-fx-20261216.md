# 壳层消费 0.86 片段事件：粒子 + 挤压反应，并修掉 fx 被窗口 region 裁剪（2026-12-16）

引擎侧仍为 0.86.0 `b127cd0`（片段事件 + 壳 drain `309387d`），C ABI 未变。本轮私有仓
提交 `da830b6` 只动 `hosts/win-shell`（`main.cpp`、`fx.h`、`pet_shell.h/.cpp`、
`README.md`）。

## 改了什么

- **事件 → 可见反应**：交互环 `pollClipEvent()` 取出的每条事件交给新增的静态函数
  `reactToClipEvent()`（`main.cpp`，`isBaseAnimationState` 之前），按事件名关键词选反应：
  `foot/step` → 地面 `Circle` 泡 + squash 0.18；`crouch/apex/land/jump` → 地面 `Circle`
  泡 + squash 0.25/0.40/0.60；`wave/heart/love/hi` → 头部 `Heart` 心形；`done/end` →
  只打 `marker-only` 不触发；其余 → 胸口 `Ring` + squash 0.12。无头环保持只打日志。
  日志：`clip event react: <名> squash=%.2f fx=on|off kind=%d n=%d live=%d`。
- **修旧 bug（本轮实测才暴露）**：壳是分层窗口，主窗口 region 由模型 alpha 回读的 hitmask
  裁出，而 `fx.draw()` 在回读之后才画 → 粒子离开模型轮廓即被 Windows 裁掉、屏幕上完全
  不可见（点击头部的心形同样如此）。
  - `FxSystem::screenRects()`（`fx.h`）：把活粒子 billboard 四角用当帧 `viewProj` 投到
    像素包围盒；billboard 基向量抽成 `billboard()` 由 `draw()`/`screenRects()` 共用。
  - `PetShell::setMainRegion(..., const int* extraRects, int extraRectCount)`
    （`pet_shell.h/.cpp`）：region 只**加宽**这些矩形，不改点击掩码。
  - 交互环 Region pass：`fxRects` 非空时每帧重建 region，最后一个粒子消失后的下一帧
    再重建一次让 region 收回。
- **诊断开关**：`WHALE3D_FX_TRACE=1` 时交互环每 10 帧打 `fx trace: particles=<活粒子数>`。

## 壳与发布件

- `build\win-shell-086\whale3d.exe`：3,581,735 B，sha256
  `2D4E14F227A183F6F56F783C19515A50738461C42EE1CD72C552F37440E4A3EC`
  （0.86 SDK 前缀 `build\wg3d-sdk-086` 编出，`7472b4d` 菜单 + `da830b6` 事件反应与 region 修复）。
- 发布件 `3d\whale3d.exe` 已换成它；旧件（3,573,104 B，sha256 `2CE79187…08B1`）备份在
  `build\win-shell-backup-published-086-clipmenu\`。`3d\wg3d.dll` 未动，仍 0.86
  （sha256 `6259225542DCAB35E1ABA6A321E39DDCAF06A4F6C2175C58462EA0833A2CBAF3`）。

## 实测（`build\win-shell-run-086`，`clip_fixture.wgm` 交互 + 产品资产回归）

| 场景 | 结果 |
| --- | --- |
| `--clip=Wave` 交互 | `clip event: wave_a @ 0.04s` → `react: wave_a squash=0.00 fx=on kind=1 n=4 live=4`；`wave_b @ 1.15s` 同；`fx trace: particles=4→3→…` 活粒子 4–10 循环 |
| 同场景 ~12 Hz 截帧 | 头部右侧可见粉色心形粒子团（`fx-probe-region.png`）；修复前同区域 0 命中 |
| `--once=Jump` 交互 | `crouch`(0.25) → `apex`(0.40) → `land`(0.60) → `done marker-only` → `clip once end: Jump -> idle`；脚下可见黄色圆粒子（`fx-probe-jump.png`） |
| 无头回归 | `whale_girl.wgm --headless --frames=20` → `headless done frames=20 gl_error=0x0 center_alpha=255`；fixture `--clip=Wave --frames=80 --fixed-dt=1/60` 仍逐条 `clip event:`、无 `react` |
| `whale_girl.wgm` 交互 | fps 28–30、`Hit mask ready 420x620 center_alpha=255`、0 animations 无事件无 react |
| `3d\` 发布件可见运行 | 窗口 1420,430 420×620；`fps=29.8–30.4`；`Sprite layer: ready`；截帧 `build\win-shell-run-086\vis-086-published-fx.png` |
| 公开仓三门禁（vendor 0.86 未动） | `check_engine_boundary` / `check_engine_api` / `asset_guard` 全部 `EXIT=0` |

注意：`whale_click_probe.py` 用 PostMessage 发 `WM_LBUTTONDOWN` 只触发了
`Dynamics release`、未触发 `pick:`（SDL3 鼠标按钮坐标来自真实光标而非 lParam），
所以产品资产点击头部的心形未单独截图——心形可见性由 fixture 的 Wave 事件验证。

## 未做

- 0.85/0.86 引擎单测与符号检查仍未重跑（只做了库编译 + SDK 包校验 + 壳实跑）。
- 托盘右键真实弹出、设置窗输入、拖动手感仍待人工点验。
- `whale_girl.wgm` 仍是 0 animations，托盘只显示 idle/walk，真实资产上还没有可触发的事件。