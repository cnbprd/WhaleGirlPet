# 鲸鱼娘 · v3.2.1 路线现状（2026-11-28）

这份文档只回答一个问题：**当前代码实际站在哪里，哪些是“没开始”，哪些是“已经跑通但没写进发布说明”**。不把计划当完成，也不把旧发布文案当事实。

## 两条线

```text
认知线：ASR -> LLM/意图 -> TTS/工具 -> 情绪/意图 UDP 总线
表现线：3D 主窗口 + 2D 表情卡 -> 3D 身体(VRM/ozz/SpringBone) -> 表情/口型
```

两条线通过 `127.0.0.1:47832` 的 UDP JSON 解耦。Python 侧不进入 `whale3d.exe`；3D 进程只消费包。

## 阶段坐标

| 阶段 | 代码事实 | 这轮做了什么 | 还差什么 |
| :--- | :--- | :--- | :--- |
| 0 3D 壳 | 透明/置顶/穿透/托盘/in-place 换模已在 v3.0.28 | 未改 | 无 |
| 1A 表现接收端 | v3.2.0-sprite：UDP + 17 张卡 + 卡面 TTL | 未改 | 无 |
| 1B 认知闭环 | SAPI ASR、聊天、edge-tts、情绪桥已在；ASR 不是 Whisper | 新增 `app/asr_whisper.py`；`AsrService` 默认 Whisper，SAPI 兜底；`source` 收口为 `user/llm/agent`；新增 `ContinuousVoiceWorker` 与 `AsrService.listen_continuous` | 真人单句已验收；连续按轮听已实现并离线验收；流式逐字 ASR 未做，不能说成全双工 |
| 1C 3D 身体 | **已有最小 VRM 1.0 + 28 关节 + ozz idle/walk + 4 条 SpringBone + 四帧脸图集（含专用嘴部帧 3）** | 加了一层可关的呼吸/重心摆动；补待机 A/B GIF | 不是“从零补身体”；缺 BlendShape/口型深度融合和更完整的美术；呼吸层让待机帧差变大，但仍不是“像活的” |
| 2 Agentic | 未开始 | 不启动 | 工具注册表、8 轮循环、权限门 |
| 3 记忆/主动 | 2D 雏形，未与 3D 决策合并 | 不启动 | SQLite/向量记忆、桌面事件总线、打扰预算 |
| 4 系统级 | 远期 | 不启动 | MCP 工具层、端云分工、可撤销副作用 |

## 1C 的口径纠正

用户路线表写“1C 未做（发布说明未提 VRM/ozz/SpringBone）”，但仓库实际已有：

- `3d/assets/models/whale_girl.vrm`，351,708 B，VRM 1.0 容器，19 humanoid bones。
- `whale_girl.glb`：2,076 triangles、28 joints、1 animation。
- 运行日志：`ozz ready: 28 joints, clips=idle/walk`、`Model springs: 4 chains, vrm=0`。
- `3d/README.md` 第 1 节写明“stage 10: VRM body + spring bones + emotion bus”。

所以 1C 不是“没有 3D 身体”，而是**发布说明没有把已有身体层写出来，且表现质量/口型/BlendShape 还没到目标**。下一步若做 1C，先做“现有身体能不能待机摆尾”的录屏验收，再决定是换模型、加 BlendShape，还是把 2D Verlet 参数烘焙进 VRM；不要重复实现已有的 VRM/ozz/SpringBone 底座。

## 1B 这轮的验收证据

