# 鲸鱼娘 Q版 3D 桌宠 v1（`v3.5.38-qban` · Pre-release）

> 全年龄 Q版 3D 鲸鱼女仆；Pre-release 测试版，**未签名**。本版是「深挖bug」问候×主动作/唤醒缓出边界修复：修复「转圈或跳跃进行中点『打个招呼』（或启动约 4 秒的自动问好正好落在动作中）仍会挥手并冒爱心；点醒后 0.04 s 内点『打个招呼』会在角色还盘腿坐着、Z 未散尽时冒爱心」的缺陷。现在转圈/跳跃进行中点「打个招呼」记 `Greet: ignored (busy)`、点醒后 0.28 s 姿态缓出内点「打个招呼」记 `Greet: ignored (waking)`；启动自动问好撞转圈/跳跃记 `Wave: greeting skipped (busy)`、撞唤醒缓出记 `Wave: greeting skipped (waking)`，动作结束后再点「打个招呼」正常执行。只改壳 `hosts/win-shell/main.cpp` 的 `trayGreet` 与启动问好守卫及 `Q版说明.md`，不改模型、不改 `wg3d.dll`、不改 `pet_care.h`、不改转圈/跳跃/空投曲线与粒子、不改睡眠/照顾/低打扰逻辑；`v3.5.0-qban` ~ `v3.5.37-qban` 原资产保留作历史版本。

## 下载与校验

- 文件：`WhaleGirlQBan_v1.zip`（9,288,888 字节，约 9.29 MB，12 个文件 + 目录条目）
- SHA-256：`d16751bfb3cdbce89cf4fafff1d5a5d13cf2e088f15458eabcfcb916e68b5e3b`
- 校验（Windows PowerShell）：

