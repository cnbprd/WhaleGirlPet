# 鲸鱼娘桌宠 · WhaleGirlPet

> 住在 Windows 桌面上的 3D 鲸鱼娘。透明、置顶、可点击穿透；会走、会打工、会聊天。

> **项目状态（2026-12-25）**：全年龄 **Q版 3D 鲸鱼女仆**已收口，并作为 **Pre-release [`v3.5.194-qban`](https://github.com/cnbprd/WhaleGirlPet/releases/tag/v3.5.194-qban)** 公开测试（`WhaleGirlQBan_v1.zip`，9572131 字节，约 9.56 MB，**未签名**，先核对 `.sha256`）；本版收紧 `--morph=` 与 `--viseme-track=` 的权重/时间解析：`--morph=<name>:<weight>` 的权重与 `--viseme-track=<name>:<weight>@<ms>` 的权重、时间原先都用 `std::atof` 前缀解析——`--morph=aa:1abc` 当 1.0、`--morph=aa:0.5px` 当 0.5、`--morph=aa:abc` 与 `--morph=aa:` 当 0、`--morph=aa:nan`/`aa:inf` 把 NaN/Inf 直接送进 `setMorph`；`--viseme-track=aa:0.8abc@0` 当 0.8、`aa:0.8@100abc` 当 100 ms、`aa:abc@0` 当 0、`aa:0.8@nan` 把 NaN 时间送进排序比较器，格式不完整的项（`aa`、`aa:0.8`、`aa@0`、`:0.8@0`、`aa:@0`、`aa:0.8@`）则被静默跳过且无告警。现在 `--morph=` 要求非空名加 `parseFiniteFloatStrict` 整串有限权重，非法项记 `CLI: ignored invalid --morph=<spec> (need name:finite weight)` 并跳过；`--viseme-track=` 每项要求 `name:weight@time` 非空名、冒号在 `@` 之前、权重与时间都整串有限，非法项记 `CLI: ignored invalid --viseme-track item=<item> (need name:finite weight@time)` 并跳过、合法项保留，空串记 `CLI: ignored invalid --viseme-track= (empty; ...)`。合法值（有限权重仍钳到 [0,1]）保持原样；四十一例正反探针全过，旧回归通过。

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

**全年龄 Q版 3D 预发布（推荐测试）**：[`v3.5.194-qban`](https://github.com/cnbprd/WhaleGirlPet/releases/tag/v3.5.194-qban)（2026-12-25，Pre-release）

| 文件 | 用途 |
|---|---|
| `WhaleGirlQBan_v1.zip` | 全年龄 Q版 3D 便携包（9572131 字节，13 个文件 + 目录条目（含 content.json）；内含 `3d\whale3d.exe`、`3d\wg3d.dll` 0.168.0、Q版模型、演示素材与 `Q版说明.md`）；解压后运行 `启动鲸鱼娘.bat` 或 `3d\whale3d.exe` |
| `WhaleGirlQBan_v1.zip.sha256` | 压缩包校验值（SHA256 应为 `fe9c188136981638266a2853bf4bb1a02554b774eb0f3939a116920120c9a508`） |

该预发布包与包内 `whale3d.exe` 均为**未签名（NotSigned）**，SmartScreen 可能提示“未知发布者”；请先 `Get-FileHash .\WhaleGirlQBan_v1.zip -Algorithm SHA256` 核对，再解压运行。完整说明、已知限制与验证证据见 [`Q版说明.md`](Q版说明.md)，发布说明见 [`docs/release-qban-v1.md`](docs/release-qban-v1.md)。旧 `v3.4.3-test`（女仆比例测试线）仅作历史预发布保留。

**历史预发布（女仆比例线，归档）**：[`v3.4.3-test`](https://github.com/cnbprd/WhaleGirlPet/releases/tag/v3.4.3-test)（2026-12-19，Pre-release）

| 文件 | 用途 |
|---|---|
| `WhaleGirlPet-Setup-3.4.3-maid-v218.exe` | 历史女仆比例线安装包（归档，生产 AppId `WhaleGirlPet3D`）；未签名，先校验 SHA256 |
| `WhaleGirlPet-Setup-3.4.3-maid-v218.exe.sha256` | 安装包校验值（SHA256 应为 `2192789683cf9f2e6d36a457c06b931120e58ce5331ee6865219cf1d01370942`） |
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

## 当前 3D 主线（全年龄 Q版）

3D 引擎叫 **鲸鱼娘**；为兼容已有安装包、快捷方式和脚本，可执行文件仍保留历史文件名 `whale3d.exe`，窗口标题和文档用“鲸鱼娘”。

当前推荐测试版是 [`v3.5.194-qban`](https://github.com/cnbprd/WhaleGirlPet/releases/tag/v3.5.194-qban)：全年龄 Q版 3D 鲸鱼女仆，模型 35,488 三角 / 28 关节 / 408 morph targets，默认窗口 150×220，默认 Toon + 1px 描边；已落地低打扰规则、轻养成、托盘菜单与尾/裙逐三角碰撞门禁 `GATE: PASS`，并新增托盘「转个圈」（360° 原地旋转，带下蹲/小跳/落地缓冲）、「蹦一下」（独立原地小跳，0.78 秒，峰值 0.15 m）与「打个盹」（v3.5.12 起为引擎 selfSkel 关节 hook 驱动的坐姿打盹，v3.5.13 补 0.36 秒入座 / 0.28 秒计时醒缓动，v3.5.14 起双臂内收 `-0.60 rad` 双手放在膝上：20 秒闭眼慢呼吸 + 轻摆 + 蓝色 Zzz，点击/托盘/主动作可提前唤醒，醒后清除 override 恢复站姿）状态；两个主动作带轻量水环/气泡粒子反馈与头发/尾巴弹簧惯性滞后（v3.5.10 已按动作包络逐三角审计下调增益，发束对裙/躯干新增穿插为 0；v3.5.16 起尾链逐链运动增益 `motionGain=3.0`、发束保持 `1.0`，审计包络已同步重跑 `GATE: PASS`）；DND 下显式托盘动作、真实鼠标与主动作互斥均已实测，演示 GIF 已含旋转/跳跃/打盹段（v3.5.17 新增躺睡段）；v3.5.17 起托盘新增「躺下睡会儿」侧卧打盹（复用打盹计时/缓动/闭眼 Zzz，渲染矩阵加 -85° 倾斜与平移，点击/托盘/计时可唤醒）；v3.5.15 起引擎 `surprised` 瞪眼/张嘴/抬眉权重已加强。

| 项 | 状态 |
|---|---|
| 模型/渲染 | `whale_girl_qban.wgm`，35,488 tris / 28 joints / 408 morph targets；透明置顶窗口，默认 150×220，Toon + 1px 描边 |
| 低打扰 | 输入区让位、全屏自动隐藏、托盘免打扰开关（保留被动点击与显式唤醒）；日志与正反证据见 [`Q版说明.md`](Q版说明.md) |
| 轻养成 | 喂食/清洁/陪玩，数值驱动情绪与日记；全年龄温和版 |
| 主动作 | 托盘「转个圈」：1.25 秒平滑 360° 原地旋转，带起跳前下蹲、腾空小跳（峰值 0.045 m）与落地挤压缓冲；托盘「蹦一下」：0.78 秒独立原地跳（下蹲/腾空 0.150 m/落地缓冲）；两者带 2D 水环/气泡粒子反馈（旋转水环、起跳光点、落地水花，动作结束归零无残留），并通过虚拟位移驱动引擎现有尾巴/左右发束三条弹簧链产生惯性滞后（裙体无独立弹簧骨）；托盘「打个盹」：v3.5.13 起为坐姿（0.36 秒入座缓动）、v3.5.14 起双手放在膝上 + 闭眼慢呼吸 + 轻摆 + 头顶蓝色 Zzz 粒子，点击/托盘/主动作可提前唤醒，期间暂停漫步与自主微行为；显式触发（DND 下也可用），真实鼠标可用，主动作间互斥不叠加，命中掩码/关节投影随姿态同步；v3.5.17 新增托盘「躺下睡会儿」侧卧打盹（同计时/缓动/关节姿态 + 壳层 -85° 倾斜与 (-0.65,+0.50) 平移，150×220/450×660 抓帧与点击唤醒已验证）；v3.5.18 起躺睡叠加 2D 椭圆枕头与小被子；v3.5.20 起点击/拖动/托盘/照顾动作唤醒均为 0.28 s 缓出，醒后缓出窗口内再请求打盹会 `ignored (waking)`；v3.5.21 起低打扰/打盹暂停自动漫步时步态同步淡出，打盹中点「空投下来」即时唤醒落地、点「打个招呼」先缓出唤醒再挥手；v3.5.22 起启动自动问好若撞上已开始的打盹/躺睡会取消（`Wave: greeting skipped (sleeping)`），不再在睡眠姿态上只冒爱心不挥手；v3.5.23 起空投坠落途中请求打盹/躺睡会被拒绝（`ignored (busy)`），落地后再响应；v3.5.24 起打盹/躺睡时只有成功的喂食/洗澡/玩球/打工才唤醒，失败请求与换个性格不唤醒；v3.5.25 起 4 秒触发点遇免打扰/输入/全屏则取消本次启动问好并写 `Wave: greeting skipped (low-disturb ...)`，解除后不再滞后补发；v3.5.29 起坐姿打盹/躺睡期间鼠标移入窗口或残留环境注视不再让头部跟随，唤醒后恢复；v3.5.30 起旋转中再次点「转个圈」记 `Spin: ignored (busy)`，当前旋转结束后再点可正常开始（与「蹦一下」一致）；v3.5.31 起照顾/环境临时表情窗口内点「打个盹」/「躺下睡会儿」不再被 `ignored (busy)`，立即取消临时表情入睡并在唤醒后恢复原基础表情；v3.5.32 起空投坠落途中点「转个圈」/「蹦一下」记 `Spin: ignored (busy)` / `Jump: ignored (busy)`，落地后再点正常执行；v3.5.33 起空投坠落途中点「打个招呼」记 `Greet: ignored (busy)`、启动 4 秒问好撞坠落记 `Wave: greeting skipped (dropping)` 并取消，落地后再点正常执行；v3.5.34 起转圈/跳跃进行中点「空投下来」记 `Drop: ignored (busy)` 并丢弃本次请求，动作结束后再点正常执行；v3.5.35 起空投开始时若已有挥手包络在播放，记 `Wave: cancelled (drop)` 并立即结束挥手（沿用 0.50 s IK 淡出收臂），空投仍正常执行，落地后再问候正常；v3.5.36 起空投请求排队或坠落进行中点喂食/洗澡/陪玩/打工/换性格统一记 `Care: ignored (busy)`，不扣金币/冷却、不写存档、不冒粒子不改表情，落地后再点正常执行；v3.5.37 起点醒后的 0.28 s 姿态缓出窗口内点「转个圈」/「蹦一下」/「空投下来」分别记 `Spin/Jump/Drop: ignored (waking)`，缓出结束后重试正常执行（睡眠进行中点这些动作仍即时清除姿态正常执行）；v3.5.38 起转圈或跳跃进行中点「打个招呼」记 `Greet: ignored (busy)`、点醒后 0.28 s 姿态缓出内点「打个招呼」记 `Greet: ignored (waking)`，启动约 4 秒自动问好撞转圈/跳跃记 `Wave: greeting skipped (busy)`、撞唤醒缓出记 `Wave: greeting skipped (waking)`，动作结束后再点「打个招呼」正常执行（睡眠进行中点「打个招呼」仍先缓出唤醒再挥手）；v3.5.39 起转圈或跳跃进行中真实鼠标点击头部记 `Pat: ignored (busy)`、点醒后 0.28 s 姿态缓出内点击坐姿头部记 `Pat: ignored (waking)`，不再冒爱心、触发挥手或写入摸头数值，动作结束后再摸头正常（睡眠中点击仍先唤醒并摸头）；v3.5.40 起打盹/躺睡及点醒后 0.28 s 姿态缓出（`napPoseBlend > 0.0f`）期间自动漫步保持暂停，窗口不再在盘腿坐姿缓出时横向滑行、步态不再爬升，缓出结束后自动恢复漫步；v3.5.41 起打盹/躺睡及点醒后 0.28 s 姿态缓出（`napPoseBlend > 0.0f`）期间鼠标注视与环境注视保持关闭（`look: active=0 weight=0.00`），不再在仍盘腿坐姿时提前转头跟随指针，缓出结束后恢复正常跟随；v3.5.42 起启动约 4 秒的一次性自动问好若正好撞上主人按住拖动宠物，记 `Wave: greeting skipped (dragging)` 并取消本次问好，不再在手里抬手挥手或冒爱心，放下后不延迟补发（普通不拖拽启动仍正常问好）；v3.5.43 起打盹/躺睡被叫醒后的 0.28 s 姿态缓出（`napPoseBlend > 0.0f`）期间环境微行为（glance/perk/sway）暂停调度，不再在仍盘腿淡出时切 `smile`、设置侧看计时或施加冲量，缓出结束后 `Ambient:` 照常触发；v3.5.44 起在挥手包络尚未结束时点「转个圈」或「蹦一下」，立即记 `Wave: cancelled (spin/jump)` 结束挥手包络（沿用 0.50 s IK 淡出收臂），转圈/跳跃照常执行，动作结束后再问候正常；演示 GIF 已录制旋转/跳跃/打盹/躺睡段 |
| 尾/裙物理 | 尾/裙逐三角碰撞门禁 `GATE: PASS`（`tail3` 对裙 0 命中、最小间距 ≥ 3 cm；裙体与尾根交叠属固有结构）；动作惯性包络审计 `audit_action_springs.py` `GATE: PASS`（v3.5.16 按尾链 gain=3.0 包络重跑：转圈尾链 `|x|≤0.2043, |z|≤0.2134`、跳跃 `|x|≤0.2928, |z|≤0.112`，`tail3` 对裙 0 命中、最小间距 ≥0.066 m，发束对裙/躯干/腿新增 0） |
| 打盹坐姿 | v3.5.12 新增引擎 selfSkel 关节 hook（`Model::setSelfJointRotation/clearSelfJointRotations`，`wg3d.dll` 0.168.0）与壳层打盹坐姿：双腿折叠 + 绘制下移 `0.160` 贴地；v3.5.13 加入 smoothstep 缓动：入座 0.36 s、计时醒 0.28 s 缓出（`poseOut=blend`），直接点击/拖动/旋转/跳跃唤醒即时清除（`poseOut=clear`）；v3.5.14 起打盹时 `LeftArm/RightArm` 绕局部 X `-0.60 rad` 同号内收，双手放在膝上并与缓动同步收放（`arms=4/4 arm=x-0.60*1`）；450×660/150×220 抓帧与 `NapPose ... applied=4/4` 日志已验证，醒后无残留 |
| `surprised` 表现 | v3.5.11 起表情到达时叠加壳层 squash/回弹冲量（`0.45·intensity`，日志 `Emotion startle`）；v3.5.15 起引擎 `buildMorphWeights` 将 `EyeWide 0.80→1.00`、`JawOpen 0.35→0.90`、`MouthFunnel 0.10→0.70`、`BrowOuterUp 0.90→1.00`：150×220 相对 neutral 全帧像素差 `4.78–5.94`、面部 ROI `30.74–33.62`（旧权重 `3.26–4.31` / `18.92–20.69`），450×660 全帧 `3.04–3.85`，ignored_count=0 |
| 未签名 | 当前发布包与 exe 均为 `NotSigned`；无代码签名证书，发布只提供 SHA-256 校验与明确提示 |

细节与实测证据见 [`Q版说明.md`](Q版说明.md)。旧 `v3.4.3-test`（女仆比例线）、`v3.2.0-sprite` 及下方 2D 功能概览为历史归档，不代表当前 Q版核心包。

---

## 功能概览（2D 历史归档）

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

### 方式一：3D 核心包（当前主线 · 全年龄 Q版）

当前推荐测试版是 [`v3.5.194-qban`](https://github.com/cnbprd/WhaleGirlPet/releases/tag/v3.5.194-qban)（2026-12-25，Pre-release）；`v3.2.0-sprite` 仍是 GitHub Latest，`v3.4.3-test` 是历史女仆比例测试线；历史资产都在 [Releases](https://github.com/cnbprd/WhaleGirlPet/releases)。

| 文件 | 说明 |
|---|---|
| `WhaleGirlQBan_v1.zip` | 当前 Q版 3D 预发布便携包（约 9.56 MB，13 个文件 + 目录条目（含 content.json））；解压后运行 `启动鲸鱼娘.bat` 或 `3d\whale3d.exe` |
| `WhaleGirlQBan_v1.zip.sha256` | 压缩包校验值；未签名，请先核对 `.sha256` |
| `WhaleGirlPet-Setup-3.4.3-maid-v218.exe` | 历史女仆比例线预发布安装包（归档）；未签名，请先核对 `.sha256` |
| `whale3d-maid-v218-dev.zip` | 历史女仆比例线预发布便携包（归档） |
| `WhaleGirlPet-Setup-3.2.0-sprite.exe` | GitHub Latest 历史公开安装包 |
| `whale3d-whale-girl-v3.2-sprite.zip` | Latest 对应的历史公开便携包 |

Q版当前未签名；SmartScreen 若提示“未知发布者”，请先对照同名 `.sha256` 校验，再选择“更多信息 → 仍要运行”。Q版包含私有专有组件 `wg3d.dll` 与 PolyForm Noncommercial 应用层，不符合 SignPath Foundation 免费签名条款；签名现状与其他路径见 [`docs/code-signing.md`](docs/code-signing.md)。

### Code signing policy

Status (2026-12-22): the SignPath Foundation application was reviewed on 2026-11-27 and **not approved** (insufficient public adoption/visibility signals). In addition, current Q版 releases include proprietary `wg3d.dll` and PolyForm Noncommercial application code, which do not meet SignPath Foundation's OSI-license / no-proprietary-component terms, so we do not reapply under the MIT historical archive's name. The current Release artifacts remain unsigned and Windows may show “Unknown publisher”; verified details and alternatives are in [`docs/code-signing.md`](docs/code-signing.md) and [`docs/signpath-response-2026-11-27.md`](docs/signpath-response-2026-11-27.md).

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

见 [`CHANGELOG.md`](CHANGELOG.md)。GitHub Latest 当前是 **v3.2.0-sprite**；当前推荐测试预发布是 **v3.5.194-qban**（全年龄 Q版 3D，Pre-release，未签名）；`v3.4.3-test` 为历史女仆比例线预发布，更早还有 v3.2.0-dev / v3.1.2。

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