- `build/test_whisper_e2e.py`：`别难过，笑一个。` → Whisper `conf=0.858` → `user happy 0.9` → 8 s TTL 后 `llm happy 0.9`；UDP 2 包，`curve` 完整；Edge TTS 16,848 B MP3。
- 真实 `whale3d.exe` 日志：`source=user face=smile card=expression/happy`、`source=llm face=smile card=expression/happy`，两次 `Sprite card`。
- 文字版全链路：本地 LLM 回复 → `tts.speak_count=1` → 3D 收到 `source=llm` 和表情卡（`build/fullchain3d.log`）。
- `tools/test_asr.py`、`build/test_asr_ui.py`、`build/test_whisper_controller.py`、`tools/test_emotion_bridge.py` 10/10 通过。
- 连续按轮听（2026-11-28，11-29 补暂停中止）：`ContinuousVoiceWorker` 循环走同一条 `record_utterance→Whisper` 路径，连续发文本事件，不因一句识别成功而关闭；`AsrService.listen_continuous()` 在 `Ctrl+Alt+C` 开/关。TTS 播放期间主 ASR 用 `pause_event` 暂停，`record_utterance` 每 100 ms 检查暂停：TTS 一开始就丢弃当前半截录音并返回 `paused`，避免把鲸鱼娘自己的声音转成文字；另起 `WakeBargeWorker` 只认唤醒词（见下），命中才停 TTS 并立即恢复主 ASR。离线验收 `build/test_asr_continuous.py` 用两段真人 WAV：`build/human_mic_live.wav` → `大肥鱼,给我讲一个冷笑话。`（`conf=0.878`），`build/human_mic_12s.wav` → `你好大肥鱼,给我讲一个笑话。你好大肥鱼,给我讲一个冷笑话。`（`conf=0.914`），2 个文本事件、耗时 6.78 s；`build/test_asr_service_continuous.py` 验证服务层 `states=[true,false]`、两个结果后自动收束；`build/test_asr_continuous_pause.py`：暂停 0.8 s 期间 0 文本，释放后 2 文本、`6.18 s`，证据 `build/asr_continuous_pause.log`。边界：这是“一句一录一识别”的连续按轮，不是流式逐字，也没有做真人连续两轮的现场复测。
- 语音全链路（麦克风录制，非真人）：`build/asr_joke.wav` 在 USB 扬声器（device 19，48 kHz，3×）播放，Realtek 麦克风录到 4.45 s、RMS `0.245`；Whisper 识别 `你把大肥鱼给我讲个冷笑话。`，`conf=0.757`。这段 `last_utterance.wav` 进 Controller 后，本地 LLM 回复、`tts_speak_count=1`，3D 日志出现 `source=llm face=smile card=expression/happy`。这证明麦克风→Whisper→LLM→TTS→3D 的链路已通。
- 真人麦克风验收（2026-11-28，已完成）：Realtek 板载麦克风（device 1）固定 12 秒窗口 `build/human_mic_12s.wav` 实录 11.84 s、RMS `0.1185`、峰值 `1.000`；Whisper 识别 `你好大肥鱼,给我讲一个笑话。你好大肥鱼,给我讲一个冷笑话。`，`conf=0.914`。实时 VAD 路径（`build/mic_live_gui.py`，即 app 的 `record_utterance→Whisper`）同一真人录到 2.95 s、RMS `0.0945`，识别 `大肥鱼,给我讲一个冷笑话。`，`conf=0.878`，录音 `build/human_mic_live.wav`。这是用户本人发声，不是扬声器回放。
- 真人录音全链路：`build/human_mic_live.wav` 进 Controller 后本地 LLM 回复、`tts_speak_count=1`，3D 日志 `source=llm face=smile card=expression/happy`；证据 `build/human_live_chain.log`。
- 真人连续两轮现场验收（2026-11-29，app16）：`build/voice_trace_app16_retest.log` 记录第一句 `大肥鱼给我讲个冷笑话。`（`conf=0.874`，录音 3.0 s，整轮 11.0 s）和第二句 `大肥鱼,打开面吧。`（`conf=0.874`，录音 2.6 s，整轮 8.2 s，归一成 `打开面板`，`command` 事件已落盘）。面板窗口实际创建并显示（`设置`，rect `1088,122–1764,1031`），证据 `build/live_retest_app16_panel_clear.png`；用户现场确认 TTS 有出声。另一轮重复 `大肥鱼有我讲个冷笑话。` `0.835` / `大肥鱼打开面板。` `0.837` 也成功。TTS 播放期间说命令仍会排到 TTS 结束后，trace 可出现 20 秒级整轮耗时；这不是识别失败。1B 已补唤醒词打断代码（见下条），真人现场仍待复测。
- TTS 唤醒词打断（2026-11-29，代码已接，离线验证）：`WakeBargeWorker` 在 TTS 播放期按 1.3 s 固定窗采麦，专用 `base` Whisper（约 1.0–1.2 s 解码，不占主 `small` 模型）；只接受以 `大肥鱼`/`大肥魚`/`鲸鱼娘` 开头、`conf>=0.45` 的文本。`AudioManager` 把 TTS 输出 duck 到 0.30，命中后 `TTSService.interrupt()` 清空合成队列并停播，`AsrService` 立即解除 pause，不再等 600 ms 尾巴。离线混音 `build/mix_wake_30.wav`（TTS 0.30 + 真人 `大肥鱼给我讲一个冷笑话。`）识别为 `大肥鱼给我讲一个冷笑话。` `conf=0.762`，TTS-only `我在呢,今天天气不错。` 不触发；`build/test_wake_barge.py`、`build/test_barge_service.py`、`build/test_main_barge.py` PASS，覆盖唤醒命中、服务信号和非阻塞停止。边界：这是“唤醒词打断”，不是全双工；只在连续听模式启用，TTS 文本本身含唤醒词时整句跳过；真人现场已在 app17 隔离实例通过（见下）。
- 实时并发声学探针（2026-11-29，非真人）：`build/test_barge_acoustic.py` 用 `AudioManager` 的真实 `QMediaPlayer` 播放 8.4 s TTS（`duck=0.30`），同时把 `build/human_mic_live.wav` 从 USB 输出播放，Realtek 麦克风录音；`WakeBargeWorker` 两次都命中 `大肥鱼`，`conf=0.528/0.550`，单窗解码 `1.049/1.424 s`，命中后 TTS 停止、输出音量恢复 `0.8`；日志 `build/barge_acoustic_usb.log`、`build/barge_acoustic_usb2.log`。这证明 **实际播放链路 + duck + 实时短窗监听** 能工作，但人声仍是预录回放，不是用户本人现场发声；真人近距离复测仍需做。
- app17 隔离现场（2026-11-29 07:08–07:10，2/2，带延迟计时）：`build/run_barge_live_test.py` 用独立 APPDATA 和独立 Qt 共享内存 key 启动第二实例，不碰 app16；启动后自动开连续听，并每 26 s 播一段长 TTS。`build/barge_live_profile/runtime/voice_trace.log` 记录两条 `barge_wake text=大肥鱼 conf=0.527/0.521`，`window_ms=1536/1590`、`decode_ms=1077/1102`、`wake_ms=2614/2692`；桌面截图 `build/barge_live_after_wake.png` 显示右侧测试实例气泡 `在呢，说吧。`。`wake_ms` 是从短窗起点算到唤醒信号，用户真实开口在窗口内，所以它是上限，不是“从开口点算”的精确值。测试实例随后已关闭。这是 **带实际 TTS 播放和现场麦克风输入的 app 级验证**，不是离线混音；仍没有把 duck 0.30 的音量折中交给用户确认。
- 07:08 第一次 app17 计时出现 `window_ms=1603 / decode_ms=12344 / wake_ms=13947`，不是产品慢，而是测试启动器的隔离 bug：它把整个 `paths.runtime_dir()` 指向临时 profile，`_model_dir()` 也跟着变成空的临时目录，wake 模型找不到 base，回退成 main 的 `small`，所以单窗解码 12.3 s。启动器补 `WHALE_ASR_MODEL_DIR=<repo>/runtime/models/asr` 后，base 加载 1.3 s、单窗解码 1.077/1.102 s；13.9 s 这条只作为测试环境记录，不能算产品延迟。
- 延迟优化实测：`WakeBargeWorker` 现在默认 `WHALE_ASR_WAKE_BEAM=3`、`WHALE_ASR_WAKE_VAD=1`；`WHALE_ASR_WAKE_BEAM=1/2` 或 `WHALE_ASR_WAKE_VAD=0` 在实时声学探针里没有稳定命中，不能为了省几百毫秒把唤醒词漏掉。真实 app17 的 base 模型加载 1.3 s，单窗解码 1.077/1.102 s，短窗到唤醒信号 2.614/2.692 s。
- duck 对比：`WHALE_BARGE_DUCK=0.30` 在实时声学探针和 app17 现场均命中；`0.40`、`0.60` 各跑一次都没有 `barge_wake`（日志 `build/barge_duck_040.log`、`build/barge_duck_060.log`），所以 0.30 是目前唯一有证据的可用点；要放大 TTS 音量就只能接受更低的唤醒命中率。
- 早期失败对照：把 TTS 0.30+真人混成单文件后从扬声器播放、再用麦克风录，Whisper 只得 `鱼娘。鱼娘。` 或 `大肥鱼４`（`conf=0.453`），所以不能拿单文件回放当现场证据。实时并发探针改用 Qt 实际播放 + 独立 USB 人声播放后通过，说明失败根因主要是单文件回放的声学链失真，而不是 worker 逻辑。
- 唤醒模型路径修正：`_local_model_path(root, size)` 之前会无条件返回 `WHALE_ASR_MODEL_PATH`，导致 `base` 唤醒模型实际加载成主 `small`，窗口解码 3.3 s；现改为 `use_explicit` 只对主模型启用。修正后 `base` 实际从 `runtime/models/asr` 的本地 snapshot 加载，1.2–1.5 s 窗口解码约 1.0–1.2 s。
- 失败根因已修：Realtek 底噪 RMS≈0.083 时旧 VAD 阈值 `floor*3.2≈0.27` 高于真人语音的 0.09–0.12 RMS；现改为 `max(base, min(floor*2.0, floor+0.03))`，并默认开启 raw 窗口兜底（`WHALE_ASR_RAW_FALLBACK=0` 关闭）。

