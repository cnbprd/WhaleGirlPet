# 鲸鱼娘 · 3D 情绪总线 v3.2（step 1 + step 1b + step 2 + step 3 + step 4 + step 5）

日期：2026-11-26（step 1–3）/ 2026-11-27（step 4/5）/ 2026-11-28（source 语义收口）

> 历史段落里的 `P_USER` / `P_LLM` / `P_AUTO` 是 Python 仲裁器的内部优先级标签；线上 UDP `source` 已统一为 `user` / `llm` / `agent`。

## 当前状态

v3.2.x 的第一步已经接进 3D 壳：**本机 UDP 情绪参数总线**。它只负责把高阶情绪参数送进 3D 进程，不把 ASR / LLM / TTS 搬进渲染进程。

- 默认监听 `udp://127.0.0.1:47832`，只绑回环地址，不对局域网开放。
- 可用环境变量 `WHALE3D_EMOTION_PORT` 改端口。
- 数据报是 UTF-8 JSON，最小字段 `emotion`；`intensity`、`source` 可选。
- 3D 进程收到后映射到 `open / blink / smile` 基础图集；`speaking` 用第 4 帧（睁眼张嘴）做口型；`sad`/`angry` 另有 v3.3 负向 sidecar（见下）。
- v3.2 step 1b：情绪触发的换脸现在走 **0.16 s 两帧交叉淡化**（shader 内 `mix` 两张图集采样），不再硬切；`blink` 仍保持瞬时闭眼。
- v3.2 step 4：`intensity` 现在是 **neutral→smile 的混合幅度**；`curve.attack_ms` / `curve.release_ms` 控制 0→目标、目标→0 的线性包络，缺省 180 / 420 ms，夹在 40–2000 ms。0.8 强度不再等于“全笑脸”，进/出也不再单帧跳变。
- v3.2 step 5：新增可选 `gaze` / `lean` 姿态层。`gaze` 转 head/neck，`lean` 倾 spine/chest；不带这两个对象的新包会把权重读成 0，等于回正。当前模型没有眼骨/BlendShape，因此 `gaze` 是“转头”而不是“独立转眼”。
- `3d/tools/send_emotion.py` 是手工注入工具，支持 `--attack-ms` / `--release-ms` 以及 `--gaze-*` / `--lean-*`；`3d/tools/emotion_accept.py` 是带截图的黑盒验收，并额外抓 60 ms / 释放阶段画面。

## v3.2 step 2：Python 侧标签与内部优先级仲裁

这一段把“手工注入”推进到“聊天时自动发情绪”。渲染进程仍然只收 UDP，不引入 Python 进程或模型运行时。

- `app/emotion_bridge.py` 负责产生信号、按优先级仲裁，并只在当前有效信号变化时发一个 UDP 包。
- 内部优先级：`P_USER(3) > P_LLM(2) > P_AUTO(1)`。高优先级信号未过期时，低优先级包不会覆盖当前表情。
- 线上 `source` 字段固定为 `user` / `llm` / `agent`，作为阶段 2 工具进度反馈的共用标识；优先级不写进 `source`，只留在 Python 仲裁器内部。
- `user`：显式说法，例如“笑一个”“别难过”“冷静点”；TTL 8 秒，强度 0.75–0.90。
- `llm`：优先读模型回复里的隐藏标签 `[[emo:happy:0.7]]`；模型没给标签时，从回复文本做保守词表兜底；TTL 4 秒。
- `agent`：沿用 `EmotionState.expression_hint()` 和 `mood_score()`；TTL 12 秒，强度 0.15–0.85。
- `main.py` 在用户发话时提交 `user`，在 `_finish_reply()` 提交 `llm`，在 5 分钟情绪衰减定时器里提交 `agent`。
- 系统提示只在 3D bridge 开启时要求模型在末尾附一个隐藏标签；`_polish_reply()` 会在气泡/TTS 前移除标签，用户看不到。

实测：`tools/test_emotion_bridge.py` 6 项单元测试通过；启动 3.1.1 的 `whale3d.exe` 后，`user` 日志为 `Emotion: happy intensity=0.90 source=user face=smile`，`llm` 日志为 `Emotion: sad intensity=0.65 source=llm face=open`。这两条只是本机回环验收，不代表真实 LLM 每次都会输出标签。

## v3.2 step 3：TTS 播放期间保持回复情绪

`P_LLM` 原本只有 4 秒 TTL，长句还没念完脸就掉回 `P_AUTO`。这一步把“真实播放”接进桥，而不是按文本长度猜：

