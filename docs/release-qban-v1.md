# 鲸鱼娘 Q版 3D 桌宠 v1（`v3.5.69-qban` · Pre-release）

> 全年龄 Q版 3D 鲸鱼女仆；Pre-release 测试版，**未签名**。本版是「深挖bug」照顾临时表情到期边界修复：喂食/玩耍/环境 perk 的 1.6–2.4 秒 `careFace` 窗口内若收到仍在生效的 UDP 情绪，旧到期处理会无条件 `applyFaceModeWithBlinkHold(careRestoreFace)`，经 `Model::setFace()` 清掉 `forcedFace=-1` 与 `emotionCurrent`，把尚未 `neutral` 0.0 释放的情绪提前切断。现在到期前先看 `model.emotionIntensity()`，`> 0.001` 时跳过基础表情写回并记 `Face: care expiry kept active emotion ...`，只清 `careFace`，待情绪收束后由 v3.5.68 的归零检测恢复 `ui.facePref()`。只改壳 `hosts/win-shell/main.cpp`（13 增 1 删），不改 `shell_ui.cpp/.h`、模型、`wg3d.dll`、`pet_care.h`、`face_mode.h`；`v3.5.0-qban` ~ `v3.5.68-qban` 原资产保留作历史版本。

## 下载与校验

- 文件：`WhaleGirlQBan_v1.zip`（9,338,659 字节，约 9.34 MB，12 个文件 + 目录条目）
- SHA-256：`ca350f390485200e7302dab77ca3f3211b9cee375082945274ff818aba1a5c66`
- 校验（Windows PowerShell）：