## 1C 现有身体的可视证据

`build/body_capture.py` 用系统 Python（Tk + Pillow）在深色背景上只抓 3D 主窗 10 帧，不触发卡面：

- 产物：`docs/demo/whale3d-body-idle.gif`，10 帧、520×680、183,461 B。
- 帧间差异：相对首帧平均差 `0.259–0.743`，变化像素 2,489–6,937；比不加呼吸层的 `0.105–0.258` 明显大。
- 呼吸层：`3d/model.cpp` 的 `applyPoseOffsets()` 在 idle 时给 spine/chest/head 加 3.2 s 周期、约 0.012–0.018 rad 的俯仰，以及 6.4 s 周期的轻微侧摆；`WHALE3D_IDLE_BREATH=0` 可关，`WHALE3D_FREEZE=1` 时自动停，避免污染姿态验收。
- 姿态回归：`3d/tools/pose_accept.py` 在新二进制上 `mean neutral→gaze 0.713`、`neutral→lean 1.161`、`neutral→reset 0.0`；freeze 下呼吸层没有留下残差。
- 说话粗口型（2026-11-29 更新）：协议沿用可选 `speaking` / `level`；Python `tts_active(True/False)` 在 TTS 开始/结束发 `true`/缺省，`tts_level()` 由 50 ms 定时器读 `audio.speech_level()`。3D 用 face 帧 0（睁眼）与专用嘴部帧 3（帧 0 眼睛 + 放大嘴部贴片）混合，`level` 是主驱动：RMS 包络经 26 Hz attack / 12 Hz release 平滑后决定开口（约 `0.05 + 0.85*level`），只保留 5.5 Hz 小幅 flutter 防冻嘴；旧客户端缺省按 `1.0`。`WHALE3D_SPEAK_MOUTH=0` 可关（`WHALE3D_FREEZE=1` 时也冻结）。关键修复：GLB 内嵌图集第 4 格是空白，运行时会优先读同目录 `_whale_girl_atlas.png`（日志 `Atlas override`）；若外部图集第 4 格仍 99% 近白（老包），加载时打印 `Atlas mouth frame: missing/blank` 并禁用嘴部覆盖，避免白脸；body 区改用顶点色，避免外部图集右缘把身体染成肤色。证据 `docs/demo/whale3d-mouth-level.png`：相对 stop 帧的面部区域平均差 `level=0.9→7.462`、`level=0.1→2.723`；眼睛保持睁开。真实 TTS 日志 `speaking=1` 出现 `level=0.79 mouth=0.30`、`level=0.84 mouth=0.68`、`level=0.38 mouth=0.57`，停止后 `mouth=0.05→0.00`，证据 `build/mouth_realtts3d_blinkfix.log`。修过一个细节：原 `target` 在眨眼时被清零，导致说话中眨眼后嘴部突然掉到 0.01–0.04；现改为眨眼只遮罩渲染、不打断包络。边界是单句短文本，不是音素级唇形同步。
- 这能证明“待机有微小运动、TTS 播放时嘴部开合且幅度随音量变化”；不能证明 BlendShape 或音素级口型：嘴部用专用 atlas 帧 3（帧 0 的睁眼脸 + 放大的嘴部贴片），眼睛不再跟嘴动，但仍不是骨/BlendShape 口型。证据 `docs/demo/whale3d-mouth-level.png`（面部区域差 `2.723` / `7.462`）和 `build/mouth_realtts3d_blinkfix.log`。