- `AudioManager` 新增 `speechStarted` / `speechFinished` 信号，只在 TTS 的 `speech=True` 播放路径触发；动作音效、试听、普通音频不走这两个信号。
- `main.py` 把两个信号接到 `EmotionBridge.tts_active(True/False)`。
- 开始播放时，把最近一条 `P_LLM` 信号延长到 30 秒；播放结束/被打断时，恢复为 4 秒 TTL，之后照常衰减到 `P_AUTO`。
- 这不是新的优先级：`P_USER` 仍然压过 `P_LLM`；只是让回复情绪覆盖整段语音。

实测：`tools/test_emotion_bridge.py` 当时 7/7 通过（step 4 后 8/8），包含 `llm` 5 秒过期后由 `tts_active(True)` 重新拉起、20 秒仍保持、结束后 5 秒释放的用例；`py_compile` 通过。音频层先用 0.5 秒 WAV 走了一遍 `speech=True`：`play_file=True started=1 finished=1`。之后用 **真实 Edge TTS 11.544 秒 MP3** 跑完整链路：音频 `speechStarted/Finished` 各 1 次，播放中段 `llm` 仍为 `ttl=30.0`，结束后 4 秒由 `main._release_tts_emotion()` 补一条 `agent`；3D 日志出现两次 `Emotion: happy intensity=0.90 source=llm face=smile`（初始 + 播放拉起），中段截图 `docs/_3d_tts_sync_app_mid.png`。

## v3.2 step 4：intensity 包络

这一步只加“幅度 + 时间”两件事，不换表情资源，也不碰 gaze/ASR。

- 协议新增可选 `curve: {attack_ms, release_ms}`；缺省 180 / 420 ms，服务端夹在 40–2000 ms。
- `Model::Impl` 新增 `emotionCurrent`（渲染实际使用的强度）；目标继续存在 `emotionIntensity`；`applyEmotion()` 只设目标，`updateEmotion()` 按 `dt / duration` 线性推进，不按帧数硬编码。
- positive 情绪把 neutral 图集帧 0 与 smile 图集帧 2 按 `emotionCurrent` 混合；negative 情绪走 v3.3 负向贴图（见下），neutral 则把两个覆盖目标都归零、按 release 回落。强度 0.8 现在仍是“80% 的笑/负向混合”，不是二值切换。
- 自动眨眼优先：`draw()` 在 `faceA/faceB == 1` 时不套 emotion 混合，眨完继续用当前强度。
- `WHALE3D_EMOTION_TRACE=1` 时每约 10 ms 写一行 `EmotionTrace t=… current=… target=… active=…`；它只用于验收，不参与渲染。

本轮真实窗口验收（`3d/tools/emotion_accept.py`，27.2 fps，`WHALE3D_FREEZE=1`）：

- 0→0.8：trace 反推起点约 **182 ms**（设定 180 ms）；首个可见样本 `current=0.1889`，满值样本 `current=0.8000`。
- 0.8→0：trace 反推起点约 **353 ms**（满程 420 ms 的 80% 应为 336 ms，差值来自 34 ms 采样间隔）。
- 截图全窗 RGB 平均差：neutral→60 ms **0.117**，60 ms→happy **0.414**，neutral→happy **0.521**；60 ms 帧确实在两端之间。
- 日志：`Emotion: happy intensity=0.80 attack=180ms release=420ms source=acceptance face=smile`；`Emotion: neutral intensity=0.00 attack=180ms release=420ms source=acceptance face=smile`（后者处于释放中，`faceName` 仍报 smile 是预期）。

## v3.2 step 5：gaze / body lean

这一步只加可选姿态层，不换模型、不新增骨骼或 BlendShape。

