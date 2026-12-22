# 鲸鱼娘 Q版 3D 桌宠 v1（`v3.5.41-qban` · Pre-release）

> 全年龄 Q版 3D 鲸鱼女仆；Pre-release 测试版，**未签名**。本版是「深挖bug」鼠标注视×唤醒缓出边界修复：修复「打盹/躺睡被点醒后 0.28 s 坐姿缓出期间，鼠标本就在窗口内（或残留环境注视未过期）时注视权重提前恢复，角色还盘腿坐着、眼睛刚睁开就转头追随指针」的缺陷。现在 `gazeSuppressed = napping || napPoseBlend > 0.0f` 同时作用于鼠标注视与环境注视，整个缓出窗口内 `look: active=0 weight=0.00`，`NapPose: self joint overrides cleared` 后才恢复正常跟随。只改壳 `hosts/win-shell/main.cpp` 两处条件与 `Q版说明.md`，不改模型、不改 `wg3d.dll`、不改 `pet_care.h`、不改转圈/跳跃/空投/睡眠/照顾/低打扰/漫步逻辑；`v3.5.0-qban` ~ `v3.5.40-qban` 原资产保留作历史版本。

## 下载与校验

- 文件：`WhaleGirlQBan_v1.zip`（9,293,942 字节，约 9.29 MB，12 个文件 + 目录条目）
- SHA-256：`e45e05771945dcf71c121be87578075e2bb6bd4421847fdb3c1f9443fb55618e`
- 校验（Windows PowerShell）：

