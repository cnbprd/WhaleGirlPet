# 大肥鱼认知闭环 v0

独立进程，把「麦克风 → 文字 → 回复 → 语音 → 表情/口型」串起来。不依赖 Qt，
引擎需要先在 47832 监听；调试第二实例时用 `WHALE3D_EMOTION_PORT=47833`。

**不走 Ollama**：三套 GGUF 已灌进 `F:\WhaleGirlPetApp\workspace`，脚本默认直接
加载 `workspace\qwen3.5\4b\qwen3.5-4b.gguf`，用项目自带 `dafeiyu-server`
起本地 OpenAI 兼容服务，全程不启动 Ollama。

主应用 `app/asr_whisper.py` 已同步这套 ASR 策略（本地有 small 就用 small，
否则 base；opencc 繁转简 + 唤醒词近音纠正），语音对话不需要跑本脚本。

## 跑法

```powershell
$py = "F:\WhaleGirlPet\.venv\Scripts\python.exe"
$loop = "F:\WhaleGirlPet\tools\cognitive_loop.py"

# 文本模式：跳过麦克风，最快验证 LLM/TTS/口型
& $py $loop --text "大肥鱼，你觉得今天天气怎么样？"

# WAV 模式：用历史录音跑完整 ASR→LLM→TTS，不用开麦
& $py $loop --wav "F:\WhaleGirlPet\build\cognitive_last.wav"

# 真实麦克风，一轮
& $py $loop --listen

# 连续对话
& $py $loop --listen --loop

# 换模型/音色
& $py $loop --text "你好" --model "F:\WhaleGirlPetApp\workspace\qwen3.5\4b\qwen3.5-4b.gguf"
& $py $loop --text "你好" --voice zh-CN-XiaoyiNeural
```

可选环境变量：

- `WHALE_ASR_MODEL=small`（默认 small；可填 `base`、`tiny` 或绝对路径）
- `WHALE_EMOTION_PORT=47833`（第二引擎实例调试用）
- `WHALE_TTS_VOICE=zh-CN-XiaoxiaoNeural`
- `WHALE_LLM_MODEL=<GGUF 绝对路径>`

## 麦克风现场诊断

先别猜“是不是 ASR 不准”，先确认系统到底有没有收到人声：

```powershell
$py = "F:\WhaleGirlPet\.venv\Scripts\python.exe"
& $py tools\mic_probe.py list
& $py tools\mic_probe.py pick --seconds 1.5
& $py tools\mic_probe.py test --device 31 --seconds 6
```

判读看两个比例，不看总 RMS：

- `hum%` 高、`speech%` 接近 0：输入里只有 50 Hz 工频，麦克风没接到声音，
  常见于“USB 声卡插着、但 Mic 口没插咪头”。
- `speech%` 明显抬起：再跑 `test`，能识别出文字才算现场通过。

找到可用设备后，给主应用指定（独立脚本仍走系统默认输入）：

```powershell
$env:WHALE_ASR_DEVICE_INDEX = "31"      # 按 index
# 或按名字 + 主机 API，换机器更稳：
$env:WHALE_ASR_INPUT_NAME = "USB Audio"
$env:WHALE_ASR_HOSTAPI = "WDM-KS"
```

主应用 `record_utterance` 会先试 16 kHz；WDM-KS 设备拒绝 16 kHz 时，
自动改用设备原生采样率并在每个 50 ms 块内重采样到 16 kHz，不会直接报
`Invalid device`。

## 链路

1. `sounddevice` 16 kHz 单声道，50 ms 一块，能量 VAD（>0.012 起录，静音 0.8 s 收尾）
2. `faster-whisper` **small** int8，`language=zh`，`beam_size=5`，
   `initial_prompt="大肥鱼，鲸鱼娘。"`，`condition_on_previous_text=False`
3. `opencc` t2s 繁转简；再只纠正「那肥鱼/大飞鱼/打肥鱼」这几个唤醒词近音
4. 项目自带 `dafeiyu-server`（`app/local_llm.ServerManager`），
   `format=json` 约束输出 `{"reply","emotion","intensity"}`
5. `edge-tts` 生成 mp3，`av` 解码 24 kHz 单声道
6. 50 ms 一块算 RMS，`level=min(1, rms*7)`，播放的同时 20 Hz 发 UDP：
   `{"emotion","intensity","source":"user","speaking":true,"level"}`

## 实测（2026-12-11 00:28）

同一段 3.10 秒历史录音：

- base：`那肥鱼,你覺得今天天氣怎麼樣?`（繁体 + 唤醒词错）
- small（短 prompt）：`大肥鱼,你觉得今天天气怎么样?`（简体 + 唤醒词对）
- small（长 prompt 列三个称呼）：`鲸鱼娘 鲸鱼娘 鲸鱼娘 鲸鱼娘 你觉得今天天气怎么样?`
  —— prompt 里罗列称呼会让 small 重复偏置，**不要用长 prompt**。
- small 缓存加载 2.2 秒，单次识别 3.08 秒。
- 完整 WAV 轮：回复「好暖和呀，想贴贴你。」happy/0.8，TTS 2.62 秒。

## 现场麦克风验收（2026-12-11 01:05）— PASS

