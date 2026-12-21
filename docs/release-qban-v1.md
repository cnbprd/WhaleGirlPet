# 鲸鱼娘 Q版 3D 桌宠 v1（`v3.5.26-qban` · Pre-release）

> 全年龄 Q版 3D 鲸鱼女仆；Pre-release 测试版，**未签名**。本版是「深挖bug」新一轮收口：修复「全屏自动隐藏期间点托盘显示/隐藏会把 `visible_` 改成 false，导致退出全屏后桌宠不再恢复」的可见性边界缺陷。只改壳 `hosts/win-shell/shell_ui.cpp` 与 `Q版说明.md`，不改模型、不改 `wg3d.dll`、不改 `pet_care.h` 数值与拒绝规则、不改全屏检测/自动隐藏判定/免打扰判定/菜单 ID；`v3.5.0-qban` ~ `v3.5.25-qban` 原资产保留作历史版本。

## 下载与校验

- 文件：`WhaleGirlQBan_v1.zip`（9,276,724 字节，约 9.28 MB，12 个文件 + 目录条目）
- SHA-256：`ebe2dad5388de97f0e56afb9dd5aaafec8cf85e51f4df841a9df9d42ff64ab9f`
- 校验（Windows PowerShell）：

```powershell
Get-FileHash .\WhaleGirlQBan_v1.zip -Algorithm SHA256
# 输出应为 EBE2DAD5388DE97F0E56AFB9DD5AAAFEC8CF85E51F4DF841A9DF9D42FF64AB9F
```

## ⚠️ 未签名说明

本发布包与其中的 `3d\whale3d.exe` 均为**未签名（NotSigned）**。项目当前没有可用的代码签名证书；SignPath Foundation 申请已于 2026-11-27 因公开可见度不足被拒，且当前 Q版包含私有专有组件 `wg3d.dll` 与 PolyForm Noncommercial 应用层代码，不符合 Foundation 免费签名条款。

因此 Windows SmartScreen 可能弹出“Windows 已保护你的电脑 / 未知发布者”：

1. 先按上面步骤核对 SHA-256；
2. 点击“更多信息”；
3. 点击“仍要运行”。

不要把本包当作已签名正式发行版；自签名证书也不能解决公开用户的信任问题。

## 内容

- `启动鲸鱼娘.lnk`
- `3d/whale3d.exe`、`SDL3.dll`、`wg3d.dll`（0.168.0）、`assets/models/whale_girl_qban.wgm`
- `assets/2d_bridge/atlas.png`、`manifest.json`
- `Q版说明.md`
- `演示/总览海报.png`、`启动问好.gif`、`动作演示.gif`、`尺寸对照.png`

## 相对 `v3.5.25-qban` 的变化

- **全屏自动隐藏 × 托盘显示/隐藏可见性边界修复（只改壳 `hosts/win-shell/shell_ui.cpp`，不改判定策略；`wg3d.dll` 与模型未变）**：
  - **缺陷**：`applyVisibility()` 的有效可见性是 `visible_ && !autoHidden_`；全屏自动隐藏只置 `autoHidden_=true`，`visible_` 仍为 true。托盘单击与菜单 `ID_TRAY_SHOW` 却按 `!visible_` 切换，结果在全屏隐藏期间点一下托盘会把用户偏好 `visible_` 改成 false，退出全屏后桌宠不再恢复；同时托盘菜单仍错显示“隐藏窗口”。探针 `_probe_fullscreen_tray_show.py`（修复前 tag `bug_fullscreen_tray`）用真实鼠标点击全屏 Tk 背景布抢到前台（窗口标题 `backdrop`），日志出现 `LowDisturb: fullscreen=1 class=TkTopLevel pid=...`、`visible_during_fs=False`；全屏期间投递显示/隐藏命令 `1001`，随后退出全屏出现 `LowDisturb: fullscreen=0`，但 `visible_after_exit_fs=False`，必须再点一次托盘“显示窗口”才出现。
  - **修复**：托盘单击 `WM_LBUTTONUP` 与菜单命令 `ID_TRAY_SHOW` 统一改为 `setWindowVisible(autoHidden_ ? true : !visible_)`（全屏自动隐藏期间托盘操作视为“退出全屏后显示”，不毒化 `visible_`）；`showTrayMenu()` 文案改为按有效可见性 `shown = visible_ && !autoHidden_` 判断，全屏隐藏时显示“显示窗口”；`setWindowVisible()` 增加 `Tray visibility: visible=%d autoHidden=%d` 日志。
  - **正反证据**：修复后 `actions/fullscreen_tray_fixed2.log`：同探针输出 `fullscreen_log=True visible_during_fs=False`，全屏期间 `1001` 记 `Tray visibility: visible=1 autoHidden=1`，退出全屏 `LowDisturb: fullscreen=0` 后 `visible_after_exit_fs=True`（自动恢复可见）；随后普通状态 `1001` 记 `visible=0 autoHidden=0` 隐藏、再 `1001` 记 `visible=1 autoHidden=0` 显示，普通显隐切换回归正常。回归 `_release_e2e.py` 8 场景全部 `exit=0`（日志 `actions/release_e2e_v3526.txt`，`actions_release/summary.json` 更新）。
  - **成品**：壳 `3,777,111 B / 1B63BE6EDB8F7B30614DA3D363F898BC78DE69BD5931EA7EB3DAF9B5B3E56F7F`；`wg3d.dll` 未变 `4,071,156 B / 9563EC14...`；模型未变 `B8D0FB5E...`；演示 GIF 未重录（128 帧 / 7.8 s / `2,699,174 B / 2D0FDF11...`）。
