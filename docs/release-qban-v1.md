# 鲸鱼娘 Q版 3D 桌宠 v1（`v3.5.54-qban` · Pre-release）

> 全年龄 Q版 3D 鲸鱼女仆；Pre-release 测试版，**未签名**。本版是「深挖bug」转圈/跳跃进行中非头部身体点击×主动作边界修复：v3.5.39 只拦了头部摸头、v3.5.52 只拦了照顾命令，真实鼠标在转圈或跳跃中点非头部身体仍会立即冒出 5 颗淡黄色 Circle 光点。现在 `pick` 头部分支的守卫扩为任意命中 `spinStart >= 0 || jumpStart >= 0`，命中记 `Tap: ignored (busy)`（头部仍 `Pat: ignored (busy)`），不生成粒子、不写日志、不改数值；动作结束后再点正常，清醒身体点击/睡眠延迟/摸头/照顾均保持既有行为。只改壳 `hosts/win-shell/main.cpp` 与文档，不改模型、`wg3d.dll`、`pet_care.h`；`v3.5.0-qban` ~ `v3.5.53-qban` 原资产保留作历史版本。

## 下载与校验

- 文件：`WhaleGirlQBan_v1.zip`（9,311,105 字节，约 9.29 MB，12 个文件 + 目录条目）
- SHA-256：`e16b45823e6fdb07d83ada687bfa5dd6a3b6ce7bc0fb249903ede9b4a8ea6d82`
- 校验（Windows PowerShell）：