- `mic_live_test.py --device 1 --seconds 8`，用户现场说话：`rms=0.1498`、
  `peak=0.99997`，识别 `大肥鱼,你觉得今天天气怎么样?`，conf `0.92`。
- `cognitive_loop.py --listen` 现场一轮：同一句 ASR → LLM
  `今天天气真好，想和你一起玩` → happy/0.8 → edge-tts 3.29 秒；
  引擎日志 125 个 `speaking=1` 包，level 覆盖 0–1，mouth 峰值 0.89。
- 结论：默认输入 `#1 麦克风 (USB PnP Sound Device)` 在 Python/PortAudio
  下能正常录到人声。之前“全静音”是测试时没人说话、环境噪声低于阈值，
  不是端点故障。
- 独立脚本的固定阈值 `0.012` 会让房间底噪一直触发，常录满
  `max_seconds=12`；主应用 `app/asr_whisper.py` 已用自适应底噪 + 相对
  收尾门限，不要拿独立脚本的 18 秒延迟代表主应用。

## 延迟优化（2026-12-11 01:13）

- `record_utterance` 改为自适应 `_UtteranceGate`：0.35 秒底噪校准，
  门限 `min(median*2.5, median+0.03, 0.10)`，相对跌幅收尾，单轮上限 8 秒。
  离线回放现场 8 秒录音保留 3.65 秒，不再录满 12 秒。
- Whisper 增加 `vad_filter=True`、`best_of=5`、`temperature=0`、
  `without_timestamps=True`；同一段现场录音 ASR **17.0 秒 → 3.48 秒**。
- 系统提示压缩，prompt **165 → 91 token**；引擎线程 **4 → 8**，
  预填 **6.2 → 2.6 秒**，整轮 LLM **11.6 → 7.8 秒**。
- `warm_llm()` 在等麦克风/ASR 时后台加载 LLM，首轮不再串行等模型。
- `gemma4-e2b` 冷加载实测 21 秒，暂不作为首轮快反；主脑仍用 `qwen3.5:4b`。

## ASR 打包自检（2026-12-11 01:20）

打包版新增无界面自检入口，不启动 Qt/GUI：

```powershell
WhaleGirlPet.exe --asr-selftest
```

环境变量：

- `WHALE_ASR_SELFTEST_WAV`：输入 wav，默认仓库 `build\mic_live_test.wav`
- `WHALE_ASR_SELFTEST_OUT`：结果 json，默认 `runtime\asr-selftest.json`

实测打包版 `exit=0`、`ok=true`，识别 `大肥鱼,你觉得今天天气怎么样?`，
conf `0.881`，elapsed `7756 ms`。测试包总 408.6 MB，已含 ctranslate2、
onnxruntime、Silero VAD、OpenCC `t2s` 字典和 portaudio。

## 默认模型：base（2026-12-11 01:35）

同一段 8 秒现场录音，base 1.15 秒、small 3.43 秒，文本一致；1.3 秒短句
base 出「大肥鱼。」，small 幻觉成「看前期怎么样。」。所以
`WHISPER_MODEL` 默认改为 **base**；要 small 显式设
`WHALE_ASR_MODEL=small` 或 `WHALE_ASR_PREFER_SMALL=1`。

打包版 base 自检：加载 0.6 秒、conf 0.894、elapsed 1925 ms，包体
428,431,151 B / 736 文件。

## 新 VAD 现场与安装版 runtime（2026-12-11 01:26）

- `_UtteranceGate` 默认收尾改为 **0.9 秒**（`WHALE_LOOP_END_SILENCE` 可覆盖）。
- 现场第二轮成功触发：门限 0.100、录音 1.30 秒、峰值 0.417，ASR 4.22 秒，
  LLM 约 8 秒，TTS 3.19 秒；日志 `build\live_loop_newvad2.log`。
- 这一轮识别偏短（「看前期怎么样。」），所以把默认收尾从 0.7 调到 0.9；
  离线回放 `mic_live_test.wav` 3.40 秒、`recorder.wav` 2.85 秒。
- small 快照已放到 `F:\WhaleGirlPetApp\runtime\models\asr`（486,213,279 B）；
  测试包指向该 runtime 跑 `--asr-selftest`，加载 small 1.6 秒、exit=0、
  conf `0.881`、elapsed `5454 ms`，结果 `build\asr-selftest-appruntime.json`。

## 已知坑

- `WhisperModel` 默认会联网检查模型，被墙时每次加载卡 40+ 秒；必须
  `local_files_only=True`（缓存缺失时再回退下载）。`HF_ENDPOINT` 已默认
  `https://hf-mirror.com`。
- `build\_socket.py` 是 Blender 辅助脚本，会遮住标准库 `socket`；任何放在
  `build\` 下运行的 Python 脚本都要先把它所在目录移出 `sys.path`。
- 发包不要 burst：必须按播放实时节奏发，否则引擎只推进一帧，mouth 会瞬间归零。
- `runtime/models` 里有 gemma 的 mmproj，可能被误配给 qwen；纯文本对话在
  脚本里把 `ServerManager.mmproj_for` 置空。
- 本机 Ollama 的 `llama-server.exe` 缺失，推理 500；脚本强制走自带引擎。