```powershell
Get-FileHash .\WhaleGirlQBan_v1.zip -Algorithm SHA256
# 输出应为 CA350F390485200E7302DAB77CA3F3211B9CEE375082945274FF818ABA1A5C66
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

## 相对 `v3.5.68-qban` 的变化

- **照顾临时表情到期切断仍在生效的 UDP 情绪（只改壳 `hosts/win-shell/main.cpp` 13 增 1 删；`shell_ui.cpp/.h`、`wg3d.dll`、模型、`pet_care.h`、`face_mode.h` 未变）**：
  - **缺陷**：喂食/玩耍/环境 perk 的 1.6–2.4 秒 `careFace` 窗口内收到 UDP `happy` 0.95 且未发 `neutral` 时，情绪层会覆盖临时表情；但窗口到期旧代码无条件 `applyFaceModeWithBlinkHold(careRestoreFace)`，该调用经 `Model::setFace()` 清掉 `forcedFace=-1`、`emotionActive`、`emotionCurrent`，把尚未释放的 happy 提前切断。修复前 v3.5.68 壳 `2D71F212...` 上新增 `_probe_care_expiry_emotion.py`（450×660、`MULTI_INSTANCE=1`、`GREET=0`、`AMBIENT=0`、`LOWDISTURB=0`、`WHALE3D_FACE=auto`、`EMOTION_PORT=47944`、`DYNAMICS=0`；喂食后 0.35 s 发 happy 0.95）：`actions/bug_care_expiry_emotion_v3568.summary.txt` `tail=['smile','smile','blink','open','open']`、`happy_survives=False`、`RESULT FAIL`；随后发 `neutral` 0.0 时日志 `Emotion: neutral ... face=open`，说明 happy 已被窗口到期清掉。
  - **修复**：`main.cpp` 的 `careFace` 到期块先取 `model.emotionIntensity()`；若 `> 0.001f`，跳过基础表情写回，仅记 `Face: care expiry kept active emotion (emotion=0.950 care=smile rest=auto)` 并清 `careFace`，情绪留待 v3.5.68 的 `lastEmotionCurrent` 归零检测恢复 `ui.facePref()`；若情绪不活跃仍走原 `applyFaceModeWithBlinkHold(careRestoreFace)`。备份 `build\qban_v1\_backup_main_pre_care_expiry_emotion.cpp`（`201,843 B / E711FA986AD28846C3D7B78763168762BA4562EE3A88B0875DC000C43AE9F4EB`）；新 `main.cpp` `202,613 B / F67D39A314DE7611BD26260110B00D9EFD572D3FF3B76D8FE54D8836D60BF03A`。
  - **修复后**：`actions/bug_care_expiry_emotion_fixed_v3569.summary.txt`：`Care: feed ok` → `Emotion: happy ... face=smile` → `Face: care expiry kept active emotion (emotion=0.950 care=smile rest=auto)` → 窗口后 `tail=['smile','smile','smile','smile','smile']`、`happy_survives=True`；发 `neutral` 0.0 后 `FACES_FINAL_AFTER_NEUTRAL ['smile','smile','smile','smile','open']`、`released_ok=True`、`RESULT PASS`。
  - **回归**：v3.5.68 清醒归零 `actions/reg_emotion_release_smile_v3569.summary.txt`、`actions/reg_emotion_release_blink_v3569.summary.txt`、`actions/reg_emotion_release_auto_v3569.summary.txt` 均 `PASS=True`；照顾窗口同伴 `actions/reg_care_emotion_release_v3569.summary.txt` 仍 `during_restored=True`、`tail=['smile','smile','open']`、`PASS=True`；v3.5.67 打盹恢复 `actions/reg_nap_face_pref_v3569.summary.txt`（`wake_ok=True`）、v3.5.66 睡眠情绪 `actions/reg_nap_emotion_v3569.summary.txt`（`ignored_sleeping=2`、`awake_ok=True`）、喂食临时表情 `actions/reg_care_face_pref_v3569.summary.txt`（`tail=['smile','smile','smile','smile']`）均 `PASS=True`；`_release_e2e.py` 8 场景（idle/wave/wander/gazeR/drag/dropin/happy/surprised）全部 `done`（`actions/release_e2e_v3569.txt`），清醒 `happy` 仍 `face=smile`、`surprised` 仍 `Emotion startle: surprised intensity=0.90 squashImpulse=0.40` 与 `face=open`。
  - **成品**：壳 `3,793,261 B / 67D4CE60653DAC33DE864BDB56CF615E764F70CAA6EB040228AED27B8686B344`；`wg3d.dll` 未变 `4,071,156 B / 9563EC14...`；模型未变 `B8D0FB5E...`；演示 GIF 未重录（`2,699,174 B / 2D0FDF11...`）。
  - **边界**：只覆盖 `careFace` 窗口到期与仍在生效的 UDP 情绪重叠；若到期时情绪刚好已归零，仍走原基础表情恢复。探针 5 秒固定等待按墙钟计，高负载下固定步长模拟时钟可能略慢，但本轮基线与修复均记录到窗口到期 `Face:` 行；发 `neutral` 后改为轮询 `fps` 直到脸部回 `open`（最长 6 秒）。未改 `Model::setFace()` 会清情绪的内部语义；未单独测环境 perk 重叠加情绪、`Open` 归零时序、真实托盘点击选表情、拖拽/转圈/空投跨窗口、150×220、多显示器/其它 DPI。
- **说明同步**：`Q版说明.md` 顶部壳 SHA、UDP 条目、新增 v3.5.69 小节与已知限制条目；压缩包 9,338,659 字节。
- 继续沿用 `v3.5.68-qban` 的清醒情绪归零恢复、`v3.5.67-qban` 的 `facePref()` 快照修复、`v3.5.66-qban` 的睡眠 UDP 情绪整包忽略、`v3.5.65-qban` 的空投下坠点击 busy 守卫、`v3.5.64-qban` 的 `WHALE3D_WAVE=0` 唤醒待播放视觉修复、`v3.5.63-qban` 的漫步越界走回修复、`v3.5.62-qban` 的空投顶部边界修复、`v3.5.61-qban` 的 `WHALE3D_MULTI_INSTANCE=0` 单实例修复、`v3.5.60-qban` 的 `facePref_` 基础表情偏好显示修复、`v3.5.59-qban` 的 `WHALE3D_CARE=0` 关闭边界修复、`v3.5.58-qban` 的全屏自动隐藏×托盘右键菜单边界修复、`v3.5.57-qban` 的照顾/环境临时表情期间改选表情同步 `careRestoreFace` 修复、`v3.5.56-qban` 的睡眠表情选择暂存/醒来恢复修复、`v3.5.55-qban` 的托盘双击可见性边界修复、`v3.5.54-qban` 的转圈/跳跃×非头部身体点击粒子边界修复、`v3.5.53-qban` 的启动自动问好×照顾临时表情/已播放挥手边界修复、`v3.5.52-qban` 的转圈/跳跃×照顾动作边界修复、`v3.5.51-qban` 的睡眠中/唤醒缓出内身体点击×唤醒缓出边界修复、`v3.5.50-qban` 的睡眠中成功照顾×唤醒缓出边界修复、`v3.5.49-qban` 的睡眠中头部点击×唤醒缓出边界修复、`v3.5.48-qban` 的睡眠中托盘问候×唤醒缓出边界修复、`v3.5.47-qban` 的注视压制×环境侧看残留边界修复、`v3.5.46-qban` 的睡前环境侧看残留边界修复、`v3.5.45-qban` 的打盹/躺睡×已播放挥手边界修复、`v3.5.44-qban` 的转圈/跳跃×已播放挥手边界修复、`v3.5.43-qban` 的微行为×唤醒缓出边界修复、`v3.5.42-qban` 的启动问好×拖拽边界修复、`v3.5.41-qban` 的注视×唤醒缓出边界修复、`v3.5.40-qban` 的漫步×唤醒缓出边界修复、`v3.5.39-qban` 的摸头×主动作/唤醒缓出守卫、`v3.5.38-qban` 的问候×主动作/唤醒缓出守卫、`v3.5.37-qban` 的唤醒缓出×主动作守卫、`v3.5.36-qban` 的空投×照顾统一拒绝、`v3.5.35-qban` 的挥手×空投取消、`v3.5.34-qban` 的转圈/跳跃×空投双向互斥、`v3.5.33-qban` 的空投×问候修复、`v3.5.32-qban` 的空投坠落途中拒绝转圈/蹦一下、`v3.5.31-qban` 的照顾/环境临时表情窗口打盹/躺睡修复、`v3.5.30-qban` 的转圈重复触发修复、`v3.5.29-qban` 的睡眠注视边界修复、`v3.5.28-qban` 的转圈/跳跃×漫步暂停、`v3.5.27-qban` 的空投×漫步暂停、`v3.5.26-qban` 的全屏自动隐藏×托盘可见性修复、`v3.5.25-qban` 的启动问好低打扰取消不补发、`v3.5.24-qban` 的打盹时仅成功照顾动作唤醒、`v3.5.23-qban` 的空投坠落途中拒绝打盹/躺睡，以及更早的低打扰/轻养成/Toon 逻辑。
## 本版要点

- 全年龄 Q版 3D 鲸鱼女仆，默认窗口 150×220；模型 35,488 三角 / 28 关节 / 408 morph targets。
- 默认 Toon + 1px 描边；低打扰规则（输入区让位、全屏自动隐藏、托盘免打扰开关）；轻养成与托盘菜单。
- 回归：`_release_e2e.py` 8 场景全部跑完；喂食临时表情窗口内活跃 happy 跨窗口仍保持 smile、发 neutral 0.0 后回落 Auto open；v3.5.68 清醒归零恢复所选 `Smile`/`Blink`（Auto 对照正常）、照顾窗口同伴、v3.5.67 打盹/喂食恢复与 v3.5.66 睡眠情绪忽略均通过。
- `whale_girl_qban.wgm` SHA-256：`B8D0FB5E148B837D21B648310ACE080C9EBF6EF420C857BA059C9136D51FED5D`（未变）
- `whale3d.exe` SHA-256：`67D4CE60653DAC33DE864BDB56CF615E764F70CAA6EB040228AED27B8686B344`（3,793,261 字节，本版更新）
- `wg3d.dll` SHA-256：`9563EC140E1843DBB0CBED5E70D6A039593B52970F68496122E216E87D098E0C`（4,071,156 字节，0.168.0，本版未变）
- 尾/裙逐三角碰撞门禁 `GATE: PASS`（模型未变沿用）；动作惯性包络审计按尾链 gain=3.0 沿用 `GATE: PASS`（模型/引擎未变；细节见 `Q版说明.md`）。

## 已知限制

- 未签名，SmartScreen 会提示未知发布者。
- 解压/安装路径请使用纯英文或数字；中文路径下 2D 卡面层清单可能加载失败（核心 3D 与启动问好不受影响）。
- 惊讶未加汗滴/震惊符号/镜头抖动，v3.5.15 加强后的瞪眼 + 抬眉 + O 形张嘴 + 壳层短促 squash/回弹在 150×220 下已明显可辨；全窗平均像素差相对 neutral 仍偏弱（Q 版表现打磨项，非链路缺陷）。
- 坐姿/躺睡打盹是关节姿态 + 壳层变换而非动画 clip；v3.5.25 起 4 秒触发点遇免打扰/输入/全屏则取消本次启动问好并写 `Wave: greeting skipped (low-disturb ...)`，解除后不再补发；v3.5.26 起全屏自动隐藏期间点托盘显示/隐藏不会再把 `visible_` 改成 false；v3.5.27 起空投坠落整段暂停自动漫步与环境微动作；v3.5.28 起自动漫步期间点转圈/蹦一下会整段暂停漫步并淡出步态、保持原地，结束后恢复；v3.5.29 起坐姿打盹/躺睡期间鼠标移入或残留环境注视不再让头部跟随，唤醒后恢复；v3.5.30 起旋转中再次点「转个圈」记 `Spin: ignored (busy)`，当前旋转结束后再点可正常开始（与「蹦一下」一致）；v3.5.31 起照顾/环境临时表情窗口内点「打个盹」/「躺下睡会儿」不再被 `ignored (busy)`，会立即取消临时表情入睡并在唤醒后恢复原基础表情；v3.5.32 起空投坠落途中点「转个圈」/「蹦一下」记 `ignored (busy)`，落地后再点正常执行；v3.5.33 起空投坠落途中点「打个招呼」记 `Greet: ignored (busy)`，启动 4 秒问好撞上坠落记 `Wave: greeting skipped (dropping)` 并取消，落地后再点正常执行；v3.5.34 起转圈/跳跃进行中点「空投下来」记 `Drop: ignored (busy)` 并丢弃本次请求，动作结束后再点正常执行；v3.5.35 起空投开始时若已有挥手包络在播放，记 `Wave: cancelled (drop)` 并立即结束挥手（沿用 0.50 s IK 淡出收臂），空投仍正常执行，落地后再问候正常；v3.5.36 起空投请求排队或坠落进行中点喂食/洗澡/陪玩/打工/换性格统一记 `Care: ignored (busy)`，不扣金币/冷却、不写存档、不冒粒子不改表情，落地后再点正常执行；v3.5.37 起点醒后的 0.28 s 姿态缓出窗口内点「转个圈」/「蹦一下」/「空投下来」分别记 `Spin/Jump/Drop: ignored (waking)`，缓出结束后重试正常执行（睡眠进行中点这些动作仍即时清除姿态正常执行）；v3.5.38 起转圈或跳跃进行中点「打个招呼」记 `Greet: ignored (busy)`、点醒后 0.28 s 姿态缓出内点「打个招呼」记 `Greet: ignored (waking)`，启动约 4 秒自动问好撞转圈/跳跃记 `Wave: greeting skipped (busy)`、撞唤醒缓出记 `Wave: greeting skipped (waking)`，动作结束后再点「打个招呼」正常执行（睡眠进行中点「打个招呼」仍先缓出唤醒再挥手）；v3.5.39 起转圈或跳跃进行中真实鼠标点击头部记 `Pat: ignored (busy)`、点醒后 0.28 s 姿态缓出内点击坐姿头部记 `Pat: ignored (waking)`，不再冒爱心、触发挥手或写入摸头数值；动作结束后再摸头正常（睡眠中点击仍先唤醒并摸头）；v3.5.40 起打盹/躺睡及点醒后 0.28 s 姿态缓出（`napPoseBlend > 0.0f`）期间自动漫步保持暂停，窗口不再在坐姿缓出时横向滑行、步态不再爬升，缓出结束 `NapPose: self joint overrides cleared` 后自动恢复漫步；v3.5.41 起打盹/躺睡及点醒后 0.28 s 姿态缓出（`napPoseBlend > 0.0f`）期间鼠标注视与环境注视保持关闭（`look: active=0 weight=0.00`），不再在仍盘腿坐姿时提前转头跟随指针，缓出结束后恢复正常跟随；v3.5.42 起启动约 4 秒的一次性自动问好若正好撞上主人按住拖动，记 `Wave: greeting skipped (dragging)` 并取消本次问好，不再在手里挥手或冒爱心，放下后不延迟补发；普通不拖拽启动仍正常问好；v3.5.43 起打盹/躺睡被叫醒后的 0.28 s 姿态缓出（`napPoseBlend > 0.0f`）期间环境微行为暂停调度，不再在仍盘腿淡出时切 `smile`、设置侧看计时或施加冲量，缓出结束后 `Ambient:` 照常触发；v3.5.44 起在挥手包络（托盘问候/摸头/陪玩）尚未结束时点「转个圈」或「蹦一下」，立即记 `Wave: cancelled (spin/jump)` 结束挥手包络并沿用 0.50 s IK 淡出收臂，转圈/跳跃照常执行，动作结束后再问候正常；v3.5.45 起在挥手包络尚未结束时点「打个盹」或「躺下睡会儿」，立即记 `Wave: cancelled (nap/lie)` 结束挥手包络并沿用 0.50 s IK 淡出收臂，打盹/躺睡照常立即开始；v3.5.46 起 `endNap` 醒来时清零睡前 `Ambient: glance` 写入的 `ambientLookUntil`，短打盹后叫醒不再在缓出结束瞬间沿旧方向以满权重（0.55）侧看，醒来后的新环境 glance 与鼠标注视照常生效；v3.5.47 起把 `ambientLookUntil` 清零推广到每帧守卫（`napping || napPoseBlend > 0.0f || dragging || quietNow`），免打扰/全屏/输入区 typing/拖拽解除后也不再沿旧 glance 方向以满权重 0.55 侧看，未被中断的正常环境侧看仍按 2.3 秒窗口生效；v3.5.48 起睡眠中点托盘「打个招呼」先醒来并等 0.28 s 姿态缓出结束后再冒爱心/装挥手 IK（`Greet: deferred (waking)` → `Wave: triggered by tray greet (deferred)`），缓出期间若开始拖拽记 `Greet: cancelled (busy)` 不补发；v3.5.49 起睡眠中点击头部先醒来并等 0.28 s 姿态缓出结束后再冒爱心/装挥手 IK（`Pat: deferred (waking)` → `Wave: triggered by head pat (deferred)`），摸头数值仍在点击当下结算，缓出期间若开始拖拽记 `Pat: cancelled (busy)` 不补发；v3.5.50 起睡眠中成功喂食/清洁/玩耍/工作先醒来，数值/金币/存档/面板即时结算，粒子、冲量、表情与玩耍挥手等 0.28 s 姿态缓出结束后再播放（`Care: deferred (waking)` → `Care: visuals resumed`），缓出期间若开始拖拽记 `Care: cancelled (busy)` 不补发；v3.5.51 起睡眠中或唤醒缓出窗口内点非头部身体，5 颗 Circle 粒子等 0.28 s 姿态缓出结束后再冒（`Tap: deferred (waking)` → `Tap: visuals resumed`），缓出期间若开始拖拽记 `Tap: cancelled (busy)` 不补发；v3.5.52 起转圈或跳跃进行中点喂食/清洁/玩耍/工作统一记 `Care: ignored (busy)`，不扣金币/冷却、不写照顾存档、不冒粒子/改表情/挥手，动作结束后再点正常执行；v3.5.53 起启动约 4 秒自动问好撞上 `careFace` 窗口记 `Wave: greeting skipped (care)`、撞上 `waveUntil` 挥手包络记 `Wave: greeting skipped (waving)`，取消本次问好、不重置挥手计时、不重复冒爱心；v3.5.54 起转圈或跳跃进行中点非头部身体只记 `Tap: ignored (busy)`，不再额外冒 5 颗 Circle 粒子，动作结束后再点正常执行；v3.5.55 起托盘双击在 `WM_LBUTTONDBLCLK` 恢复首次单击前的可见性并吞掉尾随抬起事件，设置窗期间与关闭后保持原隐藏/可见状态（第一次抬起至第二次按下之间仍有双击间隔内瞬时闪动）；v3.5.56 起打盹中从托盘「表情」选 Auto/Open/Blink/Smile 不再切掉闭眼 morph，更新醒来要恢复的基础表情并记 `Face: deferred while sleeping face=...`，醒来后按最新选择恢复（选 Blink 也不再退回旧 `open`）；v3.5.57 起清醒时照顾/环境小开心临时表情（`careFace`）窗口内改选 Blink/Open/Smile 会同步 `careRestoreFace`，到期后恢复用户最新选择，不再按旧基础表情覆盖（环境 perk 与照顾共用同一路径，但直接实测用的是喂食触发）；v3.5.58 起全屏自动隐藏期间右键托盘菜单不再把桌宠自身进程顶成前台清掉 `fullscreen` 或把窗口弹出，菜单关闭后前台还给原窗口，全屏应用退出/最小化后自动恢复显示（全屏右键路径用 1920×1080 无边框置顶 Tk 窗口模拟，未覆盖独占全屏游戏或多显示器混合 DPI）；v3.5.59 起 `WHALE3D_CARE=0` 时托盘隐藏「照顾她」子菜单与照顾状态、忽略全部照顾命令、不读不写 `WHALE3D_CARE_FILE`、不扣数值/不切表情/不冒粒子（默认照顾路径不变）；v3.5.60 起托盘「表情」勾选与设置窗表情下拉改读用户基础选择 `facePref_`，打盹闭眼或照顾临时表情期间不再把临时 `blink`/`smile` 显示成当前选择，打盹中直接点「应用」也不会把基础表情静默改成 Blink、醒来仍恢复原选择（托盘二级菜单勾选未单独做像素断言）；v3.5.61 起 `WHALE3D_MULTI_INSTANCE` 全部按 `atoi==1` 解释，`=0`/非 1 时第二次窗口化启动会静默退出（只验证 0/1，`true`/非数字视为非 1）；v3.5.62 起空投起点取 `min(usable.y - wh - 8, targetY)`，窗口拖到工作区顶部以上时不再先向下闪一帧再弹回，落点高于常规起落线时原地落地（`0 px`，未测 150×220/多显示器/其它 DPI）；v3.5.63 起漫步开启时若窗口已在工作区左/右边界外，按 `speed*dt` 逐帧走回屏内并在进入后正常反弹，不再一帧瞬移到边缘（仅验证 450×660、x=-250 与 x=1600）；v3.5.64 起 `WHALE3D_WAVE=0` 下睡眠唤醒后的摸头爱心、照顾视觉与身体点击 Circle 仍按 0.28 s 姿态缓出结束后恢复，不再被 `waveOn` 块永久吞掉（默认 `waveOn=1` 与托盘问候/启动问好语义不变）；v3.5.65 起空投下坠途中点头部/身体不再触发摸头反馈/数值、挥手 IK、身体 Circle 或 `pick`，统一记 `Pat/Tap: ignored (busy)`，左键按下仍取消空投并接在手里；v3.5.66 起打盹/躺睡中收到 UDP 情绪包整包忽略并记 `Emotion ignored (sleeping)`，不再顶开睡眼或触发 `surprised` 冲量，醒来后新包恢复生效；v3.5.67 起打盹/躺睡与照顾/环境临时表情恢复基础表情改读 `ShellUi::facePref()`，UDP happy 后打盹醒来仍恢复所选 `Smile`/`Blink`、喂食临时笑脸到期仍恢复 `Smile`；v3.5.68 起清醒 UDP 情绪以 `neutral` intensity 0.0 收束到 0 时壳重套 `ui.facePref()`（照顾窗口内优先保持 `careFace`），不再停在 Auto 的睁眼/自动眨眼；v3.5.69 起照顾/环境临时表情 1.6–2.4 s 窗口到期时若 UDP 情绪仍生效（`emotionIntensity > 0.001`）则跳过基础表情写回，保留情绪并记 `Face: care expiry kept active emotion ...`，待情绪收束后再恢复基础表情；不改情绪期间表情优先级，仅验证 450×660（未复测 150×220）。
- 转圈/跳跃的惯性覆盖引擎现成的 3 条弹簧链（尾巴与左右发束），v3.5.16 起尾链运动增益 `3.0`、发束 `1.0`；**裙体本身没有独立弹簧骨**；惯性由虚拟位移折算，不是真实物理角速度积分；水环/气泡为应用层 2D billboard 粒子。
- 许可：Q版应用层为 PolyForm Noncommercial 1.0.0（source-available，非 OSI 开源）；3D 引擎 `wg3d.dll` 为私有专有组件；角色与美术资产仅限个人非商业使用。历史 `main` 分支为 MIT 归档，不适用于本 Q版包。