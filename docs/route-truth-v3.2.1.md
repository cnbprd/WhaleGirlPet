# v3.2.1 路线现状（2026-11-28）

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
| 1B 认知闭环 | SAPI ASR、聊天、edge-tts、情绪桥已在；ASR 不是 Whisper | 新增 `app/asr_whisper.py`；`AsrService` 默认 Whisper，SAPI 兜底；`source` 收口为 `user/llm/agent` | 真实麦克风电平验收；连续识别/流式未做 |
| 1C 3D 身体 | **已有最小 VRM 1.0 + 28 关节 + ozz idle/walk + 4 条 SpringBone + 三帧脸图集** | 加了一层可关的呼吸/重心摆动；补待机 A/B GIF | 不是“从零补身体”；缺 BlendShape/口型深度融合和更完整的美术；呼吸层让待机帧差变大，但仍不是“像活的” |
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
- 语音全链路（麦克风录制，非真人）：`build/asr_joke.wav` 在 USB 扬声器（device 19，48 kHz，3×）播放，Realtek 麦克风录到 4.45 s、RMS `0.245`；Whisper 识别 `你把大肥鱼给我讲个冷笑话。`，`conf=0.757`。这段 `last_utterance.wav` 进 Controller 后，本地 LLM 回复、`tts_speak_count=1`，3D 日志出现 `source=llm face=smile card=expression/happy`。这证明麦克风→Whisper→LLM→TTS→3D 的链路已通；仍不等同于真人说话的最终验收。
- 未完成：本机 Realtek 麦克风端点未静音、音量为 1.0，且能被扬声器回放触发；但真人 12 秒窗口仍 `no_speech`。下一步是让真人靠近麦克风/提高麦克风加强，再跑 `build/test_whisper_live.py`，不要用纯音或静音窗口冒充验收。

## 1C 现有身体的可视证据

`build/body_capture.py` 用系统 Python（Tk + Pillow）在深色背景上只抓 3D 主窗 10 帧，不触发卡面：

- 产物：`docs/demo/whale3d-body-idle.gif`，10 帧、520×680、183,461 B。
- 帧间差异：相对首帧平均差 `0.259–0.743`，变化像素 2,489–6,937；比不加呼吸层的 `0.105–0.258` 明显大。
- 呼吸层：`3d/model.cpp` 的 `applyPoseOffsets()` 在 idle 时给 spine/chest/head 加 3.2 s 周期、约 0.012–0.018 rad 的俯仰，以及 6.4 s 周期的轻微侧摆；`WHALE3D_IDLE_BREATH=0` 可关，`WHALE3D_FREEZE=1` 时自动停，避免污染姿态验收。
- 姿态回归：`3d/tools/pose_accept.py` 在新二进制上 `mean neutral→gaze 0.713`、`neutral→lean 1.161`、`neutral→reset 0.0`；freeze 下呼吸层没有留下残差。
- 这只能证明“有身体、有更明显的微小待机运动”；不能证明“像活的”或 BlendShape/口型已经完成。

## 体积红线（未变）

- `whale3d.exe` 当前 **1,464,320 B**（1.40 MB；比 1,370,112 B 基线 +94,208 B，主要来自本次 1C 呼吸层和重建）。如果后续要严格守住 1.37 MB，再单独做体积回归，不把这 94 KB 当无事发生。
- ASR/LLM/TTS 只在 Python 侧；Whisper 模型在 `runtime/models/asr`，不进 3D exe。
- 2D 卡面仍是过渡表演层；3D 身体补全后卡面退化为气泡/特效，不参与骨骼/服装/拖拽。

## 下一步顺序

1. 真人麦克风验收：设备端点未静音、音量为 1.0，扬声器回放能触发（RMS `0.245`）；缺的只是真人发声。靠近麦克风或用 `WHALE_ASR_GAIN=2..4` 复测，跑 `build/test_whisper_live.py`。不要把纯音幻听当成聊天。
2. 1C：已录现有 VRM 待机（`docs/demo/whale3d-body-idle.gif`，10 帧、帧差 `0.259–0.743`），并加了一层可关的呼吸/重心摆动；下一步决定 BlendShape/口型、换更高质量身体，还是先压回 1.37 MB 体积，而不是重复搭 ozz/SpringBone。
3. 1C 不阻塞 1B 的文本/情绪/TTS；1B 也不等 1C。
4. 阶段 2 工具注册表等 1B 总线稳定后再开。