```powershell
Get-FileHash .\WhaleGirlQBan_v1.zip -Algorithm SHA256
# 输出应为 E16B45823E6FDB07D83ADA687BFA5DD6A3B6CE7BC0FB249903EDE9B4A8EA6D82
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

## 相对 `v3.5.53-qban` 的变化

- **转圈/跳跃进行中非头部身体点击仍即时冒 Circle（只改壳 `hosts/win-shell/main.cpp` 的 `pick` 头部分支守卫；`wg3d.dll`、模型与 `pet_care.h` 未变）**：
  - **缺陷**：v3.5.39 只拦 `head && (spinStart || jumpStart)`，v3.5.52 只拦 `careCmd`；真实鼠标点非头部身体在转圈/跳跃中仍进入 `pick` 普通分支，立即 `fx.spawnBurst(0, 1.18, -0.06, Circle, 5)`，在旋转/腾空身体上额外冒 5 颗淡黄色光点（旋转水环与跳跃起跳/落地粒子本身仍在）。
  - **证据**：新增 `_probe_body_spin_busy.py`（450×660，`WHALE3D_MULTI_INSTANCE=1`、`GREET=0`、`AMBIENT=0`、`FACE=open`、`SPIN_TRACE=1`、`JUMP_TRACE=1`、`FX_TRACE=1`、`CARE_FILE=<tag>.care`；启动后 PostMessage `1023/1024`，0.18 s 后真实左键点 `(225,430)`，随后按 70–350 ms 抓帧，第 5 参数 `0` 为无点击基线）。修复前转圈 `bug_body_spin_v3553`：34 `Spin: start duration=1.25s` → 37 `pick: joint=chest dist=3.312 kind=body` → 48 `Spin: done elapsed=1.27s`，`fx trace` 峰值 21，`SUMMARY ... pick_during_action=True particle_max_after_pick=21`；抓帧 `bug_body_spin_v3553_sheet.png` 170 ms 帧头部前方出现额外淡黄色 Circle。修复前跳跃 `bug_body_jump_v3553`：34 `Jump: start duration=0.78s` → 39 `pick: joint=spine dist=3.381 kind=body` → 48 `Jump: done elapsed=0.80s`，`fx trace` 点击前 4、点击后 8，`SUMMARY ... particle_max_after_pick=8`；抓帧 `bug_body_jump_v3553_sheet.png` 70 ms 帧额头前方出现额外淡黄色 Circle。
  - **修复**：`pick` 头部分支守卫条件从 `head && (spinStart >= 0.0f || jumpStart >= 0.0f)` 扩为 `spinStart >= 0.0f || jumpStart >= 0.0f`，命中时按 `head` 分别写 `Pat: ignored (busy)` / `Tap: ignored (busy)`，整段 `pick:` 日志、粒子、deferred 与摸头数值均不执行。备份 `build\qban_v1\_backup_shell_pre_bodybusy.cpp`（195,035 B / `E3A64F4C8DF0BC3071A36631EE1D5554FE7B461B1A9D9EE1C84A057B540FD1B2`）。
  - **正反实测**：修复后 `actions/body_spin_fixed_v3554.log`：34 `Spin: start` → 39 `Tap: ignored (busy)` → 48 `Spin: done`，无 `pick:`；`SUMMARY action_id=1023 delay_ms=180 y=430 click=True start=34 pick=None kind=none ignored=39 ignored_kind=tap done=48 pick_during_action=False particle_max_during_action=14`；无点击基线 `body_spin_noclick_v3554` 为 `particle_max_during_action=18`；抓帧 `body_spin_fixed_v3554_sheet.png` 旋转中头部额外黄点消失。修复后 `actions/body_jump_fixed_v3554.log`：34 `Jump: start` → 40 `Tap: ignored (busy)` → 48 `Jump: done`，无 `pick:`；`SUMMARY ... particle_max_during_action=4`，与无点击基线 `body_jump_noclick_v3554` 的 4 相同；抓帧 `body_jump_fixed_v3554_sheet.png` 额外黄点消失。回归：`_probe_body_awake_reg.py body_awake_reg_v3554` 清醒身体点击仍 `pick: joint=leftShoulder dist=3.271 kind=body`、`deferred=False ok=True`；`_probe_pat_action.py pat_spin_reg_v3554 1023 0.12` 站立摸头仍 `Wave: triggered by head pat`，转圈中点头只记 `Pat: ignored (busy)`；`_probe_nap_body_fade.py nap_body_reg_v3554 470` 睡眠身体点击仍 `pick=37 kind=body off=39 tap_deferred=38 cleared=43 tap_resumed=44`；`_release_e2e.py` 8 场景 `exit=0`（`actions/release_e2e_v3554.txt`）。
  - **成品**：壳 `3,789,165 B / 49A88B8BA601C80FA33FC89C42EA6E66861C08EA6009B96B232924AA69F2A172`；`wg3d.dll` 未变 `4,071,156 B / 9563EC14...`；模型未变 `B8D0FB5E...`；演示 GIF 未重录（`2,699,174 B / 2D0FDF11...`）。
  - **边界**：本轮只拦转圈/跳跃进行中的非头部点击粒子；`MOUSE_BUTTON_DOWN` 的 `applyImpulse(0.75)` 按压反馈、旋转水环与跳跃起跳/落地粒子、醒来缓出内身体点击延迟（v3.5.51）、头部摸头（v3.5.39）与照顾守卫（v3.5.52）保持既有行为；未改 `surprised` 表现、低打扰规则、`trayNap` 或代码签名；只实测 450×660。
- **说明同步**：`Q版说明.md` 顶部壳 SHA、交互条目、新增 v3.5.54 小节与已知限制条目；压缩包 9,311,105 字节。
- 继续沿用 `v3.5.54-qban` 的转圈/跳跃×非头部身体点击粒子边界修复、v3.5.53-qban` 的启动自动问好×照顾临时表情/已播放挥手边界修复、`v3.5.52-qban` 的转圈/跳跃×照顾动作边界修复、`v3.5.51-qban` 的睡眠中/唤醒缓出内身体点击×唤醒缓出边界修复、`v3.5.50-qban` 的睡眠中成功照顾×唤醒缓出边界修复、`v3.5.49-qban` 的睡眠中头部点击×唤醒缓出边界修复、`v3.5.48-qban` 的睡眠中托盘问候×唤醒缓出边界修复、`v3.5.47-qban` 的注视压制×环境侧看残留边界修复、`v3.5.46-qban` 的睡前环境侧看残留边界修复、`v3.5.45-qban` 的打盹/躺睡×已播放挥手边界修复、`v3.5.44-qban` 的转圈/跳跃×已播放挥手边界修复、`v3.5.43-qban` 的微行为×唤醒缓出边界修复、`v3.5.42-qban` 的启动问好×拖拽边界修复、`v3.5.41-qban` 的注视×唤醒缓出边界修复、`v3.5.40-qban` 的漫步×唤醒缓出边界修复、`v3.5.39-qban` 的摸头×主动作/唤醒缓出守卫、`v3.5.38-qban` 的问候×主动作/唤醒缓出守卫、`v3.5.37-qban` 的唤醒缓出×主动作守卫、`v3.5.36-qban` 的空投×照顾统一拒绝、`v3.5.35-qban` 的挥手×空投取消、`v3.5.34-qban` 的转圈/跳跃×空投双向互斥、`v3.5.33-qban` 的空投×问候修复、`v3.5.32-qban` 的空投坠落途中拒绝转圈/蹦一下、`v3.5.31-qban` 的照顾/环境临时表情窗口打盹/躺睡修复、`v3.5.30-qban` 的转圈重复触发修复、`v3.5.29-qban` 的睡眠注视边界修复、`v3.5.28-qban` 的转圈/跳跃×漫步暂停、`v3.5.27-qban` 的空投×漫步暂停、`v3.5.26-qban` 的全屏自动隐藏×托盘可见性修复、`v3.5.25-qban` 的启动问好低打扰取消不补发、`v3.5.24-qban` 的打盹时仅成功照顾动作唤醒、`v3.5.23-qban` 的空投坠落途中拒绝打盹/躺睡，以及更早的低打扰/轻养成/Toon 逻辑。