- 协议新增嵌套对象 `gaze: {x, y, weight}` 与 `lean: {x, y, weight}`；`x/y` 归一化到 `[-1,1]`，`weight` 夹在 `[0,1]`。对象存在但缺 `weight` 时按 1.0；对象完全缺失时按 0。
- `EmotionBus::Frame` 增加 `gazeX/gazeY/gazeWeight`、`leanX/leanY/leanWeight`；`emotion_bus.cpp` 的 `readPose()` 从嵌套对象读取并夹紧。
- `Model::applyGazeLean()` 只写目标值；`applyPoseOffsets()` 在 `updateOzz()` 的 `SamplingJob` 之后、`LocalToModelJob` 之前修改 `ozzLocals` 的局部四元数；自研采样路径由 `applyPoseOffsetsSelf()` 在 `sampleAnimation()` 之后、`computeGlobals()` 之前修改节点旋转。
- 骨骼映射由 `buildOzz()` 记录：`head=5 neck=4 spine=2 chest=3`。`gaze` 最大 yaw 0.38 rad、pitch 0.26 rad，neck 承担 35%、head 承担 65%；`lean` 最大 roll 0.18 rad、pitch 0.12 rad，spine 与 chest 各承担 50%。
- 每个新 UDP 包不带 `gaze`/`lean` 时读取为 0，等于回正；step 5 首次落地时是即时切换，11g 已补 180/420 ms 平滑/回正包络（见后文）。
- 新增 `3d/tools/pose_accept.py`：冻结动画，先抓 neutral，再发 `gaze {x:0.8,y:-0.1,weight:1}`，抓图；再发 `lean {x:0.8,y:0,weight:0.8}`，抓图；最后发空 pose，抓 reset。

真实窗口验收（2026-11-27，默认 ozz，`WHALE3D_FREEZE=1`）：

- 全窗 RGB 平均差（step 5 首版）：neutral→gaze **0.948**、gaze→lean **1.330**、neutral→lean **1.600**；空 pose 回正后 neutral→reset **0.641**。11g 用 `WHALE3D_SPRING=0` 对照后 reset **0.000**，证明首版残差来自头发/尾巴 SpringBone 的独立相位，而不是姿态值未归零；pose 层截图因此默认关弹簧。
- 自研 self 路径另跑一遍：先设 `$env:WHALE3D_ANIMATOR='self'`，再跑同一脚本；neutral→gaze **0.809**、neutral→lean **1.336**、neutral→reset **0.648**；截图 `docs/_3d_pose_self_gaze.png`、`_3d_pose_self_lean.png`。
- 日志：`Pose bones: head=5 neck=4 spine=2 chest=3`；pose 包日志 `gaze=(0.80,-0.10)@1.00 lean=(0.00,0.00)@0.00 source=pose_acceptance face=open`。

## 正常动画与长跑

`3d/tools/emotion_longrun.py` 不设置 `WHALE3D_FREEZE`，使用 `WHALE3D_FACE=auto`、`WHALE3D_CLIP=idle`。11g 起默认 10 分钟、20 秒一轮 `happy 0.8 + gaze` → `lean` → 空包回正，并每 10 秒采 RSS/CPU；旧 90 秒数据只作为历史基线：

- `alive_after_90s=True`；动画前后帧全窗平均差 **0.284**，说明 idle 在动。
- RSS 采样 `67.9 / 67.5 / 67.5 / 67.5 / 67.5 / 67.5 / 67.5 / 67.5 / 67.5 MB`；CPU 采样 `0 / 33.4 / 35.5 / 35.6 / 36.9 / 33.9 / 34.1 / 36.1 / 35.4 %`（首个 0 是 psutil 首次采样的空值）。
- FPS 最小/最大/平均 **25.4 / 28.9 / 27.76**。
- 截图 `docs/_3d_longrun_anim_a.png`、`_anim_b.png`、`_final.png`。旧 90 秒只覆盖单一 idle 和自动眨眼，不等于 24 小时浸泡。

11g 的 10 分钟实测（600 s，20 s 一轮 happy+gaze → lean → 空包回正）：

- `alive_after_soak=True`；动画帧差 **0.284**。
- RSS 起 **67.6 MB** / 止 **67.8 MB**，全样本 **67.2–67.9 MB**；CPU 平均 **35.4%** / 峰值 **38.5%**。
- FPS 最小/最大/平均 **19.7 / 28.9 / 27.68**；最低值来自启动/截图窗口，稳定段约 27–28。
- 截图 `docs/_3d_longrun_anim_a.png`、`_anim_b.png`、`_3d_longrun_10m_mid.png`、`_3d_longrun_final.png`。这是 bounded soak，不是 24 小时无泄漏结论。

## 协议

```json
{"emotion":"happy","intensity":0.8,"source":"manual","curve":{"attack_ms":180,"release_ms":420},"gaze":{"x":0.8,"y":-0.1,"weight":1.0},"lean":{"x":0.8,"y":0.0,"weight":0.8}}
```

