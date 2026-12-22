# 鲸鱼娘 Q版 3D 桌宠 v1（`v3.5.44-qban` · Pre-release）

> 全年龄 Q版 3D 鲸鱼女仆；Pre-release 测试版，**未签名**。本版是「深挖bug」转圈/跳跃×已播放挥手边界修复：修复「先托盘问候/摸头让挥手包络开始，0.35 秒后再点『转个圈』或『蹦一下』，`traySpin`/`trayJump` 没有取消 `waveUntil`，右臂挥手 IK 与爱心继续穿过旋转/跳跃」的缺陷。现在两个动作入口在 `t < waveUntil` 时记 `Wave: cancelled (spin/jump)` 并立即结束挥手包络（沿用 0.50 s IK 淡出收臂），动作照常执行、不排队不拒绝，动作结束后再问候正常。只改壳 `hosts/win-shell/main.cpp` 两处动作入口与 `Q版说明.md`，不改模型、不改 `wg3d.dll`、不改 `pet_care.h`、不改挥手 IK/粒子与旋转/跳跃曲线；`v3.5.0-qban` ~ `v3.5.43-qban` 原资产保留作历史版本。

## 下载与校验

- 文件：`WhaleGirlQBan_v1.zip`（9,297,252 字节，约 9.29 MB，12 个文件 + 目录条目）
- SHA-256：`28bd27a4a9d1f98c5bf4ad66948e8b596324bda24b96f3c2d8c626076962c257`
- 校验（Windows PowerShell）：