## 本版要点

- 全年龄 Q版 3D 鲸鱼女仆，默认窗口 150×220；模型 35,488 三角 / 28 关节 / 408 morph targets。
- 默认 Toon + 1px 描边；低打扰规则（输入区让位、全屏自动隐藏、托盘免打扰开关）；轻养成与托盘菜单。
- 回归：`_release_e2e.py` 8 场景全部 `exit=0`；`_probe_body_spin_busy.py` 转圈/跳跃中非头部身体点击修复前后与无点击基线对照、`_probe_body_awake_reg.py` 清醒身体点击即时粒子回归、`_probe_pat_action.py` 转圈中摸头 `Pat: ignored (busy)` 回归、`_probe_nap_body_fade.py` 睡眠身体点击延迟回归通过。
- `whale_girl_qban.wgm` SHA-256：`B8D0FB5E148B837D21B648310ACE080C9EBF6EF420C857BA059C9136D51FED5D`（未变）
- `whale3d.exe` SHA-256：`49A88B8BA601C80FA33FC89C42EA6E66861C08EA6009B96B232924AA69F2A172`（3,789,165 字节，本版更新）
- `wg3d.dll` SHA-256：`9563EC140E1843DBB0CBED5E70D6A039593B52970F68496122E216E87D098E0C`（4,071,156 字节，0.168.0，本版未变）
- 尾/裙逐三角碰撞门禁 `GATE: PASS`（模型未变沿用）；动作惯性包络审计按尾链 gain=3.0 沿用 `GATE: PASS`（模型/引擎未变；细节见 `Q版说明.md`）。

## 已知限制

