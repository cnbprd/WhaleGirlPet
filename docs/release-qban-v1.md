# 鲸鱼娘 Q版 3D 桌宠 v1（`v3.5.45-qban` · Pre-release）

> 全年龄 Q版 3D 鲸鱼女仆；Pre-release 测试版，**未签名**。本版是「深挖bug」打盹/躺睡×已播放挥手边界修复：修复「先托盘问候/摸头让挥手包络开始，0.35 秒后再点『打个盹』或『躺下睡会儿』，`trayNap`/`trayLie` 没有取消 `waveUntil`，右臂挥手 IK 与爱心继续带着睡去（`Nap: on` 后仍见 `wave_left=0.88 ... pos=(-0.238,0.863,0.064)`）」的缺陷。现在两个睡眠入口在 `t < waveUntil` 时记 `Wave: cancelled (nap/lie)` 并立即结束挥手包络（沿用 0.50 s IK 淡出收臂），打盹/躺睡照常立即开始、不排队不拒绝。只改壳 `hosts/win-shell/main.cpp` 两处睡眠入口与 `Q版说明.md`，不改模型、不改 `wg3d.dll`、不改 `pet_care.h`、不改挥手 IK/粒子与睡眠姿态曲线；`v3.5.0-qban` ~ `v3.5.44-qban` 原资产保留作历史版本。

## 下载与校验

- 文件：`WhaleGirlQBan_v1.zip`（9,297,249 字节，约 9.29 MB，12 个文件 + 目录条目）
- SHA-256：`e726772d3ce5d6e49f0ed4610c949674de93b61e12c0bb66ad0111fc71c6c32c`
- 校验（Windows PowerShell）：

