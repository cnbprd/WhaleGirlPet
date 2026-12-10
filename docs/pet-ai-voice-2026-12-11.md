# Pet AI voice path — local model, emotion bus, local TTS (2026-12-11)

> 定位：桌宠的 AI 不是新开一条管线，而是把已有的 `local_llm` / `asr_whisper` /
> `emotion_bridge` / `tts` 接成一条可测的闭环。模型只在表现层，不进 3D 引擎。

## 1. 已验证的闭环

```text
WAV (SAPI) -> faster-whisper -> text
           -> local llama.cpp (Qwen3.5-4B Q4, 8085)
           -> reply + [[emo:happy:0.9]]
           -> EmotionBridge -> UDP 127.0.0.1:47832
           -> engine applyEmotion / performance / card
           -> local SAPI WAV (QMetaPlayer 播放)
```

`tools/pet_voice_loop_probe.py` 是这条链的一键探针；`tools/pet_ai_probe.py` 只测
文本 -> 情绪包，便于调提示词和桥接。

## 2. 新增/修改

| 文件 | 作用 |
|---|---|
| `tools/pet_ai_probe.py` | 文本 -> 本地模型 -> 解析 `[[emo:...]]` -> UDP 包；默认 dry-run + 47833，`--send` 才发 |
| `tools/pet_voice_loop_probe.py` | WAV -> ASR -> LLM -> 本地 TTS WAV；可选 `--send` |
| `app/local_tts.py` | Windows SAPI 合成 22.05 kHz / 16-bit / mono WAV；无网络 |
| `app/tts.py` | `tts_online=False` 直接走 SAPI；Edge 失败自动降级；`is_enabled()` 只看 `tts_on` |
| `app/main.py` | `_speak` 不再因 `tts_online=False` 静音 |
| `app/panel_v2.py` | 文案改为“优先联网合成 / 本地 SAPI” |

## 3. 实测（2026-12-11）

硬件：GTX 1060 6GB；`llama-vulkan-b12845` + `qwen35-4b-Q4_K_M.gguf`，`-ngl 99`。

| 测试 | 结果 |
|---|---|
| 文本探针 | `今天有点累` -> `摸摸头别难过，我会一直陪着你哦 [[emo:happy:0.8]]`；1.07 s；emotion=happy/0.8 |
| UDP 包 | `emotion=happy intensity=0.8 source=llm card=expression/happy`，`performance` 含 breath/sway/tilt/spring |
| 语音闭环 | ASR `今天天气不错,我想出去玩。` conf 0.83 / 3.4–7.2 s；LLM `好耶！快带上我一起出发吧！[[emo:happy:0.9]]` / 1.2–2.1 s；SAPI 0.25–0.44 s / 165–187 KB；总 5.66–12.3 s |
| 闭环发包 | `--send` 到 47833 mock：`emotion=happy intensity=0.9 source=llm card=expression/happy`，1 packet / 1 card |
| SAPI WAV | 22,050 Hz / 1 ch / 16-bit / 65,788 frames；`wave` 可读 |
| 情绪桥单测 | 16 项 `OK` |

CPU-only 对照：同一 4B 模型约 2.4 tok/s，80 token 要 30 s+，不可用于实时对话；
Vulkan 后约 29 tok/s，11 token 回复 <1 s。**本地 AI 的前提是 GPU 卸载**。

## 4. 模型服务的两个坑

1. **Ollama 当前安装缺 `llama-server.exe`**：`/api/chat` 返回 500
   `llama-server binary not found`。本机改用 `runtime/llama-vulkan-b12845/llama-server.exe`
   或 `runtime/dafeiyu/dafeiyu-server.exe`，OpenAI 兼容 `/v1/chat/completions`。
2. **Qwen3.5 默认 thinking**：不关会把 `max_tokens` 全花在 `reasoning_content`，
   `content` 为空。请求需带 `chat_template_kwargs={"enable_thinking": false}`
   （本机端点）；`pet_ai_probe.py` 已内置。

## 5. 启动方式

```powershell
# 1) 本地模型（Vulkan，8085）
F:\WhaleGirlPet\runtime\llama-vulkan-b12845\llama-server.exe `
  -m F:\WhaleGirlPet\runtime\models\qwen35-4b-Q4_K_M.gguf `
  -c 4096 -ngl 99 --host 127.0.0.1 --port 8085

# 2) 文本 -> 情绪包（dry-run）
F:\WhaleGirlPet\.venv\Scripts\python.exe tools\pet_ai_probe.py --text "今天有点累" --json

# 3) 真正发到 47833 的 mock 总线
F:\WhaleGirlPet\.venv\Scripts\python.exe tools\pet_ai_probe.py --text "今天有点累" --send

# 4) 语音闭环
F:\WhaleGirlPet\.venv\Scripts\python.exe tools\pet_voice_loop_probe.py `
  --wav F:\WhaleGirlPet\build\asr_loop_probe.wav --json
```

## 6. 边界与未做

- 模型进程独立，未链接进 `libwg3d.a`；引擎只收 UDP 情绪帧，不解析 JSON/Prompt；
- `pet_ai_probe.py` 是探针，不是生产聊天入口；生产仍走 `local_llm.py` / `agent_bridge.py`；
- SAPI 音色/韵律弱于 Edge，当前作为离线回退；Edge 可用时仍优先；
- ASR 首次加载 1–2.8 s，base 模型 3.4 s 识别；实时性要求更高需换 small/GPU 或 VAD 前置；
- 未做“打断/回声消除”与双工对话；`tts_online` 关闭时文本不出本机。
