# 鲸鱼娘桌宠 · WhaleGirlPet

> 住在 Windows 桌面上的 3D 鲸鱼娘。透明、置顶、可点击穿透；会走、会打工、会聊天。

> **项目状态（2026-12-20）**：GitHub **Latest** 仍是 `v3.2.0-sprite`；3D 女仆主线已在 `feat/v3.3-observe` 上以 **Pre-release [`v3.4.3-test`](https://github.com/cnbprd/WhaleGirlPet/releases/tag/v3.4.3-test)**（2026-12-19，资产基线 `v218`，安装包未签名）公开测试发布。3D 身体已完成本机多轮精修（真人比例、表情、长卷发、女仆头饰、耳鳍、鲸尾与 36 条物理弹簧），当前仍在预发布阶段，改动与实测见 [`CHANGELOG.md`](CHANGELOG.md) 和 [`docs/release-3.4.3-maid-v218.md`](docs/release-3.4.3-maid-v218.md)。2D 源码、素材和历史 Release 保留作归档/回滚，不再作为后续发布目标。路线与边界见 [`DECLARATION.md`](DECLARATION.md) 和 [`docs/3d-engine-roadmap-2026-11-28.md`](docs/3d-engine-roadmap-2026-11-28.md)；公开可见度计划见 [`docs/visibility-plan.md`](docs/visibility-plan.md)。

> **分支与许可（2026-12-15）**：`main` 是 **MIT 历史归档分支**（停在 `v3.3.1-toon-dual`，代码按 MIT）；新版本在 `feat/v3.3-observe` 及后续 Release，代码按 PolyForm Noncommercial 1.0.0。旧 MIT 副本无法收回，版本分界与允许/禁止用途见 [`LICENSE-SCOPE.md`](LICENSE-SCOPE.md)，MIT 原文保留在 [`LICENSE-MIT`](LICENSE-MIT)。

<p align="center">
  <img src="assets/ui/pet_flat_256.png" width="220" alt="项目应用图标：Q 版鲸鱼娘（透明底）">
  <br>
  <sub>应用图标 · Q 版鲸鱼娘（与托盘 / 窗口 / exe 图标同源）</sub>
</p>

<p align="center">
  <strong>3D 桌面壳主线 · C++/SDL3/OpenGL · 本地大模型/语音 · 2D PySide6 历史归档</strong>
</p>

<p align="center">
  <a href="https://github.com/cnbprd/WhaleGirlPet/releases/latest"><img src="https://img.shields.io/github/v/release/cnbprd/WhaleGirlPet?style=flat&logo=github&color=6e40c9" alt="Latest Release"></a>
  <a href="LICENSE"><img src="https://img.shields.io/badge/License-PolyForm%20Noncommercial-8957e5?style=flat" alt="License"></a>
  <a href="https://github.com/cnbprd/WhaleGirlPet/stargazers"><img src="https://img.shields.io/github/stars/cnbprd/WhaleGirlPet?style=flat" alt="Stars"></a>
  <a href="https://github.com/cnbprd/WhaleGirlPet/discussions"><img src="https://img.shields.io/badge/Discussions-open-2f6f4f?style=flat" alt="Discussions"></a>
</p>

<p align="center">
  <a href="https://github.com/cnbprd/WhaleGirlPet/releases/latest"><strong>下载最新版</strong></a>
  ·
  <a href="https://cnbprd.github.io/WhaleGirlPet/">在线预览</a>
  ·
  <a href="docs/3d-engine-roadmap-2026-11-28.md">路线图</a>
  ·
  <a href="docs/3d-transition.md">3D 技术记录</a>
</p>

---

## 这是什么

一个**本地优先**的 Windows 桌面搭子：不是只会漂浮的动图，而是把 3D 角色、桌面任务、语音、记忆和提醒缝在一起的小应用。

- **透明 3D 壳**：C++/SDL3/OpenGL，窗口透明、置顶、拖拽，卡面区域外的点击可穿透；角色会跟着鼠标转头、抬眼。
- **不是云服务**：账号、聊天、记忆、TTS 缓存默认跟安装文件放在一起；安装目录不可写才回退 `%APPDATA%`，可离线。
- **早期但可跑**：3D 渲染、VRM、SpringBone、17 张卡面、情绪 UDP 总线、无头回归都已落地；认知层还在从 2D 迁移。

> 如果这个“桌面搭子”方向对你有用，点一个 Star 就是最直接的投票；也欢迎在 [反馈帖](https://github.com/cnbprd/WhaleGirlPet/discussions/1) 里提场景和 bug。

## 下载

**3D 女仆预发布（推荐测试）**：[`v3.4.3-test`](https://github.com/cnbprd/WhaleGirlPet/releases/tag/v3.4.3-test)（2026-12-20 刷新 v309 重打包，Pre-release）

| 文件 | 用途 |
|---|---|
| `WhaleGirlPet-Setup-3.4.3-maid-v218.exe` | Windows 安装包（3D 女仆主线，生产 AppId `WhaleGirlPet3D`，内置摸头手势壳）；未签名，先校验 SHA256 |
| `WhaleGirlPet-Setup-3.4.3-maid-v218.exe.sha256` | 安装包校验值（SHA256 应为 `417f5c6fdffd6f6f141c802759ed916890d245986547dc93ffcf635e3bf291fe`） |
| `whale3d-maid-v218-dev.zip` | 便携包；解压后运行包内 `whale3d.exe` |

该预发布包未签名，SmartScreen 可能提示“未知发布者”；请先 `Get-FileHash .\WhaleGirlPet-Setup-3.4.3-maid-v218.exe -Algorithm SHA256` 核对，再决定是否运行。完整说明、已知限制与验证证据见 [`docs/release-3.4.3-maid-v218.md`](docs/release-3.4.3-maid-v218.md)。

**当前 Latest 稳定公开版**：[`v3.2.0-sprite`](https://github.com/cnbprd/WhaleGirlPet/releases/tag/v3.2.0-sprite)（2026-11-28 发布）

| 文件 | 用途 |
|---|---|
| `WhaleGirlPet-Setup-3.2.0-sprite.exe` | Windows 安装包；默认装到 `F:\WhaleGirlPetApp`（无 F 盘则回退），目录页可改 |
| `whale3d-whale-girl-v3.2-sprite.zip` | 便携包；解压后运行 `whale3d.exe` |
| `whale3d.exe` | 单独 exe，适合已经装过 3.1.2 的用户替换 |
| `*.sha256` | 安装包校验值；当前未签名，SmartScreen 可能提示“未知发布者” |

安装包和 exe 仍为 `NotSigned`：项目没有代码签名证书，SignPath Foundation 申请已于 2026-11-27 被拒。先核对 `.sha256` 再决定是否运行；不要用自签名冒充正式发布。

## 当前 3D 主线

3D 引擎叫 **鲸鱼娘**；为兼容已有安装包、快捷方式和脚本，可执行文件仍保留历史文件名 `whale3d.exe`，窗口标题和文档用“鲸鱼娘”。

`v3.2.0-sprite` 仍是 GitHub Latest；3D 女仆主线已推进到预发布 [`v3.4.3-test`](https://github.com/cnbprd/WhaleGirlPet/releases/tag/v3.4.3-test)（资产 `v218`：188 joints / 36 springs / 119,661 tris）。下表是 `v3.2.0-sprite` 公开版的能力概览；新主线的能力、验收与已知限制见 [`docs/release-3.4.3-maid-v218.md`](docs/release-3.4.3-maid-v218.md)：

| 能力 | 状态 |
|---|---|
| 透明无边框 3D 窗口、置顶、拖拽 | 已通；420×620，OpenGL 3.3 |
| 点击穿透 / Win11 托盘固定 / 同进程 in-place 换模 | 已通；真实鼠标和四轮内存实测在 `docs/3d-transition.md` |
| 角色格式 | 最小 VRM 1.0 `3d/assets/models/whale_girl.vrm`，19 humanoid bones + 4 条两骨 SpringBone |
| 基础动画 | ozz 采样 idle/walk；自研采样保留 A/B |
| 头发/尾巴二次动力学 | 已通；窗口位移惯性输入，`WHALE3D_SPRING=0` 可关闭 |
| 情绪参数总线 | v3.2 step 1/1b/4/5 已通；本机 UDP `127.0.0.1:47832`；`happy 0.8` 是 80% 的笑，`curve.attack_ms/release_ms` 控制进出包络；可选 `gaze/lean` 转 head/neck、倾 spine/chest，见 `docs/3d-emotion-bus.md` |
| 姿态层 | v3.2 step 5 已通；可选 `gaze` / `lean` 小角度骨旋转，180/420 ms 平滑/回正；只是“转头”不是眼骨/BlendShape，见 `docs/3d-emotion-bus.md` |
| 认知层 | Python 侧已接情绪桥：内部 `P_USER / P_LLM / P_AUTO` 仲裁，线上 `source=user/llm/agent` 发本机 UDP；ASR 已接 `faster-whisper`（SAPI 兜底），支持单句和热键连续按轮听，不直接进 3D 渲染；TTS 播放期延长 `llm` TTL，并驱动 3D `speaking`/`level` |
| 情绪桥 | v3.2 step 3 已通；聊天发送/回复/情绪衰减三路接入，TTS 实际播放期间延长 `llm`，3D 端日志可看到 `source=user/llm`，见 `docs/3d-emotion-bus.md` |
| 说话粗口型 | v3.3 已通；TTS 播放时 `speaking=true` 驱动 face 帧 0↔专用嘴部帧 3；`level` 为 RMS 包络主驱动（attack/release 平滑），眼睛不再跟嘴动；运行时优先读取外部 `_whale_girl_atlas.png`，并检测第 4 格是否空白，老包缺帧时自动禁嘴部而不是白脸；仍不是 BlendShape/音素口型，见 `docs/3d-emotion-bus.md` |
| 2D 卡面层 | v3.2 sprite 已接 3D 主循环；17 张 `expression/*` / `action/*` 卡通过 UDP `card` + `card_ttl_ms` 触发，TTL 淡入淡出，右下角绘制；设计上只扩窗口 region、不进入 `hitTest`，真实点击穿透仍待采样；见 `docs/sprite-layer.md` |

细节：[`3d/README.md`](3d/README.md)、[`docs/3d-transition.md`](docs/3d-transition.md)。下面的“功能概览”是 2D 历史归档能力，不代表当前 3D 核心包已全部迁移。

---

## 功能概览

| 模块 | 能力 | 说明 |
|---|---|---|
| 桌宠本体 | 透明无边框、始终置顶、拖拽、站立/走/跑/摔倒/翻滚 | 真透明合成（不用硬边蒙版），窗口外扩 18% 给动作留活动余量 |
| 养成系统 | Lv / 经验 / 金币 / 饱食度 / 心情 / 亲密度 | 投喂四种零食，拍拍涨好感，频繁戳会抗议 |
| 打工任务 | 写工作总结、学习知识点、清理临时目录 | 完成结算金币与经验，清理只动临时目录 |
| 时间管理 | 定时任务、喝水 / 久坐提醒、22 点休息 | 夜间自动切换成低活动量 |
| 聊天 | 流式对话、气泡模式、聊天面板 | 支持 OpenAI 兼容 / 智谱 / Ollama / dafeiyu.cpp 本地模型 |
| 语音 | Edge TTS + 本地 SAPI 回退 + 8 种方言人格 + 真人音色提炼 + 唤醒词 | 唤醒词：`大肥鱼`、`你好，大肥鱼`、`你好，<当前角色名>`；`tts_online=false` 时文本不出本机 |
| 记忆与知识 | 长期记忆、知识库、联网搜索 | 对话里自动召回 |
| 环境播报 | 天气、科技新闻、全屏自动躲避、拔电省电 | 全屏应用时自动隐藏，退出全屏回来 |
| 桌面维护 | 满屏跑撞图标掉落与复位、桌面擦除、垃圾清理 | 图标掉落后会自己慌张地摆回去 |
| 安全体检 | 启动项 / 防火墙 / 补丁 / 账号风险分项检查 | 只读检查项与本地模拟修复，不做破坏性操作 |
| 外观 | 多形态多皮肤、三档主题（跟随系统 / 浅色 / 深色）、macOS 风格侧边栏面板 | 主题读注册表 `AppsUseLightTheme` |
| 更新 | GitHub Releases 检查 + 分块下载 + SHA256 校验 | 同版本不提示，装机版自动调安装器 |

---

## 快速开始

### 方式一：3D 核心包（当前主线）

3D 主线最新公开预发布是 [`v3.4.3-test`](https://github.com/cnbprd/WhaleGirlPet/releases/tag/v3.4.3-test)（2026-12-19，Pre-release）；`v3.2.0-sprite` 仍是 GitHub Latest，`v3.2.0-dev` 与 `v3.1.2` 是更早版本；历史资产都在 [Releases](https://github.com/cnbprd/WhaleGirlPet/releases)。

| 文件 | 说明 |
|---|---|
| `WhaleGirlPet-Setup-3.4.3-maid-v218.exe` | 当前 3D 女仆预发布安装包；未签名，请先核对 `.sha256` |
| `whale3d-maid-v218-dev.zip` | 当前 3D 女仆预发布便携包，解压即用 |
| `WhaleGirlPet-Setup-3.2.0-sprite.exe` | 当前 Latest 公开安装包；目录页可改安装位置 |
| `whale3d-whale-girl-v3.2-sprite.zip` | Latest 对应的公开便携包 |

安装包当前未签名；SmartScreen 若提示“未知发布者”，请先对照同名 `.sha256` 校验，再选择“更多信息 → 仍要运行”。受信任代码签名方案和接入条件见 [`docs/code-signing.md`](docs/code-signing.md)。

### Code signing policy

Status (2026-11-27): the SignPath Foundation application was reviewed and **not approved**. SignPath cited insufficient public adoption/visibility signals (GitHub stars, forks, contributors, external references) and invited a reapplication after the project gains broader recognition. The current Release artifacts remain unsigned and Windows may show “Unknown publisher”; details in [`docs/code-signing.md`](docs/code-signing.md) and [`docs/signpath-response-2026-11-27.md`](docs/signpath-response-2026-11-27.md).

We do not use a self-signed certificate as a substitute for a trusted signature. If a trusted certificate is obtained, the signing scope will be the Windows artifacts: `whale3d.exe` and `WhaleGirlPet-Setup-<version>.exe`. Authors / reviewers / approver: [cnbprd](https://github.com/cnbprd) (repository owner); all team members use MFA for GitHub and the signing service. Full policy: [`CODE_SIGNING_POLICY.md`](CODE_SIGNING_POLICY.md). Privacy statement: [`PRIVACY.md`](PRIVACY.md).

2D 安装包是历史归档，不再作为新版本发布目标；下表只用于旧 Release 说明：

| 文件 | 说明 |
|---|---|
| `WhaleGirlPet-Setup-x.y.z.exe` | 2D 安装包，含开始菜单与卸载项（历史） |
| `WhaleGirlPet-x.y.z-portable.zip` | 2D 免安装，解压即用（历史；onedir：根目录里是 `WhaleGirlPet.exe` + `_internal\`，别只拖走 exe） |
| `WhaleGirlPet-x.y.z-source.zip` | 源码快照（历史） |
| `*.sha256` | 校验值，`certutil -hashfile <文件> SHA256` 对比 |

### 方式二：3D 应用层构建（引擎为预编译依赖）

```powershell
git clone https://github.com/cnbprd/WhaleGirlPet.git
cd WhaleGirlPet
powershell -ExecutionPolicy Bypass -File 3d\build.ps1
.\3d\whale3d.exe
```

`3d\build.ps1` 编译应用层 `main.cpp` / `shell_ui.cpp` / `sprite.cpp` 等，并链接
`vendor/wg3d/lib/libwg3d.dll.a` 导入库，运行时加载 `vendor/wg3d/bin/wg3d.dll`；引擎实现源码
在私有仓 `WhaleGirl3DEngine`，不在公开仓，也不需要 `git submodule update`。工具链、SDL3、
预编译 DLL 版本和边界说明见 [`vendor/wg3d/README.md`](vendor/wg3d/README.md) 与
[`docs/engine-boundary.md`](docs/engine-boundary.md)。

### 方式三：2D 源码运行（历史归档）

```powershell
py -3.11 -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
.\.venv\Scripts\python.exe app\main.py
```

> 本地大模型（可选）：把 `dafeiyu.cpp` 运行时与 `.gguf` 模型放到 `runtime/`，程序会自动探测；不装则退回在线接口。
> 想让她能看屏幕（本地视觉）：再放一份与主权重配套的 `mmproj*.gguf`（例如 `gemma4-e2b-it.gguf` 配 `mmproj-gemma4-e2b-f16.gguf`）到同一目录，启动时自动加 `--mmproj`。

### 打包自己的版本

```powershell
.\build.ps1                 # PyInstaller onedir → dist\WhaleGirlPet\ （exe + _internal）
tools\inno\ISCC.exe installer\whale_pet.iss   # Inno Setup → dist\WhaleGirlPet-Setup-x.y.z.exe
```

> v3.0.18 起是 **onedir**：发布物是一个目录，不是单个 exe。单文件（onefile）每次冷启动都要把 64MB 解到 `%TEMP%`，实测就绪 4.55s / 常驻 170MB；onedir 是 0.76s / 83MB。

---

## 目录结构

```
WhaleGirlPet/
├── app/                 # 全部业务代码（PySide6 + 线程 + 本地模型接入）
│   ├── main.py          # Controller：托盘、快捷键、语音、自主行动、定时
│   ├── pet_window.py    # 桌宠窗口：绘制、动作、拖拽、右键菜单
│   ├── panel.py         # 控制面板：10 个页面 + 侧边栏
│   ├── panel_v2.py      # 音频库 / 自定义模型 / 安全 / 账号 / 定时任务（记忆页已不挂载）
│   ├── asr_service.py   # 语音输入服务：默认关闭，热键单句/连续按轮听
│   ├── asr_whisper.py   # 麦克风录音 + faster-whisper；SAPI 兜底
│   ├── tts.py           # Edge TTS 封装 + 本地 SAPI 回退 + 音色档位
│   ├── local_tts.py     # Windows SAPI -> 22.05 kHz/16-bit/mono WAV
│   ├── voice_profile.py  # 真人音色提炼映射（基频 → pitch 反查）
│   ├── updater.py       # GitHub Releases 检查与下载校验
│   ├── theme.py         # auto / light / dark 解析
│   └── …                # 养成、任务、记忆、安全、天气、图标等模块
├── assets/              # 立绘、表情、UI qss、音效
├── installer/           # Inno Setup 脚本
├── docs/                # 架构、功能、更新日志
├── build.ps1            # 一键打包
└── WhaleGirlPet.spec    # PyInstaller 配置
```

架构与模块边界见 [`docs/ARCHITECTURE.md`](docs/ARCHITECTURE.md)。

---

## 配置

配置与数据默认在安装目录（与 `whale3d.exe` / `WhaleGirlPet.exe` 同级）；安装目录不可写时回退 `%APPDATA%\WhaleGirlPet\`。旧版指针 `data_root.txt` 仍兼容。

| 路径 | 内容 |
|---|---|
| `accounts\<档案>\config.json` | 位置、缩放、皮肤、主题、语音、AI 后端等 |
| `accounts\<档案>\voices\` | 音效与 TTS 缓存 |
| `memory\`、`kb\` | 记忆库与知识库 |

常用配置项：

| 键 | 默认 | 说明 |
|---|---|---|
| `theme` | `auto` | `auto` / `light` / `dark` |
| `mute_idle` | `true` | 静音模式：闲聊/播报只出气泡不出声 |
| `tts_on` | `false` | 是否用 TTS 说话 |
| `voice_profile` | `linluo` | 音色档位（`linluo` / `jingjing` / `off`） |
| `alpha_mask` | `false` | 硬边蒙版开关（开启会有锯齿与裁边，默认关） |
| `auto_on` | `true` | 自主行动 |
| `update_repo` | `cnbprd/WhaleGirlPet` | 联网更新仓库 |

---

## 快捷键

| 组合 | 作用 |
|---|---|
| `Alt+Shift+F` | 显示 / 隐藏桌宠 |
| `Ctrl+Alt+V` | 语音说一句（先说唤醒词再说话可连续对话） |
| `Ctrl+Alt+C` | 开/关连续听（VAD 一句接一句；说一句停一下，再按一次停止） |

托盘图标：左键单击切换显示，右键出菜单（面板 / 显示隐藏 / 自主行动 / 静音 / 主题 / 退出）。

---

## 已知限制

- 立绘放大到 0.7 倍时素材 alpha 边缘会有台阶（非蒙版造成），需要 2 倍超采样才能彻底平掉。
- 摔跤类 60°+ 翻转贴到屏幕最边缘时，仍可能轻微出界。
- 不同皮肤立绘来自不同批次的生成，脸与服装细节不完全一致（正在统一重绘）。
- 语音不是常驻离线监听：单句要先按 `Ctrl+Alt+V`；连续听要先按 `Ctrl+Alt+C`，再按一次停止。连续听仍是“一句一录一识别”的按轮模式，不是流式逐字 ASR；TTS 开始后不仅暂停下一轮，还会中止当前正在采集的录音，结束后留 600 ms 静默尾巴再恢复，避免把鲸鱼娘自己的声音或尾音转成文字（`build/test_asr_continuous_pause.py` 验证暂停期 0 文本、恢复后 2 文本）。
- 仅支持 Windows（依赖 `winreg`、DWM、`GetSystemPowerStatus`）。

---

## 更新日志

见 [`CHANGELOG.md`](CHANGELOG.md)。GitHub Latest 当前是 **v3.2.0-sprite**；3D 女仆主线最新公开预发布是 **v3.4.3-test**（Pre-release，未签名）；上一轮预发布 v3.2.0-dev，更早稳定版 v3.1.2。

---

## 贡献

1. Fork，建分支 `feat/your-feature`
2. 提交信息建议 [Conventional Commits](https://www.conventionalcommits.org/)
3. 发 PR，附上复现步骤或截图

提交前请确认没有把 `dist/`、`build/`、`runtime/`、`.venv/`、安装目录下的账号/配置/密钥带进来。

---

## 许可与声明

从本文件首次提交所在的 commit 起，新版本代码按 [PolyForm Noncommercial 1.0.0](LICENSE) 授权：允许学习、修改、非商业内部部署和非营利生态扩展；禁止收费 SaaS、售卖源码、收费产品/增值服务。此前已发布的版本仍按 [MIT](LICENSE-MIT) 授权，旧副本无法收回。完整边界见 [`LICENSE-SCOPE.md`](LICENSE-SCOPE.md)。

- `vendor/wg3d/` 下的 `wg3d.dll`、导入库和公共头**不在 PolyForm 范围内**，按引擎专有许可与项目级 SDK 授权使用；见 [`THIRD_PARTY_WHALEGIRL3DENGINE.md`](THIRD_PARTY_WHALEGIRL3DENGINE.md)。
- 角色形象为 DeepSeek 鲸鱼娘（社区昵称「大肥鱼」）的同人二创，**角色相关权利归原权利方**，本仓库不主张任何角色版权。
- 立绘与音效由生成/公开素材整理而来，仅供个人非商业使用；商业用途请自行确认授权。
- 本项目与 DeepSeek 官方无隶属关系。
- 代码与素材的边界见 [`ASSET-NOTICE.md`](ASSET-NOTICE.md)。

### 第三方与参考（动画引擎）

`app/skeletal.py`（v3.0.13 起的骨骼动画）**未复制任何第三方源码**，代码自写，
仅在架构设计上参考了两份开源资料，完整声明见 [`docs/THIRD_PARTY.md`](docs/THIRD_PARTY.md)：

- **Godot Engine 4.x** 的 2D 骨骼系统（`Skeleton2D` / `Bone2D` / `Polygon2D` 顶点权重蒙皮），MIT 许可 —
  https://docs.godotengine.org/en/stable/tutorials/animation/2d_skeletons.html
- **Inochi2D**（开源 2D rigging，Live2D 的开源替代），BSD 2-Clause —
  https://inochi2d.com

明确**未使用**：Spine Runtime（许可要求最终用户自行持有 Spine Editor 授权，不适合免费分发）、
Live2D Cubism SDK（专有许可）。

如果这个项目对你有用，点个 Star 就是最实在的支持。