```powershell
Get-FileHash .\WhaleGirlQBan_v1.zip -Algorithm SHA256
# 输出应为 E726772D3CE5D6E49F0ED4610C949674DE93B61E12C0BB66AD0111FC71C6C32C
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

## 相对 `v3.5.44-qban` 的变化

- **打盹/躺睡开始时已在播放的挥手会带着爱心睡去（只改壳 `hosts/win-shell/main.cpp` 的 `trayNap`/`trayLie` 睡眠入口；`wg3d.dll`、模型与 `pet_care.h` 未变）**：
  - **缺陷**：v3.5.35 已在空投开始时取消正在播放的挥手、v3.5.44 已在转圈/跳跃开始时取消，但先 1016 问候（或摸头/陪玩）启动 `waveUntil` 包络、0.35 s 后发 1025 打盹或 1026 躺睡时，睡眠入口没有取消挥手，右臂 IK 在入睡初约 1 秒仍保持高举、爱心继续播放，且计时会跨入睡眠。
  - **证据**：修复前 `_probe_sleep_during_wave.py`（450×660，`WHALE3D_MULTI_INSTANCE=1`、`WHALE3D_GREET=0`、`WHALE3D_AMBIENT=0`、`WHALE3D_FACE=open`、`WHALE3D_WAVE_TRACE=1`，先 1016 再 0.35 s 后睡眠）。`bug_nap_during_wave_v3544 1025`：`Wave: triggered by tray greet` → `Wave: chain RightArm ready target=(-0.250,0.990,0.097)` → `Nap: on duration=30.0s face=blink`，无取消日志；`Nap: on` 后首条 trace `trace: wave_left=0.88 hand=1 ... pos=1 (-0.238,0.863,0.064)`，下一次 `wave_left=-0.12 ... pos=1 (-0.250,0.852,0.096)`，直到约 1 秒后才落回 y≈0.387；抓帧 `bug_nap_during_wave_v3544_sheet.png`。`bug_lie_during_wave_v3544 1026`：`Lie: on duration=30.0s face=blink` 后才出现 `Wave: finger frame unavailable on this body`，首条 trace `wave_left=0.95 ... pos=1 (-0.238,0.865,0.064)`；抓帧 `bug_lie_during_wave_v3544_sheet.png`。
  - **修复**：`trayNap` 启动打盹的 `else` 分支、`trayLie` 的 `if (startLie)` 分支（覆盖直接躺下与坐睡→侧卧切换）在 `cancelCareFaceForSleep()` 之前各加 `if (t < waveUntil) { waveUntil = t; SDL_Log("Wave: cancelled (nap)"); }`（躺睡为 `(lie)`），沿用既有 0.50 s IK 零权淡出收臂；不排队不拒绝，睡眠照常立即开始。备份 `build\qban_v1\_backup_shell_pre_sleepwave.cpp`（187,592 B）。
  - **正反实测**：修复后 `actions/nap_during_wave_fixed_v3545.log`：`Wave: triggered by tray greet` → `Wave: chain RightArm ready ...` → `Wave: cancelled (nap)` → `Nap: on duration=30.0s face=blink`；`Nap: on` 后首条 trace `wave_left=-0.18 ... pos=1 (-0.277,0.749,0.108)`，下一次 `wave_left=-1.18 ... pos=1 (-0.276,0.397,0.164)`；`SUMMARY triggered=1 cancelled=1 chain=1`。`actions/lie_during_wave_fixed_v3545.log`：`Wave: cancelled (lie)` → `Lie: on duration=30.0s face=blink`（不再延迟出现 `Wave: finger frame unavailable`），首条 trace `wave_left=0.00 ... pos=1 (-0.238,0.864,0.069)`（0.50 s IK 淡出起点），下一次 `wave_left=-1.02 ... pos=1 (-0.276,0.400,0.166)`；`SUMMARY triggered=1 cancelled=1 chain=1`。抓帧 `nap_during_wave_fixed_v3545_sheet.png`、`lie_during_wave_fixed_v3545_sheet.png`（入睡头 0.5 秒属既有 IK 淡出回落过渡）。
  - **回归**：`_probe_ambient_wake.py ambient_wake_reg_v3545` 正常 8 轮打盹/唤醒，`cycles_with_ambient_before_pose_cleared=0`、`post_cycles=8`、`ambient_after_cleared=19`；`_release_e2e.py` 8 场景 `exit=0`（`actions/release_e2e_v3545.txt`）。
  - **成品**：壳 `3,782,290 B / 376EA944C28EBFA3B350021A7F273113DB5AFB7ABDEE29758B0EF273097FA6C4`；`wg3d.dll` 未变 `4,071,156 B / 9563EC14...`；模型未变 `B8D0FB5E...`；演示 GIF 未重录（`2,699,174 B / 2D0FDF11...`）。
- **说明同步**：`Q版说明.md` 顶部壳 SHA、新增 v3.5.45 小节与已知限制条目；压缩包 9,297,249 字节。
- 继续沿用 `v3.5.45-qban` 的打盹/躺睡×已播放挥手边界修复、`v3.5.44-qban` 的转圈/跳跃×已播放挥手边界修复、转圈/跳跃×已播放挥手边界修复、`v3.5.43-qban` 的微行为×唤醒缓出边界修复、`v3.5.42-qban` 的启动问好×拖拽边界修复、`v3.5.41-qban` 的注视×唤醒缓出边界修复、微行为×唤醒缓出边界修复、`v3.5.42-qban` 的启动问好×拖拽边界修复、`v3.5.41-qban` 的注视×唤醒缓出边界修复、`v3.5.40-qban` 的漫步×唤醒缓出边界修复、`v3.5.39-qban` 的漫步×唤醒缓出边界修复、`v3.5.38-qban` 的问候×主动作/唤醒缓出守卫、`v3.5.37-qban` 的唤醒缓出×主动作守卫、`v3.5.36-qban` 的空投×照顾统一拒绝、`v3.5.35-qban` 的挥手×空投取消、`v3.5.34-qban` 的转圈/跳跃×空投双向互斥、`v3.5.33-qban` 的空投×问候修复、`v3.5.32-qban` 的空投坠落途中拒绝转圈/蹦一下、`v3.5.31-qban` 的照顾/环境临时表情窗口打盹/躺睡修复、`v3.5.30-qban` 的转圈重复触发修复、`v3.5.29-qban` 的睡眠注视边界修复、`v3.5.28-qban` 的转圈/跳跃×漫步暂停、`v3.5.27-qban` 的空投×漫步暂停、`v3.5.26-qban` 的全屏自动隐藏×托盘可见性修复、`v3.5.25-qban` 的启动问好低打扰取消不补发、`v3.5.24-qban` 的打盹时仅成功照顾动作唤醒、`v3.5.23-qban` 的空投坠落途中拒绝打盹/躺睡，以及更早的低打扰/轻养成/Toon 逻辑。

## 本版要点

- 全年龄 Q版 3D 鲸鱼女仆，默认窗口 150×220；模型 35,488 三角 / 28 关节 / 408 morph targets。
- 默认 Toon + 1px 描边；低打扰规则（输入区让位、全屏自动隐藏、托盘免打扰开关）；轻养成与托盘菜单。
- 回归：`_release_e2e.py` 8 场景全部 `exit=0`；`_probe_sleep_during_wave.py` 打盹/躺睡×已播放挥手修复前后对照与 `_probe_ambient_wake.py` 唤醒缓出回归通过。
- `whale_girl_qban.wgm` SHA-256：`B8D0FB5E148B837D21B648310ACE080C9EBF6EF420C857BA059C9136D51FED5D`（未变）
- `whale3d.exe` SHA-256：`376EA944C28EBFA3B350021A7F273113DB5AFB7ABDEE29758B0EF273097FA6C4`（3,782,290 字节，本版更新）
- `wg3d.dll` SHA-256：`9563EC140E1843DBB0CBED5E70D6A039593B52970F68496122E216E87D098E0C`（4,071,156 字节，0.168.0，本版未变）
- 尾/裙逐三角碰撞门禁 `GATE: PASS`（模型未变沿用）；动作惯性包络审计按尾链 gain=3.0 沿用 `GATE: PASS`（模型/引擎未变；细节见 `Q版说明.md`）。

## 已知限制

- 未签名，SmartScreen 会提示未知发布者。
- 解压/安装路径请使用纯英文或数字；中文路径下 2D 卡面层清单可能加载失败（核心 3D 与启动问好不受影响）。
- 惊讶未加汗滴/震惊符号/镜头抖动，v3.5.15 加强后的瞪眼 + 抬眉 + O 形张嘴 + 壳层短促 squash/回弹在 150×220 下已明显可辨；全窗平均像素差相对 neutral 仍偏弱（Q 版表现打磨项，非链路缺陷）。
- 坐姿/躺睡打盹是关节姿态 + 壳层变换而非动画 clip；v3.5.25 起 4 秒触发点遇免打扰/输入/全屏则取消本次启动问好并写 `Wave: greeting skipped (low-disturb ...)`，解除后不再补发；v3.5.26 起全屏自动隐藏期间点托盘显示/隐藏不会再把 `visible_` 改成 false；v3.5.27 起空投坠落整段暂停自动漫步与环境微动作；v3.5.28 起自动漫步期间点转圈/蹦一下会整段暂停漫步并淡出步态、保持原地，结束后恢复；v3.5.29 起坐姿打盹/躺睡期间鼠标移入或残留环境注视不再让头部跟随，唤醒后恢复；v3.5.30 起旋转中再次点「转个圈」记 `Spin: ignored (busy)`，当前旋转结束后再点可正常开始（与「蹦一下」一致）；v3.5.31 起照顾/环境临时表情窗口内点「打个盹」/「躺下睡会儿」不再被 `ignored (busy)`，会立即取消临时表情入睡并在唤醒后恢复原基础表情；v3.5.32 起空投坠落途中点「转个圈」/「蹦一下」记 `ignored (busy)`，落地后再点正常执行；v3.5.33 起空投坠落途中点「打个招呼」记 `Greet: ignored (busy)`，启动 4 秒问好撞上坠落记 `Wave: greeting skipped (dropping)` 并取消，落地后再点正常执行；v3.5.34 起转圈/跳跃进行中点「空投下来」记 `Drop: ignored (busy)` 并丢弃本次请求，动作结束后再点正常执行；v3.5.35 起空投开始时若已有挥手包络在播放，记 `Wave: cancelled (drop)` 并立即结束挥手（沿用 0.50 s IK 淡出收臂），空投仍正常执行，落地后再问候正常；v3.5.36 起空投请求排队或坠落进行中点喂食/洗澡/陪玩/打工/换性格统一记 `Care: ignored (busy)`，不扣金币/冷却、不写存档、不冒粒子不改表情，落地后再点正常执行；v3.5.37 起点醒后的 0.28 s 姿态缓出窗口内点「转个圈」/「蹦一下」/「空投下来」分别记 `Spin/Jump/Drop: ignored (waking)`，缓出结束后重试正常执行（睡眠进行中点这些动作仍即时清除姿态正常执行）；v3.5.38 起转圈或跳跃进行中点「打个招呼」记 `Greet: ignored (busy)`、点醒后 0.28 s 姿态缓出内点「打个招呼」记 `Greet: ignored (waking)`，启动约 4 秒自动问好撞转圈/跳跃记 `Wave: greeting skipped (busy)`、撞唤醒缓出记 `Wave: greeting skipped (waking)`，动作结束后再点「打个招呼」正常执行（睡眠进行中点「打个招呼」仍先缓出唤醒再挥手）；v3.5.39 起转圈或跳跃进行中真实鼠标点击头部记 `Pat: ignored (busy)`、点醒后 0.28 s 姿态缓出内点击坐姿头部记 `Pat: ignored (waking)`，不再冒爱心、触发挥手或写入摸头数值；动作结束后再摸头正常（睡眠中点击仍先唤醒并摸头）；v3.5.40 起打盹/躺睡及点醒后 0.28 s 姿态缓出（`napPoseBlend > 0.0f`）期间自动漫步保持暂停，窗口不再在坐姿缓出时横向滑行、步态不再爬升，缓出结束 `NapPose: self joint overrides cleared` 后自动恢复漫步；v3.5.41 起打盹/躺睡及点醒后 0.28 s 姿态缓出（`napPoseBlend > 0.0f`）期间鼠标注视与环境注视保持关闭（`look: active=0 weight=0.00`），不再在仍盘腿坐姿时提前转头跟随指针，缓出结束后恢复正常跟随；v3.5.42 起启动约 4 秒的一次性自动问好若正好撞上主人按住拖动，记 `Wave: greeting skipped (dragging)` 并取消本次问好，不再在手里挥手或冒爱心，放下后不延迟补发；普通不拖拽启动仍正常问好；v3.5.43 起打盹/躺睡被叫醒后的 0.28 s 姿态缓出（`napPoseBlend > 0.0f`）期间环境微行为暂停调度，不再在仍盘腿淡出时切 `smile`、设置侧看计时或施加冲量，缓出结束后 `Ambient:` 照常触发；v3.5.44 起在挥手包络（托盘问候/摸头/陪玩）尚未结束时点「转个圈」或「蹦一下」，立即记 `Wave: cancelled (spin/jump)` 结束挥手包络并沿用 0.50 s IK 淡出收臂，转圈/跳跃照常执行，动作结束后再问候正常；v3.5.45 起在挥手包络尚未结束时点「打个盹」或「躺下睡会儿」，立即记 `Wave: cancelled (nap/lie)` 结束挥手包络并沿用 0.50 s IK 淡出收臂，打盹/躺睡照常立即开始；托盘双击隐藏态会短暂显示后再隐藏（最终保持原可见状态）、顶部边缘空投因无坠落空间会立即落地；仅验证 150×220 与 450×660。
- 转圈/跳跃的惯性覆盖引擎现成的 3 条弹簧链（尾巴与左右发束），v3.5.16 起尾链运动增益 `3.0`、发束 `1.0`；**裙体本身没有独立弹簧骨**；惯性由虚拟位移折算，不是真实物理角速度积分；水环/气泡为应用层 2D billboard 粒子。
- 许可：Q版应用层为 PolyForm Noncommercial 1.0.0（source-available，非 OSI 开源）；3D 引擎 `wg3d.dll` 为私有专有组件；角色与美术资产仅限个人非商业使用。历史 `main` 分支为 MIT 归档，不适用于本 Q版包。