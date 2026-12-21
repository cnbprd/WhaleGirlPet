# 壳层消费 0.82/0.85：托盘与设置窗的动态动画菜单（2026-12-16）

引擎侧：0.86.0 `b127cd0`（片段事件）与壳 0.86 `309387d`（drain clip event）。本轮私有仓
提交 `7472b4d` 只动 `hosts/win-shell`（`shell_ui.h/.cpp`、`main.cpp`、`README.md`），
引擎版本号与 C ABI 未变。

## 改了什么

- **托盘右键菜单**：原来写死的「动画：切到 Walk/Idle」一项，换成 **「动画」子菜单**，
  每次打开菜单时按 `Model::clipNames()` 现填（当前片段打勾）；资产存在 idle/walk 以外
  的片段时另挂 **「播放一次」子菜单**，调 `playClipOnce()`。菜单项命令号：
  `1100+i` 选第 i 个片段，`1200+(i-2)` 对第 i 个（i≥2）片段一次性播放。
- **设置窗「动画」下拉框**：同样由 `clipNames()` 填充（原来写死 Idle/Walk 两项），
  应用时把所选名字交给 `setClip()`；`Idle/Walk` 旧拼写仍兼容。
- **基片段钉位**：`gCliClipPinned` 从 `bool` 改为 `std::atomic<bool>`，经
  `ShellUi::setClipPinFlag()` 与壳共用——从托盘/设置窗选了非 idle/walk 片段也会钉住，
  避免 `AnimationController` 下一帧把资产片段顶回 idle/walk；回到 idle/walk（含一次性
  播完交还）自动松钉。无模型片段时菜单回退到旧的 idle/walk 切换项。

## 0.86 干净 SDK 前缀与壳

- 0.86 引擎只编库重编（`build.ps1 -BuildShared`，日志 `build\engine-086-build.log`）：
  `libwg3d.a` 2,143,770 B、`wg3d.dll` 3,782,751 B（与 vendor 尺寸一致）、`libwg3d.dll.a` 474,004 B。
- 从零 `cmake --install 3d\engine\build\cmake-win --prefix build\wg3d-sdk-086`；
  `tools/check-installed-sdk.ps1 -SdkDir build\wg3d-sdk-086` → **`PACKAGE OK`**，
  static / c-abi / shared 三者均 `sdk=0.86.0 api=8600`（`legacy_flat=1`、c-abi `abi=1 objects=2 camera=1`）。
- 壳：`build\win-shell-086\whale3d.exe`（3,573,104 B，sha256
  `2CE791879046138E324A60917B7271759EE5852584915B63A1711782FB5908B1`），由 0.86 SDK
  前缀编出，含 `309387d` 的 clip-event drain 与 `7472b4d` 的菜单接入。发布件
  `3d\whale3d.exe` 已换成它，旧件备份在 `build\win-shell-backup-published-085-ui\`；
  `3d\wg3d.dll` 为 0.86（sha256 `6259225542DCAB35E1ABA6A321E39DDCAF06A4F6C2175C58462EA0833A2CBAF3`）。

## 实测（`build\win-shell-run-086`，真实窗口 + PostMessage 模拟菜单）

| 场景 | 结果 |
| --- | --- |
| `whale_girl.wgm` 无头 20 帧 | `EXIT=0`，`clip=idle`，`gl_error=0x0`，`center_alpha=255` |
| `clip_fixture.wgm` 无头 `--clips` | `Clips (5): idle walk Idle#asset Wave Jump`，`gl_error=0x0` |
| fixture 托盘右键（`WM_APP+42` + `WM_RBUTTONUP`） | `Tray clips: 5 [idle walk Idle#asset Wave Jump]` |
| fixture 选「Wave」（`WM_COMMAND` 1103） | `Tray clip: Wave`；`anim external base ignored: unknown state: Wave`；`clip=Wave` 跨帧保持 |
| fixture「播放一次」Wave（`WM_COMMAND` 1201） | `Tray once: Wave (1.20s)` → `clip event: wave_a @ 0.04s` → `clip event: wave_b @ 1.15s` → `clip once end: Wave -> idle` → `anim sync external base=idle` |
| fixture 设置窗「动画」下拉框 | 条目 `idle \| walk \| Idle#asset \| Wave \| Jump`（原为硬编码 Idle/Walk 两项） |
| `whale_girl.wgm` 托盘菜单 | `Tray clips: 2 [idle walk]`；选 walk（1101）→ `Tray clip: walk`、`anim sync external base=walk`、`clip=walk` |
| `whale_girl.wgm` 设置窗选 walk 应用 | 条目 `idle \| walk`；`Settings applied: model=whale_girl.wgm model_ok=1 clip=walk face=auto animator=self ok=1` |
| `3d\` 目录可见运行（0.86 壳 + 0.86 dll） | 窗口 1420,430 420×620；`fps=28.3–30.6`；`Sprite layer: ready`；`Hit mask ready 420x620 center_alpha=255`；截帧 `build\win-shell-run-086\vis-086-1.png` |

注意：模型路径是**位置参数**（`whale3d.exe <model.wgm>`），`--model=…` 会被忽略并回落
默认 `whale_girl.wgm`；命令行开关只认等号形式。

## 未做

- 0.86 引擎单测与符号检查本轮没有重跑（只做了库编译 + SDK 包校验 + 壳实跑）。
- 托盘右键菜单的真实弹出、设置窗「过渡」输入框、拖动松手手感仍需人工点验；本轮
  自动化只验证了消息通路与日志。