```powershell
Get-FileHash .\WhaleGirlQBan_v1.zip -Algorithm SHA256
# 输出应为 28BD27A4A9D1F98C5BF4AD66948E8B596324BDA24B96F3C2D8C626076962C257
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

## 相对 `v3.5.43-qban` 的变化

- **转圈/跳跃开始时已在播放的挥手会继续转着/跳着挥手（只改壳 `hosts/win-shell/main.cpp` 的 `traySpin`/`trayJump` 入口；`wg3d.dll`、模型与 `pet_care.h` 未变）**：
  - **缺陷**：v3.5.35 已在空投开始时取消正在播放的挥手、v3.5.38 已在转圈/跳跃中拒绝新问候，但反方向未处理：先 1016 问候（或摸头/陪玩）启动 `waveUntil` 包络，0.35 s 后发 1023 转圈或 1024 跳跃，没有取消挥手，右臂 IK 与爱心贯穿旋转/跳跃。
  - **证据**：修复前 `_probe_action_during_wave.py`（450×660，`WHALE3D_MULTI_INSTANCE=1`、`WHALE3D_FACE=open`、`WHALE3D_WAVE_TRACE=1`、`WHALE3D_SPIN_TRACE=1`、`WHALE3D_JUMP_TRACE=1`，先 1016 再 0.35 s 后动作）。`bug_spin_during_wave_v3543 1023`：`Wave: triggered by tray greet` → `Wave: chain RightArm ready target=(-0.250,0.990,0.098)` → `Spin: start duration=1.25s`，`Spin: trace u=0.32` 时 `trace: wave_left=0.83 ... pos=1 (-0.237,0.864,0.065)`（静止位 y≈0.396），无取消日志；`bug_jump_during_wave_v3543 1024`：`Jump: start duration=0.78s` 后 `Jump: trace u=0.34 hop=0.107` 时 `trace: wave_left=0.97 ... pos=1 (-0.238,0.863,0.064)`；抓帧 `bug_spin_during_wave_v3543_sheet.png`、`bug_jump_during_wave_v3543_sheet.png`。
  - **修复**：`traySpin` 与 `trayJump` 允许分支、在 `endNap` 之前各增加 `if (t < waveUntil) { waveUntil = t; SDL_Log("Wave: cancelled (spin)"); }`（跳跃为 `(jump)`），沿用既有 0.50 s IK 零权淡出收臂；不排队不拒绝，动作照常执行。备份 `build\qban_v1\_backup_shell_pre_actionwave.cpp`（186,883 B）。
  - **正反实测**：修复后 `actions/spin_during_wave_fixed_v3544.log`：`Wave: triggered by tray greet` → `Wave: chain RightArm ready ...` → `Wave: cancelled (spin)` → `Spin: start duration=1.25s`；`Spin: trace u=0.33` 时 `wave_left=-0.42 ... pos=1 (-0.379,0.416,0.051)`，动作结束 0.8 s 后重发 1016 仍正常 `Wave: triggered by tray greet` + 新 chain，`SUMMARY triggered=2 cancelled=1 chain=2`。`actions/jump_during_wave_fixed_v3544.log`：`Wave: cancelled (jump)` → `Jump: start duration=0.78s`，`Jump: trace u=0.51` 时 `wave_left=-0.40 ... pos=1 (-0.377,0.426,0.052)`，落地后重试正常，`SUMMARY triggered=2 cancelled=1 chain=2`。抓帧 `spin_during_wave_fixed_v3544_sheet.png`、`jump_during_wave_fixed_v3544_sheet.png`（动作最初约 0.5 s 属既有 IK 淡出回落过渡）。
  - **回归**：`_probe_greet_action.py greet_spin_reg_v3544 1023` 与 `greet_jump_reg_v3544 1024` 动作中问候仍 `Greet: ignored (busy)`、结束后重试正常 `Wave: triggered by tray greet`；`_probe_ambient_wake.py ambient_wake_reg_v3544` 唤醒缓出期间 `cycles_with_ambient_before_pose_cleared=0`；`_release_e2e.py` 8 场景 `exit=0`（`actions/release_e2e_v3544.txt`，`actions_release/summary.json` 8 键）。
  - **成品**：壳 `3,782,290 B / 51C2BF4550B67C929BD703ED0E3554FDE63E0122672F014065EF8D439DD26B7A`；`wg3d.dll` 未变 `4,071,156 B / 9563EC14...`；模型未变 `B8D0FB5E...`；演示 GIF 未重录（`2,699,174 B / 2D0FDF11...`）。
- **说明同步**：`Q版说明.md` 顶部壳 SHA、新增 v3.5.44 小节与已知限制条目；压缩包 9,297,252 字节。
- 继续沿用 `v3.5.44-qban` 的转圈/跳跃×已播放挥手边界修复、`v3.5.43-qban` 的微行为×唤醒缓出边界修复、`v3.5.42-qban` 的启动问好×拖拽边界修复、`v3.5.41-qban` 的注视×唤醒缓出边界修复、微行为×唤醒缓出边界修复、`v3.5.42-qban` 的启动问好×拖拽边界修复、`v3.5.41-qban` 的注视×唤醒缓出边界修复、`v3.5.40-qban` 的漫步×唤醒缓出边界修复、`v3.5.39-qban` 的漫步×唤醒缓出边界修复、`v3.5.38-qban` 的问候×主动作/唤醒缓出守卫、`v3.5.37-qban` 的唤醒缓出×主动作守卫、`v3.5.36-qban` 的空投×照顾统一拒绝、`v3.5.35-qban` 的挥手×空投取消、`v3.5.34-qban` 的转圈/跳跃×空投双向互斥、`v3.5.33-qban` 的空投×问候修复、`v3.5.32-qban` 的空投坠落途中拒绝转圈/蹦一下、`v3.5.31-qban` 的照顾/环境临时表情窗口打盹/躺睡修复、`v3.5.30-qban` 的转圈重复触发修复、`v3.5.29-qban` 的睡眠注视边界修复、`v3.5.28-qban` 的转圈/跳跃×漫步暂停、`v3.5.27-qban` 的空投×漫步暂停、`v3.5.26-qban` 的全屏自动隐藏×托盘可见性修复、`v3.5.25-qban` 的启动问好低打扰取消不补发、`v3.5.24-qban` 的打盹时仅成功照顾动作唤醒、`v3.5.23-qban` 的空投坠落途中拒绝打盹/躺睡，以及更早的低打扰/轻养成/Toon 逻辑。

## 本版要点

- 全年龄 Q版 3D 鲸鱼女仆，默认窗口 150×220；模型 35,488 三角 / 28 关节 / 408 morph targets。
- 默认 Toon + 1px 描边；低打扰规则（输入区让位、全屏自动隐藏、托盘免打扰开关）；轻养成与托盘菜单。
- 回归：`_release_e2e.py` 8 场景全部 `exit=0`；`_probe_action_during_wave.py` 转圈/跳跃×已播放挥手修复前后对照、`_probe_greet_action.py` 动作中问候回归与 `_probe_ambient_wake.py` 微行为×唤醒缓出回归通过。
- `whale_girl_qban.wgm` SHA-256：`B8D0FB5E148B837D21B648310ACE080C9EBF6EF420C857BA059C9136D51FED5D`（未变）
- `whale3d.exe` SHA-256：`51C2BF4550B67C929BD703ED0E3554FDE63E0122672F014065EF8D439DD26B7A`（3,781,266 字节，本版更新）
- `wg3d.dll` SHA-256：`9563EC140E1843DBB0CBED5E70D6A039593B52970F68496122E216E87D098E0C`（4,071,156 字节，0.168.0，本版未变）
- 尾/裙逐三角碰撞门禁 `GATE: PASS`（模型未变沿用）；动作惯性包络审计按尾链 gain=3.0 沿用 `GATE: PASS`（模型/引擎未变；细节见 `Q版说明.md`）。

## 已知限制

- 未签名，SmartScreen 会提示未知发布者。
- 解压/安装路径请使用纯英文或数字；中文路径下 2D 卡面层清单可能加载失败（核心 3D 与启动问好不受影响）。
- 惊讶未加汗滴/震惊符号/镜头抖动，v3.5.15 加强后的瞪眼 + 抬眉 + O 形张嘴 + 壳层短促 squash/回弹在 150×220 下已明显可辨；全窗平均像素差相对 neutral 仍偏弱（Q 版表现打磨项，非链路缺陷）。
- 坐姿/躺睡打盹是关节姿态 + 壳层变换而非动画 clip；v3.5.25 起 4 秒触发点遇免打扰/输入/全屏则取消本次启动问好并写 `Wave: greeting skipped (low-disturb ...)`，解除后不再补发；v3.5.26 起全屏自动隐藏期间点托盘显示/隐藏不会再把 `visible_` 改成 false；v3.5.27 起空投坠落整段暂停自动漫步与环境微动作；v3.5.28 起自动漫步期间点转圈/蹦一下会整段暂停漫步并淡出步态、保持原地，结束后恢复；v3.5.29 起坐姿打盹/躺睡期间鼠标移入或残留环境注视不再让头部跟随，唤醒后恢复；v3.5.30 起旋转中再次点「转个圈」记 `Spin: ignored (busy)`，当前旋转结束后再点可正常开始（与「蹦一下」一致）；v3.5.31 起照顾/环境临时表情窗口内点「打个盹」/「躺下睡会儿」不再被 `ignored (busy)`，会立即取消临时表情入睡并在唤醒后恢复原基础表情；v3.5.32 起空投坠落途中点「转个圈」/「蹦一下」记 `ignored (busy)`，落地后再点正常执行；v3.5.33 起空投坠落途中点「打个招呼」记 `Greet: ignored (busy)`，启动 4 秒问好撞上坠落记 `Wave: greeting skipped (dropping)` 并取消，落地后再点正常执行；v3.5.34 起转圈/跳跃进行中点「空投下来」记 `Drop: ignored (busy)` 并丢弃本次请求，动作结束后再点正常执行；v3.5.35 起空投开始时若已有挥手包络在播放，记 `Wave: cancelled (drop)` 并立即结束挥手（沿用 0.50 s IK 淡出收臂），空投仍正常执行，落地后再问候正常；v3.5.36 起空投请求排队或坠落进行中点喂食/洗澡/陪玩/打工/换性格统一记 `Care: ignored (busy)`，不扣金币/冷却、不写存档、不冒粒子不改表情，落地后再点正常执行；v3.5.37 起点醒后的 0.28 s 姿态缓出窗口内点「转个圈」/「蹦一下」/「空投下来」分别记 `Spin/Jump/Drop: ignored (waking)`，缓出结束后重试正常执行（睡眠进行中点这些动作仍即时清除姿态正常执行）；v3.5.38 起转圈或跳跃进行中点「打个招呼」记 `Greet: ignored (busy)`、点醒后 0.28 s 姿态缓出内点「打个招呼」记 `Greet: ignored (waking)`，启动约 4 秒自动问好撞转圈/跳跃记 `Wave: greeting skipped (busy)`、撞唤醒缓出记 `Wave: greeting skipped (waking)`，动作结束后再点「打个招呼」正常执行（睡眠进行中点「打个招呼」仍先缓出唤醒再挥手）；v3.5.39 起转圈或跳跃进行中真实鼠标点击头部记 `Pat: ignored (busy)`、点醒后 0.28 s 姿态缓出内点击坐姿头部记 `Pat: ignored (waking)`，不再冒爱心、触发挥手或写入摸头数值；动作结束后再摸头正常（睡眠中点击仍先唤醒并摸头）；v3.5.40 起打盹/躺睡及点醒后 0.28 s 姿态缓出（`napPoseBlend > 0.0f`）期间自动漫步保持暂停，窗口不再在坐姿缓出时横向滑行、步态不再爬升，缓出结束 `NapPose: self joint overrides cleared` 后自动恢复漫步；v3.5.41 起打盹/躺睡及点醒后 0.28 s 姿态缓出（`napPoseBlend > 0.0f`）期间鼠标注视与环境注视保持关闭（`look: active=0 weight=0.00`），不再在仍盘腿坐姿时提前转头跟随指针，缓出结束后恢复正常跟随；v3.5.42 起启动约 4 秒的一次性自动问好若正好撞上主人按住拖动，记 `Wave: greeting skipped (dragging)` 并取消本次问好，不再在手里挥手或冒爱心，放下后不延迟补发；普通不拖拽启动仍正常问好；v3.5.43 起打盹/躺睡被叫醒后的 0.28 s 姿态缓出（`napPoseBlend > 0.0f`）期间环境微行为暂停调度，不再在仍盘腿淡出时切 `smile`、设置侧看计时或施加冲量，缓出结束后 `Ambient:` 照常触发；v3.5.44 起在挥手包络（托盘问候/摸头/陪玩）尚未结束时点「转个圈」或「蹦一下」，立即记 `Wave: cancelled (spin/jump)` 结束挥手包络并沿用 0.50 s IK 淡出收臂，转圈/跳跃照常执行，动作结束后再问候正常；托盘双击隐藏态会短暂显示后再隐藏（最终保持原可见状态）、顶部边缘空投因无坠落空间会立即落地；仅验证 150×220 与 450×660。
- 转圈/跳跃的惯性覆盖引擎现成的 3 条弹簧链（尾巴与左右发束），v3.5.16 起尾链运动增益 `3.0`、发束 `1.0`；**裙体本身没有独立弹簧骨**；惯性由虚拟位移折算，不是真实物理角速度积分；水环/气泡为应用层 2D billboard 粒子。
- 许可：Q版应用层为 PolyForm Noncommercial 1.0.0（source-available，非 OSI 开源）；3D 引擎 `wg3d.dll` 为私有专有组件；角色与美术资产仅限个人非商业使用。历史 `main` 分支为 MIT 归档，不适用于本 Q版包。