| 字段 | 类型 | 说明 |
|---|---|---|
| `emotion` | string | 必填；见下表的映射 |
| `intensity` | number | 0–1；缺省 1.0，越界会夹紧，非有限值回退 1.0；positive 时是 smile 混合幅度 |
| `source` | string | 可选；`manual` / `user` / `llm` / `agent`，只用于日志和后续仲裁 |
| `curve.attack_ms` | number | 可选；0→目标强度的时长，缺省 180 ms，夹在 40–2000 ms |
| `curve.release_ms` | number | 可选；目标→0 的时长，缺省 420 ms，夹在 40–2000 ms |
| `gaze.x` / `gaze.y` | number | 可选；`[-1,1]`，缺省 0；左右/上下转头目标 |
| `gaze.weight` | number | 可选；`[0,1]`；对象存在但缺省 1.0，对象缺失为 0 |
| `lean.x` / `lean.y` | number | 可选；`[-1,1]`，缺省 0；左右/前后倾斜目标 |
| `lean.weight` | number | 可选；`[0,1]`；对象存在但缺省 1.0，对象缺失为 0 |
| `form` | string | 可选；`adult` / `chibi`，缺省保持当前形态；无第二身体时忽略 |

当前图集有 帧 0 睁眼笑脸 / 帧 1 眨眼 / 帧 2 闭眼笑脸 / 帧 3 睁眼张嘴；情绪映射仍是 0/2，帧 3 只给 `speaking` 用，step 4 后映射是：

| `emotion` | 脸部结果 |
|---|---|
| `happy` / `joy` / `excited` / `smile` / `laugh` | 按 `intensity` 从 neutral 混到 smile（0 = neutral，1 = 全 smile）；`intensity=0` 不激活覆盖 |
| `curious` / `thinking` / `interested` | 同上（暂时借用 smile） |
| `neutral` / `calm` / `idle` | 目标 0，按 `release_ms` 从当前强度回到中性 |
| `sad` / `angry` / `tired` / `sleepy` / `bored` | v3.3 路线 A：叠加 `_whale_girl_face_neg.png` 的负向格（sad/angry 闭口与开口各一格）；`speaking=true` 时用 `level`/`speakingBlend` 从闭口混到开口；缺失 sidecar 时退回目标 0 |
| 自动情绪 `P_AUTO` | `EmotionState.expression_hint()` 现在把 `sad` 返回为 `sad`（不再借 `sleepy`），`_AUTO_MAP` 补 `angry`/`sad`/`bored`；负向自动情绪有 0.55 的可见度下限。情绪衰减/对话结束后的低心情会直接落到负向贴图，而不是被吞成 neutral。单测 `build/test_auto_negative.py` 覆盖 angry/sad/tired/calm；隔离 3D 链路 `build/auto_sad_3d3.png` 已确认 `source=agent, intensity=0.55` 显示皱眉/泪滴。 |
| 其他 | 忽略并写日志，不改变当前状态 |

`hold_ms` 仍未实现：当前“保持”由 Python 侧 `P_USER/P_LLM/P_AUTO` 的 TTL 和 TTS 播放期延长负责，渲染侧不需要再叠一层固定 hold。

## 手工验收

先启动 `3d\whale3d.exe`，再在仓库根目录执行：

```powershell
.venv\Scripts\python.exe 3d\tools\send_emotion.py happy 0.8 --attack-ms 180 --release-ms 420
.venv\Scripts\python.exe 3d\tools\send_emotion.py neutral 0
.venv\Scripts\python.exe 3d\tools\send_emotion.py neutral 0 --gaze-x 0.8 --gaze-y -0.1 --gaze-weight 1
.venv\Scripts\python.exe 3d\tools\send_emotion.py neutral 0 --lean-x 0.8 --lean-weight 0.8
```

3D 日志应出现：

```text
Emotion bus: udp://127.0.0.1:47832
Pose bones: head=5 neck=4 spine=2 chest=3
Emotion: happy intensity=0.80 attack=180ms release=420ms source=manual face=smile
Emotion: neutral intensity=0.00 attack=180ms release=420ms gaze=(0.80,-0.10)@1.00 lean=(0.00,0.00)@0.00 source=manual face=open
```

自动截图验收：

```powershell
.venv\Scripts\python.exe 3d\tools\emotion_accept.py
.venv\Scripts\python.exe 3d\tools\pose_accept.py
.venv\Scripts\python.exe 3d\tools\emotion_longrun.py
```

本次实测结果（2026-11-27，dev build）：