- **说明同步**：`Q版说明.md` 顶部壳 SHA、压缩包大小（约 9.28 MB）、新增 v3.5.26 小节与已知限制条目。
- 继续沿用 `v3.5.25-qban` 的启动问好低打扰取消不补发、`v3.5.24-qban` 的打盹时仅成功照顾动作唤醒、`v3.5.23-qban` 的空投坠落途中拒绝打盹/躺睡与满值文案校准、`v3.5.22-qban` 的启动问好打盹跳过与轻养成表格校准、`v3.5.21-qban` 的低打扰/打盹边界修复，以及 `v3.5.0-qban` 起的全部低打扰/轻养成/Toon 逻辑。

## 本版要点

- 全年龄 Q版 3D 鲸鱼女仆，默认窗口 150×220；模型 35,488 三角 / 28 关节 / 408 morph targets。
- 默认 Toon + 1px 描边；低打扰规则（输入区让位、全屏自动隐藏、托盘免打扰开关）；轻养成与托盘菜单。
- 回归：`_release_e2e.py` 8 场景全部 `exit=0`；`_probe_fullscreen_tray_show.py fullscreen_tray_fixed2` 通过；`_probe_fullscreen_tray_show.py bug_fullscreen_tray` 保留修复前失败证据。
- `whale_girl_qban.wgm` SHA-256：`B8D0FB5E148B837D21B648310ACE080C9EBF6EF420C857BA059C9136D51FED5D`（未变）
- `whale3d.exe` SHA-256：`1B63BE6EDB8F7B30614DA3D363F898BC78DE69BD5931EA7EB3DAF9B5B3E56F7F`（3,777,111 字节，本版更新）
- `wg3d.dll` SHA-256：`9563EC140E1843DBB0CBED5E70D6A039593B52970F68496122E216E87D098E0C`（4,071,156 字节，0.168.0，本版未变）
- 尾/裙逐三角碰撞门禁 `GATE: PASS`（模型未变沿用）；动作惯性包络审计按尾链 gain=3.0 沿用 `GATE: PASS`（模型/引擎未变；细节见 `Q版说明.md`）。

## 已知限制

- 未签名，SmartScreen 会提示未知发布者。
- 解压/安装路径请使用纯英文或数字；中文路径下 2D 卡面层清单可能加载失败（核心 3D 与启动问好不受影响）。
- 惊讶未加汗滴/震惊符号/镜头抖动，v3.5.15 加强后的瞪眼 + 抬眉 + O 形张嘴 + 壳层短促 squash/回弹在 150×220 下已明显可辨；`surprised` 强度不再列为主打磨项。
- 坐姿/躺睡打盹是关节姿态 + 壳层变换而非动画 clip；v3.5.25 起 4 秒触发点遇免打扰/输入/全屏则取消本次启动问好并写 `Wave: greeting skipped (low-disturb ...)`，解除后不再补发；v3.5.26 起全屏自动隐藏期间点托盘显示/隐藏不会再把 `visible_` 改成 false，退出全屏后正常恢复，菜单按有效可见性显示“显示窗口”；托盘双击隐藏态、设置模态打开时托盘退出立即性仍未实测/未修；仅验证 150×220 与 450×660。
- 转圈/跳跃的惯性覆盖引擎现成的 3 条弹簧链（尾巴与左右发束），v3.5.16 起尾链运动增益 `3.0`、发束 `1.0`；**裙体本身没有独立弹簧骨**；惯性由虚拟位移折算，不是真实物理角速度积分；水环/气泡为应用层 2D billboard 粒子。
- 许可：Q版应用层为 PolyForm Noncommercial 1.0.0（source-available，非 OSI 开源）；3D 引擎 `wg3d.dll` 为私有专有组件；角色与美术资产仅限个人非商业使用。历史 `main` 分支为 MIT 归档，不适用于本 Q版包。