# observe 分支同步核对 + viseme 口型链路补测（2026-12-13 晚）

> 对照远端 `cnbprd/WhaleGirlPet` 核对本地工作副本同步状态，并把刚落地的口型链路补上自动化单测。承接 `adult-face-engine-20261213/引擎图集链路与贴片标定.md` 第七节（那条是美术资产线，本篇是引擎/桥接主线）。

## 1. 远端仓库结构（读取结论）

- `main`：**MIT 历史归档分支**，3D 引擎源码/构建脚本已移除，只留运行说明、资源和历史文档。
- `feat/v3.3-observe`：当前开发主线（私有，PolyForm Noncommercial），本地工作副本对应这条线。
- 公开 Release `v3.3.1-toon-dual`（PR #8，merge `ecc376b1`）：Toon 着色器、`passes.json` 描边 pass、v15b adult WGM、Q 表情 WGM、双形态（girl + chibi）；不含引擎 C++ 源码/构建脚本/CI/安装器。

## 2. observe 最近提交（2026-12-13，按时间倒序）

| sha | 主题 | 落点 |
|---|---|---|
| `02196367` | feat(pet): speak with a moving mouth | app/main.py：起播时按文本建音节时间线交给 VisemePlayer，50ms 语音计时器顺带 tick，speechFinished 停清；`WHALE3D_VISEME=0` 关、`WHALE3D_VISEME_MS` 改节奏 |
| `b0bc91b8` | feat(bridge): syllables to visemes | app/emotion_bridge.py + requirements：`pinyin_to_viseme` 剥声母按韵母归五形；`syllabify` 用 pypinyin，缺失返回空回退静态嘴 |
| `e1b804b0` | feat(bridge): timed viseme player | app/emotion_bridge.py：`VisemePlayer` 在 Python 侧按时 cue、cue 间保持上一形（协同发音）、末尾 release_ms 后清空；`build_timeline` |
| `6d8285f9` | feat(bus): authored visemes ride datagram | 3d/emotion_bus.h/.cpp、3d/main.cpp、app/emotion_bridge.py：帧带可选 `viseme/viseme_weight/hasViseme`；`send_viseme()` 在情绪仲裁之外 |
| `a93483aa` | host: scripted viseme track | 3d/main.cpp：`--viseme-track=name:weight@ms,...`，无头帧清五形后按 simTime 交叉fade 相邻关键帧 |
| `1d68e307` | fix(3d): apply --morph overrides + headless CAM_HEAD | 3d/main.cpp：morphOverrides 解析后原先没应用，现已在每次绘制前应用；headless 相机补 CAM_HEAD 取景 |
| `da6881b5` | vendor(engine): 升级 WhaleGirl3DEngine 0.68.0 | vendor/wg3d：dll 3,542,619→3,641,680 B，import lib 391,420→429,200 B，C ABI v1；提示下次升级用 engine 的 `tools/make-vendor-manifest.ps1` 重生成清单 |

## 3. 本地同步核对（逐项实测）

### 3.1 已齐（与 observe 一致）

- `app/emotion_bridge.py`：`VISEMES=("aa","ih","ou","ee","oh")`；`pinyin_to_viseme` / `syllabify` / `viseme_timeline_for_text` / `VisemePlayer` / `build_timeline` / `send_viseme` 均在。
- `3d/main.cpp`：`--viseme-track` 解析与交叉fade、bus 驱动 `liveViseme/liveVisemeWeight`、`morphOverrides` 绘制前应用、`WHALE3D_CAM_HEAD` 取景都在。
- `3d/emotion_bus.h/.cpp`：`hasViseme / viseme / visemeWeight` 字段在。
- `requirements.txt`：与 observe 逐行一致，`pypinyin>=0.55` 标注为可选（缺失回退静态嘴）。

### 3.2 本轮补齐

- venv 原本**未装 pypinyin**（`ModuleNotFoundError`）；已装 `pypinyin 0.55.0`。
- 远端 `tools/test_emotion_bridge.py` 只覆盖情绪仲裁/表单/卡面/TTS，**未给 viseme 写单测**（提交里的 fake-clock 是手工验证）。本地新增 `tools/test_viseme.py`，16 条用例：
  - 拼音映射：提交点名用例 jin/tian/zhen/kai/xin→ih/aa/ee/aa/ih、gui/nv→ee/ou；剥声调数字与空白；未知回退 aa。
  - 分词/时间线：中文返回音节、逐形合法；时间线从 0 起均匀槽位、权重 1.0；`build_timeline` 累计 at_ms 与 gap。
  - `VisemePlayer`：到时触发、cue 间保持上一形不重发（协同发音）、release_ms 后清空并停、乱序输入按 at_ms 排序播放、权重 clamp [0,1]、未知名/负时间拒绝。
  - `send_viseme`：payload 带 `viseme/viseme_weight`、空名清空、未知名拒绝、bridge 关闭不发。

### 3.3 验证结果（实测命令与输出）

- `tools/test_emotion_bridge.py`：**16/16 OK**（基线无回归）。
- `tools/test_viseme.py`：**16/16 OK**。
- 引擎侧冒烟：`whale3d_static.exe --headless --frames=40 --viseme-track=aa:1.0@0,ih:0.8@300,ou:0.7@600,ee:0.6@900` → `gl_error=0x0`、`face=open`、40 帧正常退出，rss 68.1MB / private 100.8MB。

## 4. 不一致与待办（如实标注）

1. **vendor 清单哈希失配**（未自行修复）：磁盘 `wg3d.dll` 3,650,228 B（23:05）、`libwg3d.dll.a` 430,000 B（22:56），均晚于 `engine-manifest.json` 的 `built_at 18:46:45`；manifest 记的 dll 3,641,680 B / sha `612F8FB…`、lib 429,200 B / sha `FDD07606…`，与磁盘实际 sha（dll `EE79601D…`、lib `4DEFF235…`）对不上。性质判断：**二进制在清单生成后又重构建过一次，清单未重生成**，不是文件损坏；但可复现性清单已失配。下次引擎升级后须跑 engine 的 `tools/make-vendor-manifest.ps1` 重出 manifest，不要手改 sha。
2. **viseme 测试未回推远端**：`test_viseme.py` 是本地补充，observe 主线暂无同名文件；如需上游一致，走分支 PR。
3. **时间边界浮点**：`VisemePlayer` 用「秒差×1000」算 elapsed，恰好卡在 ms 整数边界时可能得到 899.999… 而晚一帧触发。生产 50ms tick 下影响可忽略；单测已用「推进到越过边界」规避，未改生产比较逻辑。若后续要精确边界，再把 elapsed 改成 ms 整数累计。
4. 口型时长目前是**等槽位前瞻近似**（每音节 180ms），不是真对齐：edge-tts 中文不发 WordBoundary 事件（提交 `b0bc91b8` 已注明），真实时长要等另一个对齐器。

## 5. 复现命令

```powershell
cd F:\WhaleGirlPet
.\.venv\Scripts\python.exe tools\test_emotion_bridge.py
.\.venv\Scripts\python.exe tools\test_viseme.py
# 引擎口型冒烟（在 engine_adult 目录）
cd build\body\engine_adult
.\whale3d_static.exe --headless --fixed-dt=0.016667 --frames=40 `
  --viseme-track=aa:1.0@0,ih:0.8@300,ou:0.7@600,ee:0.6@900 --shot=t_viseme_smoke.ppm
```
