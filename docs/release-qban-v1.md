# 鲸鱼娘 Q版 3D 桌宠 v1（`v3.5.53-qban` · Pre-release）

> 全年龄 Q版 3D 鲸鱼女仆；Pre-release 测试版，**未签名**。本版是「深挖bug」启动自动问好×照顾临时表情/已播放挥手边界修复：启动约 4 秒的一次性自动问好已依次避开睡眠、免打扰/输入/全屏、空投、唤醒缓出、转圈/跳跃、拖动，但触发前没有检查 `!careFace.empty()` 或 `t < waveUntil`，用户在启动 4 秒内喂食/清洁/陪玩/打工或摸头/托盘「打个招呼」后，4 秒到点仍会额外 `Wave: triggered by greeting`，重置挥手计时并再冒 9 颗爱心。现在在 low-disturb 分支之后新增两条跳过判断：`!careFace.empty()` 记 `Wave: greeting skipped (care)`，`t < waveUntil` 记 `Wave: greeting skipped (waving)`，`greetPending` 已清零，按既有“跳过不补发”语义取消本次问好，不重置 `waveUntil`、不再冒爱心。正常启动仍触发问好。只改壳 `hosts/win-shell/main.cpp` 与文档，不改模型、`wg3d.dll`、`pet_care.h`；`v3.5.0-qban` ~ `v3.5.52-qban` 原资产保留作历史版本。

## 下载与校验

- 文件：`WhaleGirlQBan_v1.zip`（9,310,106 字节，约 9.29 MB，12 个文件 + 目录条目）
- SHA-256：`a4d488ce13d1c6bb59a45becb627167fc129a7201a41da9849cf5115dfbb3836`
- 校验（Windows PowerShell）：