- 进程日志：`Emotion: happy intensity=0.80 attack=180ms release=420ms source=acceptance face=smile`；释放日志 `Emotion: neutral intensity=0.00 ... face=smile` 表示仍在释放，不代表卡住。
- 帧率：`fps=27.2`，`update_us=7.33`，与 step 1b 的 27.2 fps / 7.23 µs 基本持平。
- 截图：`docs/_3d_emotion_neutral.png`、`docs/_3d_emotion_crossfade.png`、`docs/_3d_emotion_happy.png`、`docs/_3d_emotion_release.png`、`docs/_3d_emotion_after.png`。
- 包络：trace 显示 0→0.8 约 **182 ms**（设定 180 ms）；0.8→0 约 **353 ms**（按 420 ms 满程的 80% 应为 336 ms，34 ms 采样间隔带来差值）。
- 交叉淡化实测：`neutral -> 60 ms` 全窗 RGB 平均差 **0.117**，`60 ms -> happy` **0.414**，`neutral -> happy` **0.521**（0–255 尺度）；中间帧明显处在两端之间，说明不是硬切。

## 交叉淡化实现

- `Model::Impl` 增加 `faceFrameB`、`faceMix`、`faceTransition`；`setFace("open"/"smile"/"auto")` 与 `toggleSmile()` 调 `startFaceTransition()`。
- `updateFace()` 在过渡期间按 `dt / 0.16 s` 递增 `faceMix`，完成后把 B 帧写回 A；自动眨眼仍走瞬时帧。
- shader 增加 `uFaceFrameB` 与 `uFaceMix`；脸部 UV 同时采 A/B 两帧后 `mix`，身体 UV 不变。
- GL 函数加载表新增 `glUniform1f`；`draw()` 在无过渡时让 B=A、mix=1，避免采样到旧目标帧。

## 强度包络实现

- `emotion_bus.h/.cpp` 的 `Frame` 增加 `attackMs/releaseMs`，解析 `curve.attack_ms` / `curve.release_ms`；缺省 180 / 420 ms，夹在 40–2000 ms。
- `model.h/.cpp` 的 `applyEmotion()` 只写目标强度；`updateEmotion()` 用 `dt / duration` 线性逼近，到 0 时清 `emotionActive`。
- `draw()` 在 smile 覆盖有效且不是眨眼帧时，令 `uFaceFrame=0`、`uFaceFrameB=2`、`uFaceMix=emotionCurrent`；这样强度 0.8 就是 80% 的笑，而不是二值切换。
- `WHALE3D_EMOTION_TRACE=1` 输出 `EmotionTrace`，是开发验收开关，默认关闭。

## 姿态层实现

- `emotion_bus.h/.cpp` 的 `Frame` 增加 `gazeX/gazeY/gazeWeight`、`leanX/leanY/leanWeight`；`jsonObject()` 找到嵌套对象，`readPose()` 读 `x/y/weight`，对象缺失 weight=0、对象存在但缺 weight=1，x/y 夹 [-1,1]，weight 夹 [0,1]。
- `Model::Impl` 增加目标值 `gazeX/gazeY/gazeWeight`、`leanX/leanY/leanWeight` 和平滑后的 `*Current` 值；`applyGazeLean()` 只存目标。
- `updatePose(dt)` 用 180 ms attack / 420 ms release 线性逼近 6 个值；`applyPoseOffsets()` 和 `applyPoseOffsetsSelf()` 使用 `*Current`，所以包到达/空包回正都不会瞬切。
- `WHALE3D_POSE_TRACE=1` 每 100 ms 输出 `PoseTrace gaze=(x,y)@weight lean=(x,y)@weight`，用于确认中间态。
- `applyPoseOffsets()` 在 ozz `SamplingJob` 之后、`LocalToModelJob` 之前，把 `head/neck` 的局部四元数绕本地 X/Y 轴旋转，把 `spine/chest` 做小角度 roll/pitch；`applyPoseOffsetsSelf()` 在自研 `sampleAnimation()` 之后、`computeGlobals()` 之前改 `Node::r[]` 并 `recompose()`。
- `buildOzz()` 用节点名记录 `head/neck/spine/chest` 索引并写 `Pose bones` 日志；`main.cpp` 收到包后调用 `applyGazeLean()`，日志增加 `gaze=(...)@... lean=(...)@...`。
- 每个新包不带 `gaze`/`lean` 时，`Frame` 的 weight 默认 0；因此空包会回正，不保留上一次姿态。

## ASR 输入层（2026-11-27 SAPI / 2026-11-28 Whisper）