```powershell
Get-FileHash .\WhaleGirlQBan_v1.zip -Algorithm SHA256
# 输出应为 D16751BFB3CDBCE89CF4FAFFF1D5A5D13CF2E088F15458EABCFCB916E68B5E3B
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

## 相对 `v3.5.37-qban` 的变化

- **问候补齐转圈/跳跃 busy 与唤醒缓出 waking 守卫（只改壳 `hosts/win-shell/main.cpp` 的 `trayGreet` 与启动 `greetPending` 守卫；`wg3d.dll`、模型与 `pet_care.h` 未变）**：
  - **缺陷**：v3.5.37 已让转圈/跳跃/空投在唤醒缓出窗口内被拒绝，但「打个招呼」（1016）与启动 4 秒自动问好仍不检查 `spinStart`/`jumpStart`/`napPoseBlend`。实测显式问候在旋转/跳跃途中触发 `Wave: triggered by tray greet`，启动问好夹在 `Spin/Jump: start` 与 `done` 之间；点醒后 0.04 s 的问候在仍盘腿坐、Z 未散尽时冒爱心。
  - **证据**：修复前 `_probe_greet_action.py bug_greet_spin_v3537 1023` / `bug_greet_jump_v3537 1024`：`Spin/Jump: start` → `Greet: requested from the tray` → `Wave: triggered by tray greet` 夹在动作 trace 中；`actions/bug_greet_jump_v3537_sheet.png` 可见跳起途中头顶冒爱心，`bug_greet_spin_v3537_sheet.png` 旋转途中冒爱心。`_probe_startup_action.py bug_startup_spin_v3537 1023 3.30`：`Spin: start` → `Wave: triggered by greeting` → `Spin: done`（`actions/bug_startup_spin_v3537_05_t800ms.png` 旋转中爱心）；`bug_startup_jump_v3537 1024 3.45`：`Jump: start` → `Wave: triggered by greeting` → `Jump: done`。`_probe_wake_spin.py bug_wake_greet_v3537 1016`：`Nap: off reason=tray ... poseOut=blend` → `Wave: triggered by tray greet`，约 0.3 s 后才 `NapPose: self joint overrides cleared`；`actions/bug_wake_greet_v3537_sheet.png` 第 2–3 格坐姿冒爱心。
  - **修复**：`trayGreet` 在空投守卫后增加 `else if (spinStart >= 0.0f || jumpStart >= 0.0f) { SDL_Log("Greet: ignored (busy)"); }` 与 `else if (!napping && napPoseBlend > 0.0f) { SDL_Log("Greet: ignored (waking)"); }`；启动问好分支在空投守卫后增加 `else if (spinStart >= 0.0f || jumpStart >= 0.0f) { SDL_Log("Wave: greeting skipped (busy)"); }` 与 `else if (!napping && napPoseBlend > 0.0f) { SDL_Log("Wave: greeting skipped (waking)"); }`；备份 `build\qban_v1\_backup_shell_pre_greetbusy.cpp`（183,686 B）。睡眠中（`napping=true`）显式点「打个招呼」仍先 0.28 s 缓出唤醒再挥手；启动问好撞打盹仍走 `greeting skipped (sleeping)`；不排队不补发。
  - **正反实测**：修复后 `actions/greet_spin_fixed_v3538.log`、`greet_jump_fixed_v3538.log` 动作中 0.12 s 发 1016 均只记 `Greet: ignored (busy)`，动作结束后重试 `Wave: triggered by tray greet` 正常；`greet_jump_fixed_v3538_sheet.png` 第 1–4 格跳跃段无爱心，第 5 格重试才出现爱心；`greet_spin_fixed_v3538_sheet.png` 旋转段无爱心。`greet_wake_fixed_v3538.log` 点醒后 0.04 s 的问候记 `Greet: ignored (waking)`，约 0.36 s 后重试正常；`greet_wake_fixed_v3538_sheet.png` 第 3 格站立无爱心、第 4 格后才冒爱心。`startup_spin_fixed_v3538.log`、`startup_jump_fixed_v3538.log` 撞转圈/跳跃只记 `Wave: greeting skipped (busy)`、无 `Wave: triggered by greeting`；`greet_normal_reg_v3538`（转圈在 4 秒前结束）仍正常 `Wave: triggered by greeting`。回归 `_probe_drop_busy.py drop_spin_reg_v3538 1023`、`_probe_drop_care.py drop_care_reg_v3538 1017` 通过；`_release_e2e.py` 8 场景全部 `exit=0`（`actions/release_e2e_v3538.txt`，`actions_release/summary.json` 更新）。
  - **成品**：壳 `3,778,706 B / D41DC35528B3F550861D906F7F21F41D6DF27FCBFB32FEE730A82BA15C6D5E96`；`wg3d.dll` 未变 `4,071,156 B / 9563EC14...`；模型未变 `B8D0FB5E...`；演示 GIF 未重录（128 帧 / 7.8 s / `2,699,174 B / 2D0FDF11...`）。
- **说明同步**：`Q版说明.md` 顶部壳 SHA/大小、新增 v3.5.38 小节与已知限制条目；压缩包 9,288,888 字节。
- 继续沿用 `v3.5.37-qban` 的唤醒缓出×主动作守卫、`v3.5.36-qban` 的空投×照顾统一拒绝、`v3.5.35-qban` 的挥手×空投取消、`v3.5.34-qban` 的转圈/跳跃×空投双向互斥、`v3.5.33-qban` 的空投×问候修复、`v3.5.32-qban` 的空投坠落途中拒绝转圈/蹦一下、`v3.5.31-qban` 的照顾/环境临时表情窗口打盹/躺睡修复、`v3.5.30-qban` 的转圈重复触发修复、`v3.5.29-qban` 的睡眠注视边界修复、`v3.5.28-qban` 的转圈/跳跃×漫步暂停、`v3.5.27-qban` 的空投×漫步暂停、`v3.5.26-qban` 的全屏自动隐藏×托盘可见性修复、`v3.5.25-qban` 的启动问好低打扰取消不补发、`v3.5.24-qban` 的打盹时仅成功照顾动作唤醒、`v3.5.23-qban` 的空投坠落途中拒绝打盹/躺睡，以及更早的低打扰/轻养成/Toon 逻辑。

## 本版要点

- 全年龄 Q版 3D 鲸鱼女仆，默认窗口 150×220；模型 35,488 三角 / 28 关节 / 408 morph targets。
- 默认 Toon + 1px 描边；低打扰规则（输入区让位、全屏自动隐藏、托盘免打扰开关）；轻养成与托盘菜单。
- 回归：`_release_e2e.py` 8 场景全部 `exit=0`；`_probe_greet_action.py` / `_probe_startup_action.py` / `_probe_wake_spin.py` 问候×动作修复前后对照通过。
- `whale_girl_qban.wgm` SHA-256：`B8D0FB5E148B837D21B648310ACE080C9EBF6EF420C857BA059C9136D51FED5D`（未变）
- `whale3d.exe` SHA-256：`D41DC35528B3F550861D906F7F21F41D6DF27FCBFB32FEE730A82BA15C6D5E96`（3,778,706 字节，本版更新）
- `wg3d.dll` SHA-256：`9563EC140E1843DBB0CBED5E70D6A039593B52970F68496122E216E87D098E0C`（4,071,156 字节，0.168.0，本版未变）
- 尾/裙逐三角碰撞门禁 `GATE: PASS`（模型未变沿用）；动作惯性包络审计按尾链 gain=3.0 沿用 `GATE: PASS`（模型/引擎未变；细节见 `Q版说明.md`）。

## 已知限制

- 未签名，SmartScreen 会提示未知发布者。
- 解压/安装路径请使用纯英文或数字；中文路径下 2D 卡面层清单可能加载失败（核心 3D 与启动问好不受影响）。
- 惊讶未加汗滴/震惊符号/镜头抖动，v3.5.15 加强后的瞪眼 + 抬眉 + O 形张嘴 + 壳层短促 squash/回弹在 150×220 下已明显可辨；全窗平均像素差相对 neutral 仍偏弱（Q 版表现打磨项，非链路缺陷）。
- 坐姿/躺睡打盹是关节姿态 + 壳层变换而非动画 clip；v3.5.25 起 4 秒触发点遇免打扰/输入/全屏则取消本次启动问好并写 `Wave: greeting skipped (low-disturb ...)`，解除后不再补发；v3.5.26 起全屏自动隐藏期间点托盘显示/隐藏不会再把 `visible_` 改成 false；v3.5.27 起空投坠落整段暂停自动漫步与环境微动作；v3.5.28 起自动漫步期间点转圈/蹦一下会整段暂停漫步并淡出步态、保持原地，结束后恢复；v3.5.29 起坐姿打盹/躺睡期间鼠标移入或残留环境注视不再让头部跟随，唤醒后恢复；v3.5.30 起旋转中再次点「转个圈」记 `Spin: ignored (busy)`，当前旋转结束后再点可正常开始（与「蹦一下」一致）；v3.5.31 起照顾/环境临时表情窗口内点「打个盹」/「躺下睡会儿」不再被 `ignored (busy)`，会立即取消临时表情入睡并在唤醒后恢复原基础表情；v3.5.32 起空投坠落途中点「转个圈」/「蹦一下」记 `ignored (busy)`，落地后再点正常执行；v3.5.33 起空投坠落途中点「打个招呼」记 `Greet: ignored (busy)`，启动 4 秒问好撞上坠落记 `Wave: greeting skipped (dropping)` 并取消，落地后再点正常执行；v3.5.34 起转圈/跳跃进行中点「空投下来」记 `Drop: ignored (busy)` 并丢弃本次请求，动作结束后再点正常执行；v3.5.35 起空投开始时若已有挥手包络在播放，记 `Wave: cancelled (drop)` 并立即结束挥手（沿用 0.50 s IK 淡出收臂），空投仍正常执行，落地后再问候正常；v3.5.36 起空投请求排队或坠落进行中点喂食/洗澡/陪玩/打工/换性格统一记 `Care: ignored (busy)`，不扣金币/冷却、不写存档、不冒粒子不改表情，落地后再点正常执行；v3.5.37 起点醒后的 0.28 s 姿态缓出窗口内点「转个圈」/「蹦一下」/「空投下来」分别记 `Spin/Jump/Drop: ignored (waking)`，缓出结束后重试正常执行（睡眠进行中点这些动作仍即时清除姿态正常执行）；v3.5.38 起转圈或跳跃进行中点「打个招呼」记 `Greet: ignored (busy)`、点醒后 0.28 s 姿态缓出内点「打个招呼」记 `Greet: ignored (waking)`，启动约 4 秒自动问好撞转圈/跳跃记 `Wave: greeting skipped (busy)`、撞唤醒缓出记 `Wave: greeting skipped (waking)`，动作结束后再点「打个招呼」正常执行（睡眠进行中点「打个招呼」仍先缓出唤醒再挥手）；托盘双击隐藏态会短暂显示后再隐藏（最终保持原可见状态）、顶部边缘空投因无坠落空间会立即落地；仅验证 150×220 与 450×660。
- 转圈/跳跃的惯性覆盖引擎现成的 3 条弹簧链（尾巴与左右发束），v3.5.16 起尾链运动增益 `3.0`、发束 `1.0`；**裙体本身没有独立弹簧骨**；惯性由虚拟位移折算，不是真实物理角速度积分；水环/气泡为应用层 2D billboard 粒子。
- 许可：Q版应用层为 PolyForm Noncommercial 1.0.0（source-available，非 OSI 开源）；3D 引擎 `wg3d.dll` 为私有专有组件；角色与美术资产仅限个人非商业使用。历史 `main` 分支为 MIT 归档，不适用于本 Q版包。