- 未签名，SmartScreen 会提示未知发布者。
- 解压/安装路径请使用纯英文或数字；中文路径下 2D 卡面层清单可能加载失败（核心 3D 与启动问好不受影响）。
- 惊讶未加汗滴/震惊符号/镜头抖动，v3.5.15 加强后的瞪眼 + 抬眉 + O 形张嘴 + 壳层短促 squash/回弹在 150×220 下已明显可辨；全窗平均像素差相对 neutral 仍偏弱（Q 版表现打磨项，非链路缺陷）。
- 坐姿/躺睡打盹是关节姿态 + 壳层变换而非动画 clip；v3.5.25 起 4 秒触发点遇免打扰/输入/全屏则取消本次启动问好并写 `Wave: greeting skipped (low-disturb ...)`，解除后不再补发；v3.5.26 起全屏自动隐藏期间点托盘显示/隐藏不会再把 `visible_` 改成 false；v3.5.27 起空投坠落整段暂停自动漫步与环境微动作；v3.5.28 起自动漫步期间点转圈/蹦一下会整段暂停漫步并淡出步态、保持原地，结束后恢复；v3.5.29 起坐姿打盹/躺睡期间鼠标移入或残留环境注视不再让头部跟随，唤醒后恢复；v3.5.30 起旋转中再次点「转个圈」记 `Spin: ignored (busy)`，当前旋转结束后再点可正常开始（与「蹦一下」一致）；v3.5.31 起照顾/环境临时表情窗口内点「打个盹」/「躺下睡会儿」不再被 `ignored (busy)`，会立即取消临时表情入睡并在唤醒后恢复原基础表情；v3.5.32 起空投坠落途中点「转个圈」/「蹦一下」记 `ignored (busy)`，落地后再点正常执行；v3.5.33 起空投坠落途中点「打个招呼」记 `Greet: ignored (busy)`，启动 4 秒问好撞上坠落记 `Wave: greeting skipped (dropping)` 并取消，落地后再点正常执行；v3.5.34 起转圈/跳跃进行中点「空投下来」记 `Drop: ignored (busy)` 并丢弃本次请求，动作结束后再点正常执行；v3.5.35 起空投开始时若已有挥手包络在播放，记 `Wave: cancelled (drop)` 并立即结束挥手（沿用 0.50 s IK 淡出收臂），空投仍正常执行，落地后再问候正常；v3.5.36 起空投请求排队或坠落进行中点喂食/洗澡/陪玩/打工/换性格统一记 `Care: ignored (busy)`，不扣金币/冷却、不写存档、不冒粒子不改表情，落地后再点正常执行；v3.5.37 起点醒后的 0.28 s 姿态缓出窗口内点「转个圈」/「蹦一下」/「空投下来」分别记 `Spin/Jump/Drop: ignored (waking)`，缓出结束后重试正常执行（睡眠进行中点这些动作仍即时清除姿态正常执行）；v3.5.38 起转圈或跳跃进行中点「打个招呼」记 `Greet: ignored (busy)`、点醒后 0.28 s 姿态缓出内点「打个招呼」记 `Greet: ignored (waking)`，启动约 4 秒自动问好撞转圈/跳跃记 `Wave: greeting skipped (busy)`、撞唤醒缓出记 `Wave: greeting skipped (waking)`，动作结束后再点「打个招呼」正常执行（睡眠进行中点「打个招呼」仍先缓出唤醒再挥手）；v3.5.39 起转圈或跳跃进行中真实鼠标点击头部记 `Pat: ignored (busy)`、点醒后 0.28 s 姿态缓出内点击坐姿头部记 `Pat: ignored (waking)`，不再冒爱心、触发挥手或写入摸头数值；动作结束后再摸头正常（睡眠中点击仍先唤醒并摸头）；v3.5.40 起打盹/躺睡及点醒后 0.28 s 姿态缓出（`napPoseBlend > 0.0f`）期间自动漫步保持暂停，窗口不再在坐姿缓出时横向滑行、步态不再爬升，缓出结束 `NapPose: self joint overrides cleared` 后自动恢复漫步；v3.5.41 起打盹/躺睡及点醒后 0.28 s 姿态缓出（`napPoseBlend > 0.0f`）期间鼠标注视与环境注视保持关闭（`look: active=0 weight=0.00`），不再在仍盘腿坐姿时提前转头跟随指针，缓出结束后恢复正常跟随；v3.5.42 起启动约 4 秒的一次性自动问好若正好撞上主人按住拖动，记 `Wave: greeting skipped (dragging)` 并取消本次问好，不再在手里挥手或冒爱心，放下后不延迟补发；普通不拖拽启动仍正常问好；v3.5.43 起打盹/躺睡被叫醒后的 0.28 s 姿态缓出（`napPoseBlend > 0.0f`）期间环境微行为暂停调度，不再在仍盘腿淡出时切 `smile`、设置侧看计时或施加冲量，缓出结束后 `Ambient:` 照常触发；v3.5.44 起在挥手包络（托盘问候/摸头/陪玩）尚未结束时点「转个圈」或「蹦一下」，立即记 `Wave: cancelled (spin/jump)` 结束挥手包络并沿用 0.50 s IK 淡出收臂，转圈/跳跃照常执行，动作结束后再问候正常；v3.5.45 起在挥手包络尚未结束时点「打个盹」或「躺下睡会儿」，立即记 `Wave: cancelled (nap/lie)` 结束挥手包络并沿用 0.50 s IK 淡出收臂，打盹/躺睡照常立即开始；v3.5.46 起 `endNap` 醒来时清零睡前 `Ambient: glance` 写入的 `ambientLookUntil`，短打盹后叫醒不再在缓出结束瞬间沿旧方向以满权重（0.55）侧看，醒来后的新环境 glance 与鼠标注视照常生效；v3.5.47 起把 `ambientLookUntil` 清零推广到每帧守卫（`napping || napPoseBlend > 0.0f || dragging || quietNow`），免打扰/全屏/输入区 typing/拖拽解除后也不再沿旧 glance 方向以满权重 0.55 侧看，未被中断的正常环境侧看仍按 2.3 秒窗口生效；v3.5.48 起睡眠中点托盘「打个招呼」先醒来并等 0.28 s 姿态缓出结束后再冒爱心/装挥手 IK（`Greet: deferred (waking)` → `Wave: triggered by tray greet (deferred)`），缓出期间若开始拖拽记 `Greet: cancelled (busy)` 不补发；v3.5.49 起睡眠中点击头部先醒来并等 0.28 s 姿态缓出结束后再冒爱心/装挥手 IK（`Pat: deferred (waking)` → `Wave: triggered by head pat (deferred)`），摸头数值仍在点击当下结算，缓出期间若开始拖拽记 `Pat: cancelled (busy)` 不补发；v3.5.50 起睡眠中成功喂食/清洁/玩耍/工作先醒来，数值/金币/存档/面板即时结算，粒子、冲量、表情与玩耍挥手等 0.28 s 姿态缓出结束后再播放（`Care: deferred (waking)` → `Care: visuals resumed`），缓出期间若开始拖拽记 `Care: cancelled (busy)` 不补发；v3.5.51 起睡眠中或唤醒缓出窗口内点非头部身体，5 颗 Circle 粒子等 0.28 s 姿态缓出结束后再冒（`Tap: deferred (waking)` → `Tap: visuals resumed`），缓出期间若开始拖拽记 `Tap: cancelled (busy)` 不补发；v3.5.52 起转圈或跳跃进行中点喂食/清洁/玩耍/工作统一记 `Care: ignored (busy)`，不扣金币/冷却、不写照顾存档、不冒粒子/改表情/挥手，动作结束后再点正常执行；v3.5.53 起启动约 4 秒自动问好撞上 `careFace` 窗口记 `Wave: greeting skipped (care)`、撞上 `waveUntil` 挥手包络记 `Wave: greeting skipped (waving)`，取消本次问好、不重置挥手计时、不重复冒爱心；v3.5.54 起转圈或跳跃进行中点非头部身体只记 `Tap: ignored (busy)`，不再额外冒 5 颗 Circle 粒子，动作结束后再点正常执行；托盘双击隐藏态会短暂显示后再隐藏（最终保持原可见状态）、顶部边缘空投因无坠落空间会立即落地；仅验证 150×220 与 450×660。
- 转圈/跳跃的惯性覆盖引擎现成的 3 条弹簧链（尾巴与左右发束），v3.5.16 起尾链运动增益 `3.0`、发束 `1.0`；**裙体本身没有独立弹簧骨**；惯性由虚拟位移折算，不是真实物理角速度积分；水环/气泡为应用层 2D billboard 粒子。
- 许可：Q版应用层为 PolyForm Noncommercial 1.0.0（source-available，非 OSI 开源）；3D 引擎 `wg3d.dll` 为私有专有组件；角色与美术资产仅限个人非商业使用。历史 `main` 分支为 MIT 归档，不适用于本 Q版包。