- `app/asr_service.py` 默认关闭；构造后不录音，按钮/热键显式 `arm_once()` 后才启动一次 `VoiceWorker`，结束自动关闭。
- v3.2.1 默认后端改为 `app/asr_whisper.py`：`sounddevice` 16 kHz 单声道录音 + 能量 VAD + faster-whisper `base` CPU int8。模型优先从 `runtime/models/asr` 的本地快照加载，不再每次启动都联网校验。
- 依赖缺失、模型下载失败或解码失败时，同一段录音自动交给 `voice_cmd.recognize(min_conf=0.30)` 的 Windows SAPI 兜底；`WHALE_ASR_BACKEND=sapi` 可强制旧路径。低置信度假词仍返回空文本，不伪造指令。
- 识别文本仍走 `main._on_voice()` → `send_chat()` → `emotion_bridge.user_text()`；线上 `source=user`，3D 只收情绪包。
- 文件级闭环实测（`build/test_whisper_e2e.py`）：`别难过，笑一个。` → Whisper `conf=0.858` → `user happy 0.9` → 8 秒 TTL 后被 `llm happy 0.9` 接替；UDP 抓到两包，`curve` 完整；Edge TTS 合成 16,848 B MP3。
- 真人麦克风最终验收（2026-11-28）：Realtek 板载麦克风（device 1，16 kHz 单声道）。固定 12 秒窗口 `build/human_mic_12s.wav` 实录 11.84 s，RMS `0.1185`、峰值 `1.000`；Whisper 识别 `你好大肥鱼,给我讲一个笑话。你好大肥鱼,给我讲一个冷笑话。`，`conf=0.914`、`no_speech_prob=0.013`。这是用户本人对着麦克风发声，不是扬声器回放。
- 实时 VAD 路径（同一真人，和 app 的 `record_utterance→Whisper` 一致）：`build/mic_live_gui.py` 自动开窗 → `asr_whisper.recognize()` 录到 2.95 s、RMS `0.0945`；识别 `大肥鱼,给我讲一个冷笑话。`，`conf=0.878`。录音保留在 `build/human_mic_live.wav`。
- 之前失败的根因已定位：不是权限、静音或驱动，而是 Realtek 在麦克风加强下底噪 RMS≈`0.083`，旧 VAD 阈值 `floor*3.2≈0.27` 高于真人语音的 0.09–0.12 RMS，能量门把整句判成 `no_speech`。现改为 `max(base, min(floor*2.0, floor+0.03))`，并让 `WHALE_ASR_RAW_FALLBACK` 默认开启（`0/false/no` 关闭）：VAD 漏检时把整段 raw 窗口再送 Whisper。
- 真人录音全链路：`build/human_mic_live.wav` → Controller 本地 LLM 回复 → `tts_speak_count=1` → 3D 日志出现 `source=llm face=smile card=expression/happy` 与 `Sprite card: expression/happy`；证据 `build/human_live_chain.log`。固定 12 s 版本同样通过，证据 `build/human_chain.log`。
- 旧限制说明已被上面的真人验收推翻：端点未静音（`GetMute=0`、标量音量 `1.0`）不是问题；底噪高时旧门槛才是问题。
- 低电平诊断开关：`WHALE_ASR_GAIN=2..4` 可线性放大输入；`WHALE_ASR_VAD_MULT`（默认 2.0）和 `WHALE_ASR_VAD_MARGIN`（默认 0.03）可调 VAD 门槛；`WHALE_ASR_RAW_FALLBACK=0` 可关闭 raw 窗口兜底。

## 1C 说话粗口型（2026-11-28）