```powershell
Get-FileHash .\WhaleGirlQBan_v1.zip -Algorithm SHA256
# 输出应为 A4D488CE13D1C6BB59A45BECB627167FC129A7201A41DA9849CF5115DFBB3836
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

## 相对 `v3.5.52-qban` 的变化

- **启动 4 秒自动问好与进行中的照顾表情/挥起重叠（只改壳 `hosts/win-shell/main.cpp` 的 `greetPending` 块；`wg3d.dll`、模型与 `pet_care.h` 未变）**：
  - **缺陷**：启动约 4 秒的一次性自动问好已依次避开睡眠（v3.5.22）、免打扰/输入/全屏（v3.5.25）、空投（v3.5.33）、唤醒缓出（v3.5.38）、转圈/跳跃（v3.5.38）、拖动（v3.5.42）；但触发前只清 `greetPending`，没有检查 `!careFace.empty()` 或 `t < waveUntil`。用户在启动前 4 秒内点喂食/清洁/陪玩/打工，或摸头/托盘「打个招呼」，4 秒到点仍会额外 `Wave: triggered by greeting`：陪玩/托盘问候的挥手包络被重置并再冒 9 颗爱心；喂食/清洁/打工的临时表情窗口内又叠加一次启动问好挥手 + 爱心。
  - **证据**：新增 `_probe_startup_busy_greet.py`（450×660，`WHALE3D_MULTI_INSTANCE=0`、`WHALE3D_GREET=1`、`WHALE3D_LOWDISTURB=0`、`WHALE3D_AMBIENT=0`、`WHALE3D_FACE=open`、`WHALE3D_WAVE_TRACE=1`、`WHALE3D_CARE_FILE=<tag>.care`；窗口出现 2.65 s 后通过 `PostMessage(WM_COMMAND)` 触发动作，随后每 160 ms 抓帧）。修复前 `bug_startup_care_v3552`：`Care: play ok` → 37 `Wave: triggered by care play` → 38 `Wave: chain RightArm ready` → 42 `Wave: triggered by greeting`；`SUMMARY mode=play first_wave=37 greeting_wave=42 skipped=None overlap=True`；抓帧 `bug_startup_care_v3552_sheet.png` 可见 160–480 ms 首轮爱心散尽后，约 800 ms 又冒出第二轮启动问好爱心。`bug_startup_feed_v3552`：`Care: feed ok` → 39 `Wave: triggered by greeting` → 40 `Wave: chain RightArm ready`；`SUMMARY mode=feed first_wave=None greeting_wave=39 skipped=None`。`bug_startup_greet_v3552`：36 `Wave: triggered by tray greet` → 37 `Wave: chain` → 42 `Wave: triggered by greeting`；`SUMMARY mode=greet first_wave=36 greeting_wave=42 skipped=None overlap=True`。
  - **修复**：`greetPending && t >= 4.0f` 块在 low-disturb 分支之后、正常触发之前新增两条跳过判断：`!careFace.empty()` → `SDL_Log("Wave: greeting skipped (care)")`；`t < waveUntil` → `SDL_Log("Wave: greeting skipped (waving)")`。`greetPending` 已在块首清零，按既有“跳过不补发”语义取消本次一次性问好；不重置 `waveUntil`、不再 `spawnBurst(...Heart, 9)`。备份 `build\qban_v1\_backup_shell_pre_startupbusy.cpp`（194,416 B）。
  - **正反实测**：修复后 `actions/startupbusy_play_v3553.log`：`Care: play ok` → 38 `Wave: triggered by care play` → 43 `Wave: greeting skipped (care)`，无 `Wave: triggered by greeting`；`SUMMARY mode=play first_wave=38 greeting_wave=None skipped=43 overlap=False`。`actions/startupbusy_feed_v3553.log`：`Care: feed ok` → 40 `Wave: greeting skipped (care)`，无 `Wave: triggered by greeting` / 无 `Wave: chain`；`SUMMARY mode=feed first_wave=None greeting_wave=None skipped=40 overlap=False`。`actions/startupbusy_greet_v3553.log`：36 `Wave: triggered by tray greet` → 42 `Wave: greeting skipped (waving)`；`SUMMARY mode=greet first_wave=36 greeting_wave=None skipped=42 overlap=False`。正常启动回归 `actions/startup_greet_normal_v3553.log`（不触发任何动作）：38 `Wave: triggered by greeting` → `Wave: chain RightArm ready target=(-0.249,0.990,0.099)`，无 skipped；`SUMMARY mode=none greeting_wave=38 skipped=None`。DND 回归 `_probe_greet_dnd.py greet_dnd_reg_v3553`：`DND_on_at_6.5s: wave_triggered= False dnd_restored= True skipped_logged= True`，关 DND 后 `full wave triggers: 0`；`_release_e2e.py` 8 场景 `exit=0`（`actions/release_e2e_v3553.txt`）。
  - **成品**：壳 `3,789,677 B / A35F675D66B987A253AB8ACCA503D2FCBB49436CB3D8B1626E28C9F3E3EF3828`；`wg3d.dll` 未变 `4,071,156 B / 9563EC14...`；模型未变 `B8D0FB5E...`；演示 GIF 未重录（`2,699,174 B / 2D0FDF11...`）。
  - **边界**：本轮只给启动一次性问好补 `careFace`/`waveUntil` 跳过守卫；既有的睡眠、空投、转圈/跳跃、唤醒缓出、拖动、低打扰跳过分支顺序与日志保持不变；显式托盘问候/摸头/陪玩不受影响；未改 `surprised` 表现、低打扰规则、`trayNap` 或代码签名；只实测 450×660。
- **说明同步**：`Q版说明.md` 顶部壳 SHA、交互条目、新增 v3.5.53 小节与已知限制条目；压缩包 9,310,106 字节。
- 继续沿用 `v3.5.53-qban` 的启动自动问好×照顾临时表情/已播放挥手边界修复、`v3.5.52-qban` 的转圈/跳跃×照顾动作边界修复、`v3.5.51-qban` 的睡眠中/唤醒缓出内身体点击×唤醒缓出边界修复、`v3.5.50-qban` 的睡眠中成功照顾×唤醒缓出边界修复、`v3.5.49-qban` 的睡眠中头部点击×唤醒缓出边界修复、`v3.5.48-qban` 的睡眠中托盘问候×唤醒缓出边界修复、`v3.5.47-qban` 的注视压制×环境侧看残留边界修复、`v3.5.46-qban` 的睡前环境侧看残留边界修复、`v3.5.45-qban` 的打盹/躺睡×已播放挥手边界修复、`v3.5.44-qban` 的转圈/跳跃×已播放挥手边界修复、`v3.5.43-qban` 的微行为×唤醒缓出边界修复、`v3.5.42-qban` 的启动问好×拖拽边界修复、`v3.5.41-qban` 的注视×唤醒缓出边界修复、`v3.5.40-qban` 的漫步×唤醒缓出边界修复、`v3.5.39-qban` 的摸头×主动作/唤醒缓出守卫、`v3.5.38-qban` 的问候×主动作/唤醒缓出守卫、`v3.5.37-qban` 的唤醒缓出×主动作守卫、`v3.5.36-qban` 的空投×照顾统一拒绝、`v3.5.35-qban` 的挥手×空投取消、`v3.5.34-qban` 的转圈/跳跃×空投双向互斥、`v3.5.33-qban` 的空投×问候修复、`v3.5.32-qban` 的空投坠落途中拒绝转圈/蹦一下、`v3.5.31-qban` 的照顾/环境临时表情窗口打盹/躺睡修复、`v3.5.30-qban` 的转圈重复触发修复、`v3.5.29-qban` 的睡眠注视边界修复、`v3.5.28-qban` 的转圈/跳跃×漫步暂停、`v3.5.27-qban` 的空投×漫步暂停、`v3.5.26-qban` 的全屏自动隐藏×托盘可见性修复、`v3.5.25-qban` 的启动问好低打扰取消不补发、`v3.5.24-qban` 的打盹时仅成功照顾动作唤醒、`v3.5.23-qban` 的空投坠落途中拒绝打盹/躺睡，以及更早的低打扰/轻养成/Toon 逻辑。

## 本版要点

- 全年龄 Q版 3D 鲸鱼女仆，默认窗口 150×220；模型 35,488 三角 / 28 关节 / 408 morph targets。
- 默认 Toon + 1px 描边；低打扰规则（输入区让位、全屏自动隐藏、托盘免打扰开关）；轻养成与托盘菜单。
- 回归：`_release_e2e.py` 8 场景全部 `exit=0`；`_probe_startup_busy_greet.py` 启动问好与陪玩/喂食/托盘问候重叠修复前后对照、正常启动问好回归与 `_probe_greet_dnd.py` DND 跳过回归通过。
- `whale_girl_qban.wgm` SHA-256：`B8D0FB5E148B837D21B648310ACE080C9EBF6EF420C857BA059C9136D51FED5D`（未变）
- `whale3d.exe` SHA-256：`A35F675D66B987A253AB8ACCA503D2FCBB49436CB3D8B1626E28C9F3E3EF3828`（3,789,677 字节，本版更新）
- `wg3d.dll` SHA-256：`9563EC140E1843DBB0CBED5E70D6A039593B52970F68496122E216E87D098E0C`（4,071,156 字节，0.168.0，本版未变）
- 尾/裙逐三角碰撞门禁 `GATE: PASS`（模型未变沿用）；动作惯性包络审计按尾链 gain=3.0 沿用 `GATE: PASS`（模型/引擎未变；细节见 `Q版说明.md`）。

## 已知限制

- 未签名，SmartScreen 会提示未知发布者。
- 解压/安装路径请使用纯英文或数字；中文路径下 2D 卡面层清单可能加载失败（核心 3D 与启动问好不受影响）。
- 惊讶未加汗滴/震惊符号/镜头抖动，v3.5.15 加强后的瞪眼 + 抬眉 + O 形张嘴 + 壳层短促 squash/回弹在 150×220 下已明显可辨；全窗平均像素差相对 neutral 仍偏弱（Q 版表现打磨项，非链路缺陷）。
- 坐姿/躺睡打盹是关节姿态 + 壳层变换而非动画 clip；v3.5.25 起 4 秒触发点遇免打扰/输入/全屏则取消本次启动问好并写 `Wave: greeting skipped (low-disturb ...)`，解除后不再补发；v3.5.26 起全屏自动隐藏期间点托盘显示/隐藏不会再把 `visible_` 改成 false；v3.5.27 起空投坠落整段暂停自动漫步与环境微动作；v3.5.28 起自动漫步期间点转圈/蹦一下会整段暂停漫步并淡出步态、保持原地，结束后恢复；v3.5.29 起坐姿打盹/躺睡期间鼠标移入或残留环境注视不再让头部跟随，唤醒后恢复；v3.5.30 起旋转中再次点「转个圈」记 `Spin: ignored (busy)`，当前旋转结束后再点可正常开始（与「蹦一下」一致）；v3.5.31 起照顾/环境临时表情窗口内点「打个盹」/「躺下睡会儿」不再被 `ignored (busy)`，会立即取消临时表情入睡并在唤醒后恢复原基础表情；v3.5.32 起空投坠落途中点「转个圈」/「蹦一下」记 `ignored (busy)`，落地后再点正常执行；v3.5.33 起空投坠落途中点「打个招呼」记 `Greet: ignored (busy)`，启动 4 秒问好撞上坠落记 `Wave: greeting skipped (dropping)` 并取消，落地后再点正常执行；v3.5.34 起转圈/跳跃进行中点「空投下来」记 `Drop: ignored (busy)` 并丢弃本次请求，动作结束后再点正常执行；v3.5.35 起空投开始时若已有挥手包络在播放，记 `Wave: cancelled (drop)` 并立即结束挥手（沿用 0.50 s IK 淡出收臂），空投仍正常执行，落地后再问候正常；v3.5.36 起空投请求排队或坠落进行中点喂食/洗澡/陪玩/打工/换性格统一记 `Care: ignored (busy)`，不扣金币/冷却、不写存档、不冒粒子不改表情，落地后再点正常执行；v3.5.37 起点醒后的 0.28 s 姿态缓出窗口内点「转个圈」/「蹦一下」/「空投下来」分别记 `Spin/Jump/Drop: ignored (waking)`，缓出结束后重试正常执行（睡眠进行中点这些动作仍即时清除姿态正常执行）；v3.5.38 起转圈或跳跃进行中点「打个招呼」记 `Greet: ignored (busy)`、点醒后 0.28 s 姿态缓出内点「打个招呼」记 `Greet: ignored (waking)`，启动约 4 秒自动问好撞转圈/跳跃记 `Wave: greeting skipped (busy)`、撞唤醒缓出记 `Wave: greeting skipped (waking)`，动作结束后再点「打个招呼」正常执行（睡眠进行中点「打个招呼」仍先缓出唤醒再挥手）；v3.5.39 起转圈或跳跃进行中真实鼠标点击头部记 `Pat: ignored (busy)`、点醒后 0.28 s 姿态缓出内点击坐姿头部记 `Pat: ignored (waking)`，不再冒爱心、触发挥手或写入摸头数值；动作结束后再摸头正常（睡眠中点击仍先唤醒并摸头）；v3.5.40 起打盹/躺睡及点醒后 0.28 s 姿态缓出（`napPoseBlend > 0.0f`）期间自动漫步保持暂停，窗口不再在坐姿缓出时横向滑行、步态不再爬升，缓出结束 `NapPose: self joint overrides cleared` 后自动恢复漫步；v3.5.41 起打盹/躺睡及点醒后 0.28 s 姿态缓出（`napPoseBlend > 0.0f`）期间鼠标注视与环境注视保持关闭（`look: active=0 weight=0.00`），不再在仍盘腿坐姿时提前转头跟随指针，缓出结束后恢复正常跟随；v3.5.42 起启动约 4 秒的一次性自动问好若正好撞上主人按住拖动，记 `Wave: greeting skipped (dragging)` 并取消本次问好，不再在手里挥手或冒爱心，放下后不延迟补发；普通不拖拽启动仍正常问好；v3.5.43 起打盹/躺睡被叫醒后的 0.28 s 姿态缓出（`napPoseBlend > 0.0f`）期间环境微行为暂停调度，不再在仍盘腿淡出时切 `smile`、设置侧看计时或施加冲量，缓出结束后 `Ambient:` 照常触发；v3.5.44 起在挥手包络（托盘问候/摸头/陪玩）尚未结束时点「转个圈」或「蹦一下」，立即记 `Wave: cancelled (spin/jump)` 结束挥手包络并沿用 0.50 s IK 淡出收臂，转圈/跳跃照常执行，动作结束后再问候正常；v3.5.45 起在挥手包络尚未结束时点「打个盹」或「躺下睡会儿」，立即记 `Wave: cancelled (nap/lie)` 结束挥手包络并沿用 0.50 s IK 淡出收臂，打盹/躺睡照常立即开始；v3.5.46 起 `endNap` 醒来时清零睡前 `Ambient: glance` 写入的 `ambientLookUntil`，短打盹后叫醒不再在缓出结束瞬间沿旧方向以满权重（0.55）侧看，醒来后的新环境 glance 与鼠标注视照常生效；v3.5.47 起把 `ambientLookUntil` 清零推广到每帧守卫（`napping || napPoseBlend > 0.0f || dragging || quietNow`），免打扰/全屏/输入区 typing/拖拽解除后也不再沿旧 glance 方向以满权重 0.55 侧看，未被中断的正常环境侧看仍按 2.3 秒窗口生效；v3.5.48 起睡眠中点托盘「打个招呼」先醒来并等 0.28 s 姿态缓出结束后再冒爱心/装挥手 IK（`Greet: deferred (waking)` → `Wave: triggered by tray greet (deferred)`），缓出期间若开始拖拽记 `Greet: cancelled (busy)` 不补发；v3.5.49 起睡眠中点击头部先醒来并等 0.28 s 姿态缓出结束后再冒爱心/装挥手 IK（`Pat: deferred (waking)` → `Wave: triggered by head pat (deferred)`），摸头数值仍在点击当下结算，缓出期间若开始拖拽记 `Pat: cancelled (busy)` 不补发；v3.5.50 起睡眠中成功喂食/清洁/玩耍/工作先醒来，数值/金币/存档/面板即时结算，粒子、冲量、表情与玩耍挥手等 0.28 s 姿态缓出结束后再播放（`Care: deferred (waking)` → `Care: visuals resumed`），缓出期间若开始拖拽记 `Care: cancelled (busy)` 不补发；v3.5.51 起睡眠中或唤醒缓出窗口内点非头部身体，5 颗 Circle 粒子等 0.28 s 姿态缓出结束后再冒（`Tap: deferred (waking)` → `Tap: visuals resumed`），缓出期间若开始拖拽记 `Tap: cancelled (busy)` 不补发；v3.5.52 起转圈或跳跃进行中点喂食/清洁/玩耍/工作统一记 `Care: ignored (busy)`，不扣金币/冷却、不写照顾存档、不冒粒子/改表情/挥手，动作结束后再点正常执行；v3.5.53 起启动约 4 秒自动问好撞上 `careFace` 窗口记 `Wave: greeting skipped (care)`、撞上 `waveUntil` 挥手包络记 `Wave: greeting skipped (waving)`，取消本次问好、不重置挥手计时、不重复冒爱心；托盘双击隐藏态会短暂显示后再隐藏（最终保持原可见状态）、顶部边缘空投因无坠落空间会立即落地；仅验证 150×220 与 450×660。
- 转圈/跳跃的惯性覆盖引擎现成的 3 条弹簧链（尾巴与左右发束），v3.5.16 起尾链运动增益 `3.0`、发束 `1.0`；**裙体本身没有独立弹簧骨**；惯性由虚拟位移折算，不是真实物理角速度积分；水环/气泡为应用层 2D billboard 粒子。
- 许可：Q版应用层为 PolyForm Noncommercial 1.0.0（source-available，非 OSI 开源）；3D 引擎 `wg3d.dll` 为私有专有组件；角色与美术资产仅限个人非商业使用。历史 `main` 分支为 MIT 归档，不适用于本 Q版包。