### 1C 资产边界复核（2026-11-29）

- `3d/assets/models/whale_girl.glb` 只有 1 个 mesh、1 个 skin、1 个 animation，`primitives` 的 `targets` 数量为 **0**，`extensionsUsed` 为空；即当前 GLB **没有 BlendShape/morph target，也没有 VRM 表情扩展或面部骨骼**。
- 因此不能靠改协议或 `model.cpp` 直接做音素级 lip-sync；当前可做的仍是 atlas 帧 0/3 的开口包络。要继续 1C，只有两条真实路线：换/生成带 BlendShape 或面骨的新 GLB；或保留 atlas，另做多 viseme 帧 + 文本/音素时间表。路线未拍板前不把现有开口说成音素级。

### 1C 路线 A 负向表情已实现（2026-11-29）

- 资产：新增 `3d/assets/models/_whale_girl_face_neg.png`，2048×256，四格 512×256：sad 闭口、angry 闭口、sad 开口、angry 开口。生成脚本 `3d/tools/make_face_neg.py` 只改脸图，不动 VRM 网格/骨骼。
- 渲染：`model.cpp` 把负向贴图作为第二张 GL 纹理绑定到 `GL_TEXTURE1`；片元着色器按 `uNegFace`（0/1）取闭口格，再按 `uSpeakBlend` 混到 +2 的开口格，最后按 `uNegMix` 叠到主图集。`sad`/`angry`/`tired`/`sleepy`/`bored` 会进入负向分支；缺失 sidecar 时只打日志并退回旧图集。
- 自动情绪：`EmotionState.expression_hint()` 的 `sad` 从 `sleepy` 改为 `sad`；`EmotionBridge._AUTO_MAP` 补 `angry`/`sad`/`bored`，并给负向自动情绪加 0.55 可见度下限（0.28 的 sad 叠加在 smile 底图上仍读成笑）。这样情绪衰减、对话结束后的低心情会直接触发负向脸，不再被吞成 neutral。单测 `build/test_auto_negative.py`：angry/sad/tired/calm 四例 PASS（angry/sad/tired 均 0.55，calm 回 neutral 0.424）；3D 隔离端口实收 `Emotion: sad intensity=0.55 source=agent`，截图 `build/auto_sad_3d3.png` 可见皱眉/泪滴。
- 协议：Python 侧不需要改。既有 `emotion` 字段已经是 `sad/angry/...`，3D 的 `applyEmotion` 现在消费它；`face` 日志会显示 `sad` 或 `angry`。
- 现场证据：`WHALE3D_FACE=sad` → 日志 `Negative faces: loaded ... (2048x256)`、`face: sad`；截图 `build/negface4_sad.png` / `build/negface4_sad_speak.png`，裁图 `build/negface4_sad_crop.png` / `build/negface4_sad_speak_crop.png`；angry 截图 `build/negface_angry_shot2.png` / `build/negface_angry_crop2.png`。UDP 隔离验收 `WHALE3D_EMOTION_PORT=47901`，发送 `sad 0.9` 后日志 `face=sad`，发送 `speaking:true level:0.8` 后截图嘴部张开，发送 `neutral` 后 `face=open`。
- 边界：这是 **UV 图集负向表情 + 音量开口**，不是 BlendShape、面骨或音素 viseme；眼眉/泪滴/红眼线是纹理绘制，不能随头部角度产生真实遮挡。真 lip-sync 仍需路线 B 的新 GLB。