- 协议新增可选 `speaking` 布尔字段：TTS 真实播放开始时 `true`，结束时缺省/`false`。旧渲染器忽略该字段，不崩。
- Python 侧 `EmotionBridge.tts_active(True/False)` 现在同时带 `speaking`；若还没有 LLM 情绪信号，用 `neutral 0.35` 兜底，保证系统提示音也能动嘴，而不是只在有情绪标签时动。
- 3D 侧 `Model::setSpeaking()` 在 `speaking=true` 时，从 face 帧 0（睁眼）混合到专用嘴部张开帧 3；帧 3 由帧 0 的眼睛加放大的嘴部贴片组成，因此嘴动时眼睛不再一起动。`level:0..1` 是主驱动：RMS 包络经 26 Hz attack / 12 Hz release 平滑后决定开口比例（约 `0.05 + 0.85*level`），只保留 5.5 Hz 小幅度 flutter 防“冻嘴”，不再是固定正弦主导。`WHALE3D_SPEAK_MOUTH=0` 可关。
- 应用层音频播放验证：用真实 Qt 音频层 `ctl.audio.play_file(<tts_cache>.mp3, speech=True)` 播放已有 TTS 缓存，3D 日志依次出现 `speaking=0 → speaking=1 → speaking=0`，证据 `build/speaking_audio.log`。这证明 `speechStarted/speechFinished -> EmotionBridge -> UDP -> 3D` 已通。
- 完整 TTS 验证：`_speak("鲸鱼娘现在开始真实说话测试。", priority=2)` 走 Edge TTS 合成→本地播放，`speak_count=1`、`last_error` 为空，3D 日志 `speaking=1` 后回 `speaking=0`，证据 `build/speaking_realtts.log`。边界是单句短文本，不代表连续长文本已验收。
- 音量驱动验证：同一句通过 Controller 播放时，Python 50 ms 定时器读取 `audio.speech_level()` 并发送 `level`；3D 日志 `speaking=1` 连续出现 `level=0.79 mouth=0.30`、`level=0.84 mouth=0.68`、`level=0.38 mouth=0.57` …，停止后 `speaking=0 mouth=0.05 → 0.00`，证据 `build/mouth_realtts3d_blinkfix.log`。开口由 RMS 包络 + attack/release 主导，不再由固定 5.5 Hz 正弦单独控制；仍不是音素级对齐。修过一个细节：`target` 原先在 `blinking` 时被清零，导致说话中眨眼后嘴部包络突然掉到 0.01–0.04；现改为眨眼只遮罩渲染（`faceA !=1 && faceB !=1`），不打断包络。
- 嘴部 A/B（2026-11-29）：`docs/demo/whale3d-mouth-level.png` 三格（`level=0.1` / `level=0.9` / `speaking=false`）；相对 stop 帧的面部区域平均差分别为 `2.723` / `7.462`，说明开口幅度随 RMS level 明显变化，且帧 3 与帧 0 的眼睛都保持睁开。另：GLB 内嵌的旧图集第 4 格是空白，运行时会优先读取同目录的 `_whale_girl_atlas.png`（日志 `Atlas override`）；加载时还会抽查第 4 格，若 99% 以上是近白像素（老包里的三帧图集）就打印 `Atlas mouth frame: missing/blank` 并禁用嘴部覆盖，宁可没有口型也不白脸。body 区改由顶点色承担，避免外部图集右缘把身体染成肤色。证据 `build/mouth_envelope_accept4.log`、`build/build_mouth_atlas_fix3.log`、`build/atlas_guard_old.log`、`build/atlas_guard_new.log`。这是单帧/短句对比，不是逐帧唇形同步。
- 边界：这是**粗口型/开合**，不是 BlendShape、不是音素级 lip-sync；音量只缩放开合幅度，不做字音对齐，不能证明“嘴型对得上字”。



## 1C 路线 A 负向表情（2026-11-29）

- 新增 `assets/models/_whale_girl_face_neg.png`，2048×256，四格 512×256：sad 闭口、angry 闭口、sad 开口、angry 开口。它和主图集同宽，所以 shader 仍按 0.25 的格宽取样，不需要改 Python 协议。
- `model.cpp` 在 `Model::draw()` 绑定第二张纹理到 `GL_TEXTURE1`；片元着色器用 `uNegFace` 取 0/1 格，再用 `uSpeakBlend` 混到 +2 的开口格，最后按 `uNegMix` 叠到主图集。`applyEmotion("sad"/"angry")` 会设置负向目标；`neutral` 把目标归零，按 release 包络回落。`WHALE3D_FACE=sad` / `angry` 可用于固定帧验收。
- 证据：`build/negface4_sad.png`、`build/negface4_sad_speak.png`、`build/negface_angry_shot2.png`；裁图 `build/negface4_sad_crop.png`、`build/negface4_sad_speak_crop.png`、`build/negface_angry_crop2.png`；日志 `build/whale3d_negface_sad.log`、`build/whale3d_negface4_speak.log`、`build/whale3d_negface_angry2.log`。`3d/tools/test_headless_smoke.py --exe 3d/whale3d.exe --frames 60` 通过。
- 边界：负向眼眉、泪滴、红眼线是**贴图绘制**，不随头部角度遮挡；仍是 atlas 表情，不是 BlendShape/面骨。真正的音素级表情和嘴型需要路线 B 的带 morph target/面骨 GLB。

step 1 / 1b / 4 / 5 已解决“参数进得来、脸能平滑切、强度有幅度和时间曲线、头和身体能做小角度姿态”。以下仍属于 v3.2.x 后续：