```powershell
Get-FileHash .\WhaleGirlQBan_v1.zip -Algorithm SHA256
# 输出应为 E45E05771945DCF71C121BE87578075E2BB6BD4421847FDB3C1F9443FB55618E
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

## 相对 `v3.5.40-qban` 的变化

- **唤醒缓出 0.28 s 内鼠标/环境注视提前恢复（只改壳 `hosts/win-shell/main.cpp` 的注视条件；`wg3d.dll`、模型与 `pet_care.h` 未变）**：
  - **缺陷**：v3.5.29 起睡眠期间不跟随鼠标，但 `targetWeight` 与环境注视条件只检查 `!napping`；点醒走 `poseOut=blend` 时 `napping` 立即为 false、`napPoseBlend` 仍在 1→0 的 0.28 s 缓出，鼠标若在窗口内（或残留环境注视）则 `targetWeight` 立即回到 0.55，`cursorGazeWeight` 以 6/s 爬升，头部在仍盘腿坐姿时提前转动。
  - **证据**：修复前 `_probe_wake_gaze.py bug_wake_gaze_v3540`（450×660，`WHALE3D_GAZE_TRACE=1`、`WHALE3D_LOOKAT_TRACE=1`、`WHALE3D_NAP_SECONDS=30`，指针停在窗口右上角 `(1780,500)`，6 轮托盘 1025 打盹 0.85 s 后唤醒）6 轮中 2 轮采样落在缓出内：第 1 轮 `Nap: off reason=tray elapsed=1.0s poseOut=blend` → `look: active=1 weight=0.44 gaze=(0.75,0.85) layer=0.00` → `NapPose: self joint overrides cleared`；第 4 轮 `Nap: off ...` → `gaze: ... rel=(0.75,0.85) at=0.44` → `look: active=1 weight=0.44` → `cleared`；清醒基线 `look: active=1 weight=0.55`，睡眠中 `look: active=0 weight=0.00`。抓帧 `bug_wake_gaze_v3540_sheet.png` 第 4 格（唤醒约 50 ms）仍盘腿坐、Z 未散尽。
  - **修复**：引入 `const bool gazeSuppressed = napping || napPoseBlend > 0.0f;`，同时用于 `targetWeight = (inside && !dragging && !quietNow && !gazeSuppressed) ? 0.55f : 0.0f;` 与环境注视条件 `!quietNow && !inside && !dragging && !gazeSuppressed && t < ambientLookUntil`；缓出结束 `NapPose: self joint overrides cleared` 后重新跟随。备份 `build\qban_v1\_backup_shell_pre_wakegaze.cpp`（186,006 B）；仅改壳层（+5 / -2 行）。
  - **正反实测**：修复后 `actions/wake_gaze_fixed_v3541.log` 同 6 轮：6/6 轮缓出窗口内无 `look: active=1`、无 `gaze ... at>0.02`；第 1 轮 `Nap: off ... poseOut=blend` → `look: active=0 weight=0.00` → `cleared`；缓出后 `gaze: ... at=0.54` → `look: active=1 weight=0.54`；清醒基线 `look: active=1 weight=0.55`。回归 `_probe_nap_gaze.py nap_gaze_reg_v3541` 睡眠中 `look: active=0 weight=0.00`、唤醒 `cleared` 后 `active=1 weight=0.50`；`_probe_wake_wander.py wake_wander_reg_v3541` 漫步仍 `cleared` 后才 `paused=0`、缓出内 `dx=0`；`_release_e2e.py` 8 场景 `exit=0`（`actions/release_e2e_v3541.txt`，`actions_release/summary.json` 8 键）。
  - **成品**：壳 `3,781,266 B / 9173F9D15353BB4507767BB99627F5CA43B40E34C147A5B0CF11BFBADA26388A`；`wg3d.dll` 未变 `4,071,156 B / 9563EC14...`；模型未变 `B8D0FB5E...`；演示 GIF 未重录（128 帧 / 7.8 s / `2,699,174 B / 2D0FDF11...`）。
- **说明同步**：`Q版说明.md` 顶部壳 SHA、新增 v3.5.41 小节与已知限制条目；压缩包 9,293,942 字节。
- 继续沿用 `v3.5.40-qban` 的漫步×唤醒缓出边界修复、`v3.5.39-qban` 的漫步×唤醒缓出边界修复、`v3.5.38-qban` 的问候×主动作/唤醒缓出守卫、`v3.5.37-qban` 的唤醒缓出×主动作守卫、`v3.5.36-qban` 的空投×照顾统一拒绝、`v3.5.35-qban` 的挥手×空投取消、`v3.5.34-qban` 的转圈/跳跃×空投双向互斥、`v3.5.33-qban` 的空投×问候修复、`v3.5.32-qban` 的空投坠落途中拒绝转圈/蹦一下、`v3.5.31-qban` 的照顾/环境临时表情窗口打盹/躺睡修复、`v3.5.30-qban` 的转圈重复触发修复、`v3.5.29-qban` 的睡眠注视边界修复、`v3.5.28-qban` 的转圈/跳跃×漫步暂停、`v3.5.27-qban` 的空投×漫步暂停、`v3.5.26-qban` 的全屏自动隐藏×托盘可见性修复、`v3.5.25-qban` 的启动问好低打扰取消不补发、`v3.5.24-qban` 的打盹时仅成功照顾动作唤醒、`v3.5.23-qban` 的空投坠落途中拒绝打盹/躺睡，以及更早的低打扰/轻养成/Toon 逻辑。

## 本版要点

- 全年龄 Q版 3D 鲸鱼女仆，默认窗口 150×220；模型 35,488 三角 / 28 关节 / 408 morph targets。
- 默认 Toon + 1px 描边；低打扰规则（输入区让位、全屏自动隐藏、托盘免打扰开关）；轻养成与托盘菜单。
- 回归：`_release_e2e.py` 8 场景全部 `exit=0`；`_probe_wake_gaze.py` 注视×唤醒缓出修复前后对照通过。
- `whale_girl_qban.wgm` SHA-256：`B8D0FB5E148B837D21B648310ACE080C9EBF6EF420C857BA059C9136D51FED5D`（未变）
- `whale3d.exe` SHA-256：`9173F9D15353BB4507767BB99627F5CA43B40E34C147A5B0CF11BFBADA26388A`（3,781,266 字节，本版更新）
- `wg3d.dll` SHA-256：`9563EC140E1843DBB0CBED5E70D6A039593B52970F68496122E216E87D098E0C`（4,071,156 字节，0.168.0，本版未变）
- 尾/裙逐三角碰撞门禁 `GATE: PASS`（模型未变沿用）；动作惯性包络审计按尾链 gain=3.0 沿用 `GATE: PASS`（模型/引擎未变；细节见 `Q版说明.md`）。

## 已知限制

- 未签名，SmartScreen 会提示未知发布者。
- 解压/安装路径请使用纯英文或数字；中文路径下 2D 卡面层清单可能加载失败（核心 3D 与启动问好不受影响）。
- 惊讶未加汗滴/震惊符号/镜头抖动，v3.5.15 加强后的瞪眼 + 抬眉 + O 形张嘴 + 壳层短促 squash/回弹在 150×220 下已明显可辨；全窗平均像素差相对 neutral 仍偏弱（Q 版表现打磨项，非链路缺陷）。
- 坐姿/躺睡打盹是关节姿态 + 壳层变换而非动画 clip；v3.5.25 起 4 秒触发点遇免打扰/输入/全屏则取消本次启动问好并写 `Wave: greeting skipped (low-disturb ...)`，解除后不再补发；v3.5.26 起全屏自动隐藏期间点托盘显示/隐藏不会再把 `visible_` 改成 false；v3.5.27 起空投坠落整段暂停自动漫步与环境微动作；v3.5.28 起自动漫步期间点转圈/蹦一下会整段暂停漫步并淡出步态、保持原地，结束后恢复；v3.5.29 起坐姿打盹/躺睡期间鼠标移入或残留环境注视不再让头部跟随，唤醒后恢复；v3.5.30 起旋转中再次点「转个圈」记 `Spin: ignored (busy)`，当前旋转结束后再点可正常开始（与「蹦一下」一致）；v3.5.31 起照顾/环境临时表情窗口内点「打个盹」/「躺下睡会儿」不再被 `ignored (busy)`，会立即取消临时表情入睡并在唤醒后恢复原基础表情；v3.5.32 起空投坠落途中点「转个圈」/「蹦一下」记 `ignored (busy)`，落地后再点正常执行；v3.5.33 起空投坠落途中点「打个招呼」记 `Greet: ignored (busy)`，启动 4 秒问好撞上坠落记 `Wave: greeting skipped (dropping)` 并取消，落地后再点正常执行；v3.5.34 起转圈/跳跃进行中点「空投下来」记 `Drop: ignored (busy)` 并丢弃本次请求，动作结束后再点正常执行；v3.5.35 起空投开始时若已有挥手包络在播放，记 `Wave: cancelled (drop)` 并立即结束挥手（沿用 0.50 s IK 淡出收臂），空投仍正常执行，落地后再问候正常；v3.5.36 起空投请求排队或坠落进行中点喂食/洗澡/陪玩/打工/换性格统一记 `Care: ignored (busy)`，不扣金币/冷却、不写存档、不冒粒子不改表情，落地后再点正常执行；v3.5.37 起点醒后的 0.28 s 姿态缓出窗口内点「转个圈」/「蹦一下」/「空投下来」分别记 `Spin/Jump/Drop: ignored (waking)`，缓出结束后重试正常执行（睡眠进行中点这些动作仍即时清除姿态正常执行）；v3.5.38 起转圈或跳跃进行中点「打个招呼」记 `Greet: ignored (busy)`、点醒后 0.28 s 姿态缓出内点「打个招呼」记 `Greet: ignored (waking)`，启动约 4 秒自动问好撞转圈/跳跃记 `Wave: greeting skipped (busy)`、撞唤醒缓出记 `Wave: greeting skipped (waking)`，动作结束后再点「打个招呼」正常执行（睡眠进行中点「打个招呼」仍先缓出唤醒再挥手）；v3.5.39 起转圈或跳跃进行中真实鼠标点击头部记 `Pat: ignored (busy)`、点醒后 0.28 s 姿态缓出内点击坐姿头部记 `Pat: ignored (waking)`，不再冒爱心、触发挥手或写入摸头数值；动作结束后再摸头正常（睡眠中点击仍先唤醒并摸头）；v3.5.40 起打盹/躺睡及点醒后 0.28 s 姿态缓出（`napPoseBlend > 0.0f`）期间自动漫步保持暂停，窗口不再在坐姿缓出时横向滑行、步态不再爬升，缓出结束 `NapPose: self joint overrides cleared` 后自动恢复漫步；v3.5.41 起打盹/躺睡及点醒后 0.28 s 姿态缓出（`napPoseBlend > 0.0f`）期间鼠标注视与环境注视保持关闭（`look: active=0 weight=0.00`），不再在仍盘腿坐姿时提前转头跟随指针，缓出结束后恢复正常跟随；托盘双击隐藏态会短暂显示后再隐藏（最终保持原可见状态）、顶部边缘空投因无坠落空间会立即落地；仅验证 150×220 与 450×660。
- 转圈/跳跃的惯性覆盖引擎现成的 3 条弹簧链（尾巴与左右发束），v3.5.16 起尾链运动增益 `3.0`、发束 `1.0`；**裙体本身没有独立弹簧骨**；惯性由虚拟位移折算，不是真实物理角速度积分；水环/气泡为应用层 2D billboard 粒子。
- 许可：Q版应用层为 PolyForm Noncommercial 1.0.0（source-available，非 OSI 开源）；3D 引擎 `wg3d.dll` 为私有专有组件；角色与美术资产仅限个人非商业使用。历史 `main` 分支为 MIT 归档，不适用于本 Q版包。