### 2026-11-29 用户六项拍板与执行

1. **巨丑 demo 换掉**：落地页 hero 改为 `docs/demo/whale3d-demo.png`，去掉了灰褐发片遮脸；`whale3d-demo.gif` 也换成同一张干净静帧，caption 改为“3D 渲染演示；深色底为演示背景，非桌面实拍”。
2. **路线 B 开启**：技术样机 `VRoid_V110_Female_v1.1.3.vrm` 审计为 1,116 morph target、70 组 VRM 表情、左右眼骨；新增 `3d/tools/inspect_face_rig.py` 和 `docs/1c-route-b.md`。样机只做技术验证，不是最终鲸鱼娘美术。
3. **v3.3 暂不公布**：不 push、不发 Release、不替换生产 exe/安装器；版本号不动。
4. **sad 自动情绪补卡面**：`assets/expressions/sad.png` 已生成并进 18 卡图集，`emotion_bridge`/`asset_bridge` 映射和 7 项测试通过；18 卡可见验收已重跑，`expression/sad` 可见。
5. **负向表情多角度验收**：新增 `WHALE3D_CAM_YAW` 验收相机，0° / ±30° / 说话开口都要看；`build/negface_multiview/faces.png` 证明路线 A 在 ±30° 已露馅，单角度验收不再算通过。
6. **duck 0.30 定**：0.30 为最终值；0.40/0.60 不再复测，除非换唤醒词解码器或麦风硬件。