1. **姿态层限制**：`gaze` 目前只转 head/neck 骨，没有眼骨或 BlendShape，视觉上接近“转头”而不是严格“转眼”；11g 已加 180/420 ms 平滑/回正包络；10 分钟 soak 覆盖 idle + 自动眨眼 + 周期姿态，仍不是 24 小时浸泡。
2. **ASR/TTS 闭环**：显式单句输入已从 SAPI 扩展到 faster-whisper；真人对着 Realtek 麦克风说一句，已经走过 `record_utterance→Whisper→main.send_chat→本地 LLM→TTS→3D`；`send_chat` 仍会调用 `emotion_bridge.user_text()`，带显式情绪词的句子能产生 `user` 包；回复能产生 `llm` 和表情卡。剩余是连续识别、流式识别和音素级口型；TTS 侧只做到播放期延长 `llm` TTL。
3. **标签可靠性**：`llm` 的隐藏标签依赖模型遵循提示；小模型可能不输出，当前用回复词表兜底。跨云端/本地/Ollama 三后端的实际命中率还没有统计。
4. **仲裁边界**：当前是固定优先级 + TTL，不是“打扰预算”；用户连续说话时不会主动降频，后续可按会话强度再加节流。

## 双形态 `form`（2026-12-03）

- `Frame` 新增可选 `form`；`adult` 显示成年体，`chibi` 显示 Q 版体，空值保持当前。
- 渲染器只有在启动时带 `--form2=` 才会加载第二副身体；未带时 `form=chibi` 只写一行忽略日志，不崩。
- 两副身体都接收 emotion / speaking / gaze / lean / performance；切换只改 `SceneNode::visible`，不重建模型。
- Python `EmotionBridge.set_form()` 立即发当前情绪 + form；`main.py` 把 2D 的 `loli/mature` 映射到 `chibi/adult`，启动时按已保存的 2D 形态预置，不额外发空包。
- 细节与代理验收见 `docs/dual-form-architecture.md`。



- 新增 `emotion_bus.cpp` 后，`whale3d.exe` 从 1,315,840 B 增至 **1,321,472 B**（+5,632 B；其中 1,024 B 是版本资源）。
- 交叉淡化（step 1b）后 dev exe 为 **1,322,496 B**，SHA256 `5139593C63050D63572B4663763290274422975176923204B26D285C0C1EF769`。
- 强度包络（step 4，含可选 trace）后 dev exe 为 **1,324,544 B**，SHA256 `5D909D8B2F82BB65AF8966F623C0BFEFA18E86DF07D5F300D8E828DE24345119`；相对 step 1b 增加 2,048 B。
- 姿态层（step 5）后 dev exe **1,331,712 B**，SHA256 `A2FE019740E65D182AA2B3E79B9EB364259544AFB7ED02783472E2F28DA43792`；相对 step 4 增加 7,168 B。运行时负载（exe + `SDL3.dll` + `whale_girl.vrm`）为 **7,068,523 B**。
- 平滑/长跑（step 6）后 dev exe **1,332,224 B**（+512 B），SHA256 `FB8B7D6455F640CDCC444FA023C579EAE43CECFA62B94D49DE1B2B826BD27CA3`；运行时负载 **7,069,035 B**。
- 版本资源改为 `3.2.0.0` 后重建，尺寸不变，SHA256 `AF46843D36A802049ED9ABEE90598E2875D604936B4759359A626741CB4D9D6A`；该 exe 已打进 **v3.2.0-dev 便携 ZIP** 和 **3.2.0-dev 测试安装包**。
- 仅链接系统 `ws2_32.dll`，没有引入新运行时 DLL。
- 1C 呼吸层与说话粗口型（2026-11-28）后 `whale3d.exe` **1,465,344 B**；2026-11-29 振幅驱动 + 外部图集修复后 **1,466,880 B**，再加老图集空白帧保护后 **1,467,904 B**；1C 路线 A 负向表情 sidecar 后 **1,469,952 B**（+2,048 B），相对 1,370,112 B 基线 +99,840 B；`WHALE3D_IDLE_BREATH=0` / `WHALE3D_SPEAK_MOUTH=0` 可分别关掉待机呼吸和粗口型。用户已明确不再严格守 1.37 MB；体积仍记录，后续若需要再单独做回归。
- 只绑 `127.0.0.1`，不监听 `0.0.0.0`；没有认证，本机任意进程都能注入，这也是当前开发阶段的预期边界。
- v3.2.0-dev 已有便携 ZIP 和测试安装包；v3.1.2 仍是最新稳定安装版（`WhaleGirlPet-Setup-3.1.2.exe`）。
