# 鲸鱼娘 Q版 3D 桌宠 v1（`v3.5.51-qban` · Pre-release）

> 全年龄 Q版 3D 鲸鱼女仆；Pre-release 测试版，**未签名**。本版是「深挖bug」睡眠中非头部身体点击×唤醒缓出边界修复：v3.5.48/49/50 已依次关闭睡眠中托盘问候、头部点击与成功照顾在 0.28 秒缓出内提前冒爱心/表情/挥手，但 `pick` 块对非头部身体点击仍走即时分支，睡眠中或唤醒缓出内点中身体（`kind=body`）会立刻 `fx.spawnBurst(...Circle,5)`；抓帧可见盘腿 Z 未散时身上已冒 5 颗黄色 Circle。现在 `!head && (napping || napPoseBlend > 0.0f)` 只记 `pick:` 日志与 `Tap: deferred (waking)` 并置 `wakeBodyPending`，仍照常唤醒（`Nap: off reason=click ... poseOut=blend`），等 `napPoseBlend` 降到 0、日志 `NapPose: self joint overrides cleared` 后再 `Tap: visuals resumed` 并冒 5 颗 Circle；缓出期间若拖拽则记 `Tap: cancelled (busy)` 不补发。头部点击、睡眠中成功照顾、托盘问候与清醒身体点击保持不变。只改壳 `hosts/win-shell/main.cpp` 与文档，不改模型、`wg3d.dll`、`pet_care.h`；`v3.5.0-qban` ~ `v3.5.50-qban` 原资产保留作历史版本。

## 下载与校验

- 文件：`WhaleGirlQBan_v1.zip`（9,308,585 字节，约 9.29 MB，12 个文件 + 目录条目）
- SHA-256：`c3e9ec82373db115e650421e690a536d8fb717913052f1953dad53cc11c2de78`
- 校验（Windows PowerShell）：