## 体积约束（已放宽）

- `whale3d.exe` 当前 **1,469,952 B**（1.40 MB；比 1,370,112 B 基线 +99,840 B，主要来自 1C 呼吸层、说话粗口型/音量包络、图集覆盖/空白帧保护、负向表情贴图分支与重建）。用户已明确不再严格守 1.37 MB；这个增量仍记录在案，后续需要时再单独做体积回归，不假装没发生。
- 本地 v3.3 mouth dev 包：`3d/whale3d-whale-girl-v3.3-mouth-dev.zip` **3,227,609 B**，SHA256 `FC8E4938A2C000313B73C9133E4546C0F084C6C6D002450576F648295F520B1F`，含 38,726 B 四帧图集；已解压到干净目录启动，`Atlas override`、VRM 加载、sprite 层和真实 TTS 口型日志均通过。它不是正式 Release，也没有新安装器。
- 本地 v3.3 route A 包：`3d/whale3d-whale-girl-v3.3-negface-dev.zip` **3,210,388 B**，SHA256 `C2CBD69BD78C19C5260EFFB5DC9135DCAE753E05C50BEA9DC9997636575EC96E`；exe **1,469,952 B**、版本资源 **3.3.0.0**，含 94,672 B 负向 sidecar。干净解压启动日志 `Negative faces: loaded ... (2048x256)`、`face: sad`。
- 本地测试安装器：`dist/3d/WhaleGirlPet-Setup-3.3.0-negface-dev.exe` **4,945,759 B**，SHA256 `033969DF68AC4C79C46637D232D814DFC49D94B79E02B9B8F2AE3175975795E2`；使用 `WhaleGirlPet3D-Test-Negface` 隔离 AppId，静默安装 exit 0，安装目录 exe 版本 3.3.0.0、sidecar 加载和 `face:sad` 通过，静默卸载 exit 0。仍未公开发布。
- ASR/LLM/TTS 只在 Python 侧；Whisper 模型在 `runtime/models/asr`，不进 3D exe。
- 安装包缺口（2026-11-29）：`build.ps1` 目前 `--exclude-module numpy`，`WhaleGirlPet.spec` 的 `EXCLUDES` 也排除 `numpy`，且没有显式收集 `faster_whisper/ctranslate2/sounddevice/av/tokenizers`；源码运行有这些依赖，但按现有 PyInstaller 配置打出的安装包会回退 SAPI，**barge-in 不会在安装包版自动可用**。若下一步要发带 barge 的安装包，必须先补 ASR 运行时并做冻结包实测，不能把源码通过当成安装包通过。
- 2D 卡面仍是过渡表演层；3D 身体补全后卡面退化为气泡/特效，不参与骨骼/服装/拖拽。

## 下一步顺序

1. 真人麦克风验收：已完成。Realtek 固定 12 s 与实时 VAD 两条都通过；旧 `no_speech` 的根因是高底噪把旧 VAD 阈值抬到 0.27，不是权限/静音。连续按轮听（`Ctrl+Alt+C`）已实现并用两段真人 WAV 离线验收，TTS 开始时会中止当前半截录音（`build/test_asr_continuous_pause.py`）；唤醒词打断代码已接，离线混音、实时并发声学探针和 app17 隔离现场均 PASS（app17 `wake_ms=2614/2692`）。duck 已由用户拍板 **0.30**。仍未做流式逐字 ASR，不要把连续按轮说成“全双工语音”。下一步只剩两件：定 barge-in 默认开/关、补安装包 ASR 运行时。
2. 1C：待机呼吸（`docs/demo/whale3d-body-idle.gif`）和说话粗口型（`docs/demo/whale3d-mouth-level.png`）已落地；路线 B 技术样机的 morph 渲染通路已打通并过 0/±30/说话 12 张矩阵，证据 `docs/1c-route-b-morph.png` / `docs/1c-route-b-morph-faces.png`；**最终鲸鱼娘美术仍未拍板**，下一步是样机换皮 vs 按 52 blendshape 规范重做。
3. 1C 不阻塞 1B 的文本/情绪/TTS；1B 也不等 1C。
4. 阶段 2 工具注册表等 1B 总线稳定后再开。