```powershell
Get-FileHash .\WhaleGirlQBan_v1.zip -Algorithm SHA256
# 输出应为 C3E9EC82373DB115E650421E690A536D8FB717913052F1953DAD53CC11C2DE78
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

## 相对 `v3.5.50-qban` 的变化

- **睡眠中/唤醒缓出内非头部身体点击在缓出未完成时就冒 Circle 粒子（只改壳 `hosts/win-shell/main.cpp` 的 `pick` 身体分支与挥手待处理块；`wg3d.dll`、模型与 `pet_care.h` 未变）**：
  - **缺陷**：睡眠中 `napping=true` 点中非头部身体（`picked || headHint` 且 `head=false`）会立刻 `fx.spawnBurst(0, 1.18, -0.06, Circle, 5)`，与同帧末尾 `endNap("click")` 的 0.28 秒缓出并行；清醒后点头部唤醒的缓出窗口内点身体也会立刻冒同样粒子。抓帧可见盘腿 Z 未散时身上已有 5 颗黄色 Circle。
  - **证据**：新增 `_probe_nap_body_fade.py`（450×660，`WHALE3D_MULTI_INSTANCE=1`、`WHALE3D_GREET=0`、`WHALE3D_AMBIENT=0`、`WHALE3D_FACE=open`、`WHALE3D_NAP_SECONDS=30`；1025 打盹 0.9 s 后用 `ClientToScreen` 定位坐姿身体 client `(225,470)` 做 40 ms 真实左键点击；坐标扫描确认 470 命中 `pick: joint=leftShoulder dist=3.336 kind=body`，430 命中头部、500 落在透明区）。修复前 `bug_nap_body_fade_v3550`：37 `pick: joint=leftShoulder dist=3.336 kind=body` → 38 `Nap: off reason=click elapsed=1.1s poseOut=blend` → 42 `NapPose: self joint overrides cleared`，期间无延迟日志；抓帧 `bug_nap_body_fade_v3550_sheet.png`（50 ms 帧盘腿 Z 上方已有黄色 Circle）。
  - **修复**：新增 `bool wakeBodyPending = false;`；`pick` 块 `!head && (napping || napPoseBlend > 0.0f)` 分支只记 `pick:` 日志与 `Tap: deferred (waking)` 并置 pending，跳过即时 `spawnBurst(...Circle,5)`；头部点击走原有 `Pat: deferred (waking)` / `Pat: ignored (waking)` 不变。挥手块内待 `napPoseBlend <= 0.0f` 再处理：又睡回去记 `Tap: cancelled (sleeping)`；空投/转圈/跳跃/拖拽中记 `Tap: cancelled (busy)`；否则记 `Tap: visuals resumed` 并 `spawnBurst(0, 1.18, -0.06, Circle, 5)`。备份 `build\qban_v1\_backup_shell_pre_napbody.cpp`（192,911 B）。
  - **正反实测**：修复后 `actions/nap_body_deferred_v3551.log`：37 `pick: joint=leftShoulder dist=3.336 kind=body` → 38 `Tap: deferred (waking)` → 39 `Nap: off reason=click ... poseOut=blend` → 42 `NapPose: self joint overrides cleared` → 43 `Tap: visuals resumed`；`SUMMARY y=470 pick=37 kind=body off=39 tap_deferred=38 cleared=42 tap_resumed=43 pick_before_cleared=True resumed_before_cleared=False`；抓帧 `nap_body_deferred_v3551_sheet.png`。取消路径 `_probe_nap_body_drag.py`（打盹 → 真实按住坐姿身体后 0.06 s 拖拽并按住过缓出）`nap_body_drag_cancel_v3551`：`pick kind=body` → `Tap: deferred (waking)` → `Nap: off reason=click` → `cleared` → `Tap: cancelled (busy)`，`SUMMARY deferred=True cancelled=True resumed=False ok=True`。
  - **回归**：`_probe_body_awake_reg.py body_awake_reg_v3551` 清醒身体点击仍 `pick: joint=leftShoulder dist=3.271 kind=body` 且无 `Tap:` 延迟日志；`_probe_nap_pat_fade.py nap_pat_reg_v3551` 睡眠头部点击仍 `click_off=39`、`pose_cleared=42`、`wave_trigger=43`、`chain=44`；`_probe_nap_care_fade.py nap_care_reg_v3551 1019` 仍 `care_ok=38` → `nap_off=39` → `deferred=40` → `cleared=41` → `resumed=42` → `chain=44`、`chain_before_cleared=False`；`_release_e2e.py` 8 场景 `exit=0`（`actions/release_e2e_v3551.txt`）。
  - **成品**：壳 `3,788,653 B / B6255C6B27C0B512EC92BBA24C6EE711DF76526C853122F1EC88C89ECFA6EB62`；`wg3d.dll` 未变 `4,071,156 B / 9563EC14...`；模型未变 `B8D0FB5E...`；演示 GIF 未重录（`2,699,174 B / 2D0FDF11...`）。
  - **边界**：只改非头部身体点击的 5 颗 Circle 粒子时机；点击本身仍在按下当下唤醒（`Nap: off reason=click ... poseOut=blend`），`MOUSE_BUTTON_DOWN` 的 `applyImpulse(0.75)` 按压反馈保持既有行为；头部点击、睡眠中成功照顾、托盘问候、清醒身体点击不变；未改 `surprised` 表现、低打扰规则或 `trayNap` 等其他候选；只实测 450×660。
- **说明同步**：`Q版说明.md` 顶部壳 SHA、交互条目、新增 v3.5.51 小节与已知限制条目；压缩包 9,308,585 字节。
- 继续沿用 `v3.5.51-qban` 的睡眠中/唤醒缓出内身体点击×唤醒缓出边界修复、`v3.5.50-qban` 的睡眠中成功照顾×唤醒缓出边界修复、`v3.5.49-qban` 的睡眠中头部点击×唤醒缓出边界修复、`v3.5.48-qban` 的睡眠中托盘问候×唤醒缓出边界修复、`v3.5.47-qban` 的注视压制×环境侧看残留边界修复、`v3.5.46-qban` 的睡前环境侧看残留边界修复、`v3.5.45-qban` 的打盹/躺睡×已播放挥手边界修复、`v3.5.44-qban` 的转圈/跳跃×已播放挥手边界修复、`v3.5.43-qban` 的微行为×唤醒缓出边界修复、`v3.5.42-qban` 的启动问好×拖拽边界修复、`v3.5.41-qban` 的注视×唤醒缓出边界修复、`v3.5.40-qban` 的漫步×唤醒缓出边界修复、`v3.5.39-qban` 的摸头×主动作/唤醒缓出守卫、`v3.5.38-qban` 的问候×主动作/唤醒缓出守卫、`v3.5.37-qban` 的唤醒缓出×主动作守卫、`v3.5.36-qban` 的空投×照顾统一拒绝、`v3.5.35-qban` 的挥手×空投取消、`v3.5.34-qban` 的转圈/跳跃×空投双向互斥、`v3.5.33-qban` 的空投×问候修复、`v3.5.32-qban` 的空投坠落途中拒绝转圈/蹦一下、`v3.5.31-qban` 的照顾/环境临时表情窗口打盹/躺睡修复、`v3.5.30-qban` 的转圈重复触发修复、`v3.5.29-qban` 的睡眠注视边界修复、`v3.5.28-qban` 的转圈/跳跃×漫步暂停、`v3.5.27-qban` 的空投×漫步暂停、`v3.5.26-qban` 的全屏自动隐藏×托盘可见性修复、`v3.5.25-qban` 的启动问好低打扰取消不补发、`v3.5.24-qban` 的打盹时仅成功照顾动作唤醒、`v3.5.23-qban` 的空投坠落途中拒绝打盹/躺睡，以及更早的低打扰/轻养成/Toon 逻辑。

## 本版要点

- 全年龄 Q版 3D 鲸鱼女仆，默认窗口 150×220；模型 35,488 三角 / 28 关节 / 408 morph targets。
- 默认 Toon + 1px 描边；低打扰规则（输入区让位、全屏自动隐藏、托盘免打扰开关）；轻养成与托盘菜单。
- 回归：`_release_e2e.py` 8 场景全部 `exit=0`；`_probe_nap_body_fade.py` 睡眠中身体点击修复前后对照、`_probe_nap_body_drag.py` 拖拽取消待触发 Circle、`_probe_body_awake_reg.py` 清醒身体点击即时反馈回归、`_probe_nap_pat_fade.py` 睡眠头部点击回归与 `_probe_nap_care_fade.py` 睡眠中成功照顾回归通过。
- `whale_girl_qban.wgm` SHA-256：`B8D0FB5E148B837D21B648310ACE080C9EBF6EF420C857BA059C9136D51FED5D`（未变）
- `whale3d.exe` SHA-256：`B6255C6B27C0B512EC92BBA24C6EE711DF76526C853122F1EC88C89ECFA6EB62`（3,788,653 字节，本版更新）
- `wg3d.dll` SHA-256：`9563EC140E1843DBB0CBED5E70D6A039593B52970F68496122E216E87D098E0C`（4,071,156 字节，0.168.0，本版未变）
- 尾/裙逐三角碰撞门禁 `GATE: PASS`（模型未变沿用）；动作惯性包络审计按尾链 gain=3.0 沿用 `GATE: PASS`（模型/引擎未变；细节见 `Q版说明.md`）。

## 已知限制

- 未签名，SmartScreen 会提示未知发布者。
- 解压/安装路径请使用纯英文或数字；中文路径下 2D 卡面层清单可能加载失败（核心 3D 与启动问好不受影响）。
- 惊讶未加汗滴/震惊符号/镜头抖动，v3.5.15 加强后的瞪眼 + 抬眉 + O 形张嘴 + 壳层短促 squash/回弹在 150×220 下已明显可辨；全窗平均像素差相对 neutral 仍偏弱（Q 版表现打磨项，非链路缺陷）。
- 坐姿/躺睡打盹是关节姿态 + 壳层变换而非动画 clip；v3.5.25 起 4 秒触发点遇免打扰/输入/全屏则取消本次启动问好并写 `Wave: greeting skipped (low-disturb ...)`，解除后不再补发；v3.5.26 起全屏自动隐藏期间点托盘显示/隐藏不会再把 `visible_` 改成 false；v3.5.27 起空投坠落整段暂停自动漫步与环境微动作；v3.5.28 起自动漫步期间点转圈/蹦一下会整段暂停漫步并淡出步态、保持原地，结束后恢复；v3.5.29 起坐姿打盹/躺睡期间鼠标移入或残留环境注视不再让头部跟随，唤醒后恢复；v3.5.30 起旋转中再次点「转个圈」记 `Spin: ignored (busy)`，当前旋转结束后再点可正常开始（与「蹦一下」一致）；v3.5.31 起照顾/环境临时表情窗口内点「打个盹」/「躺下睡会儿」不再被 `ignored (busy)`，会立即取消临时表情入睡并在唤醒后恢复原基础表情；v3.5.32 起空投坠落途中点「转个圈」/「蹦一下」记 `ignored (busy)`，落地后再点正常执行；v3.5.33 起空投坠落途中点「打个招呼」记 `Greet: ignored (busy)`，启动 4 秒问好撞上坠落记 `Wave: greeting skipped (dropping)` 并取消，落地后再点正常执行；v3.5.34 起转圈/跳跃进行中点「空投下来」记 `Drop: ignored (busy)` 并丢弃本次请求，动作结束后再点正常执行；v3.5.35 起空投开始时若已有挥手包络在播放，记 `Wave: cancelled (drop)` 并立即结束挥手（沿用 0.50 s IK 淡出收臂），空投仍正常执行，落地后再问候正常；v3.5.36 起空投请求排队或坠落进行中点喂食/洗澡/陪玩/打工/换性格统一记 `Care: ignored (busy)`，不扣金币/冷却、不写存档、不冒粒子不改表情，落地后再点正常执行；v3.5.37 起点醒后的 0.28 s 姿态缓出窗口内点「转个圈」/「蹦一下」/「空投下来」分别记 `Spin/Jump/Drop: ignored (waking)`，缓出结束后重试正常执行（睡眠进行中点这些动作仍即时清除姿态正常执行）；v3.5.38 起转圈或跳跃进行中点「打个招呼」记 `Greet: ignored (busy)`、点醒后 0.28 s 姿态缓出内点「打个招呼」记 `Greet: ignored (waking)`，启动约 4 秒自动问好撞转圈/跳跃记 `Wave: greeting skipped (busy)`、撞唤醒缓出记 `Wave: greeting skipped (waking)`，动作结束后再点「打个招呼」正常执行（睡眠进行中点「打个招呼」仍先缓出唤醒再挥手）；v3.5.39 起转圈或跳跃进行中真实鼠标点击头部记 `Pat: ignored (busy)`、点醒后 0.28 s 姿态缓出内点击坐姿头部记 `Pat: ignored (waking)`，不再冒爱心、触发挥手或写入摸头数值；动作结束后再摸头正常（睡眠中点击仍先唤醒并摸头）；v3.5.40 起打盹/躺睡及点醒后 0.28 s 姿态缓出（`napPoseBlend > 0.0f`）期间自动漫步保持暂停，窗口不再在坐姿缓出时横向滑行、步态不再爬升，缓出结束 `NapPose: self joint overrides cleared` 后自动恢复漫步；v3.5.41 起打盹/躺睡及点醒后 0.28 s 姿态缓出（`napPoseBlend > 0.0f`）期间鼠标注视与环境注视保持关闭（`look: active=0 weight=0.00`），不再在仍盘腿坐姿时提前转头跟随指针，缓出结束后恢复正常跟随；v3.5.42 起启动约 4 秒的一次性自动问好若正好撞上主人按住拖动，记 `Wave: greeting skipped (dragging)` 并取消本次问好，不再在手里挥手或冒爱心，放下后不延迟补发；普通不拖拽启动仍正常问好；v3.5.43 起打盹/躺睡被叫醒后的 0.28 s 姿态缓出（`napPoseBlend > 0.0f`）期间环境微行为暂停调度，不再在仍盘腿淡出时切 `smile`、设置侧看计时或施加冲量，缓出结束后 `Ambient:` 照常触发；v3.5.44 起在挥手包络（托盘问候/摸头/陪玩）尚未结束时点「转个圈」或「蹦一下」，立即记 `Wave: cancelled (spin/jump)` 结束挥手包络并沿用 0.50 s IK 淡出收臂，转圈/跳跃照常执行，动作结束后再问候正常；v3.5.45 起在挥手包络尚未结束时点「打个盹」或「躺下睡会儿」，立即记 `Wave: cancelled (nap/lie)` 结束挥手包络并沿用 0.50 s IK 淡出收臂，打盹/躺睡照常立即开始；v3.5.46 起 `endNap` 醒来时清零睡前 `Ambient: glance` 写入的 `ambientLookUntil`，短打盹后叫醒不再在缓出结束瞬间沿旧方向以满权重（0.55）侧看，醒来后的新环境 glance 与鼠标注视照常生效；v3.5.47 起把 `ambientLookUntil` 清零推广到每帧守卫（`napping || napPoseBlend > 0.0f || dragging || quietNow`），免打扰/全屏/输入区 typing/拖拽解除后也不再沿旧 glance 方向以满权重 0.55 侧看，未被中断的正常环境侧看仍按 2.3 秒窗口生效；v3.5.48 起睡眠中点托盘「打个招呼」先醒来并等 0.28 s 姿态缓出结束后再冒爱心/装挥手 IK（`Greet: deferred (waking)` → `Wave: triggered by tray greet (deferred)`），缓出期间若开始拖拽记 `Greet: cancelled (busy)` 不补发；v3.5.49 起睡眠中点击头部先醒来并等 0.28 s 姿态缓出结束后再冒爱心/装挥手 IK（`Pat: deferred (waking)` → `Wave: triggered by head pat (deferred)`），摸头数值仍在点击当下结算，缓出期间若开始拖拽记 `Pat: cancelled (busy)` 不补发；v3.5.50 起睡眠中成功喂食/清洁/玩耍/工作先醒来，数值/金币/存档/面板即时结算，粒子、冲量、表情与玩耍挥手等 0.28 s 姿态缓出结束后再播放（`Care: deferred (waking)` → `Care: visuals resumed`），缓出期间若开始拖拽记 `Care: cancelled (busy)` 不补发；v3.5.51 起睡眠中或唤醒缓出窗口内点非头部身体，5 颗 Circle 粒子等 0.28 s 姿态缓出结束后再冒（`Tap: deferred (waking)` → `Tap: visuals resumed`），缓出期间若开始拖拽记 `Tap: cancelled (busy)` 不补发；托盘双击隐藏态会短暂显示后再隐藏（最终保持原可见状态）、顶部边缘空投因无坠落空间会立即落地；仅验证 150×220 与 450×660。
- 转圈/跳跃的惯性覆盖引擎现成的 3 条弹簧链（尾巴与左右发束），v3.5.16 起尾链运动增益 `3.0`、发束 `1.0`；**裙体本身没有独立弹簧骨**；惯性由虚拟位移折算，不是真实物理角速度积分；水环/气泡为应用层 2D billboard 粒子。
- 许可：Q版应用层为 PolyForm Noncommercial 1.0.0（source-available，非 OSI 开源）；3D 引擎 `wg3d.dll` 为私有专有组件；角色与美术资产仅限个人非商业使用。历史 `main` 分支为 MIT 归档，不适用于本 Q版包。