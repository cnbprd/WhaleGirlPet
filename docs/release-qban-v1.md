# 鲸鱼娘 Q版 3D 桌宠 v1（`v3.5.25-qban` · Pre-release）

> 全年龄 Q版 3D 鲸鱼女仆；Pre-release 测试版，**未签名**。本版是「深挖bug」新一轮收口：修复「启动问好在免打扰/输入/全屏低打扰期间被挂起，解除低打扰后滞后补发」的边界缺陷。只改壳 `hosts/win-shell/main.cpp` 与 `Q版说明.md`，不改模型、不改 `wg3d.dll`、不改 `pet_care.h` 数值与拒绝规则、不改低打扰判定/计时/菜单 ID；`v3.5.0-qban` ~ `v3.5.24-qban` 原资产保留作历史版本。

## 下载与校验

- 文件：`WhaleGirlQBan_v1.zip`（9,480,909 字节，约 9.48 MB，12 个文件 + 目录条目）
- SHA-256：`0df45f19364b0e7ce91c87b21382f5063b736151957252c994c36ea2b947b1a1`
- 校验（Windows PowerShell）：

```powershell
Get-FileHash .\WhaleGirlQBan_v1.zip -Algorithm SHA256
# 输出应为 0DF45F19364B0E7CE91C87B21382F5063B736151957252C994C36EA2B947B1A1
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

## 相对 `v3.5.24-qban` 的变化

- **启动问好 × 低打扰边界修复（只改壳 `hosts/win-shell/main.cpp`，12 增 3 删；`wg3d.dll` 与模型未变）**：
  - **缺陷**：`greetPending` 只有遇到打盹/躺睡才会清除；在 4 秒触发点被 DND / 输入 / 全屏抑制时仍保持挂起，低打扰解除后会补发启动问好。修复前实测 `actions/bug_greet_dnd.log` / `bug_greet_dnd_sheet.png`：预置 `dnd=1` 启动，到 6.5 秒没有任何 `Wave: triggered by greeting`，也没有“已跳过”日志；投递 1022 关闭免打扰后 0.8 秒立即出现 `Wave: triggered by greeting` + `Wave: chain RightArm ready`，抓帧第 2 帧冒出爱心、角色开始挥手——启动 7 秒后才突然补发“启动问好”。代码同样覆盖 typing / fullscreen 分支。
  - **修复**：启动问好块改为到点必清 `greetPending=false`：已打盹 → `Wave: greeting skipped (sleeping)`；低打扰（DND / typing / fullscreen）→ `Wave: greeting skipped (low-disturb dnd=%d typing=%d fullscreen=%d)`；否则照常爱心 + 挥手 `Wave: triggered by greeting`。启动问好明确定义为 4 秒触发点的一次性事件，不再延后补发。
  - **正反证据**：修复后 `actions/greet_dnd_fixed.log` / `greet_dnd_fixed_sheet.png`：DND 开启到 6.5 秒日志含 `Wave: greeting skipped (low-disturb dnd=1 typing=0 fullscreen=0)`、无 `Wave: triggered`；投递 1022 关闭 DND 后 0.8 s / 1.8 s 仍无 `Wave: triggered`、无爱心/挥手（3 帧均站立待机）。正向对照 `_test_greet_normal.py greet_normal_v3525`：普通桌面启动仍在 4 秒触发 `Wave: triggered by greeting` → `Wave: chain RightArm ready`，抓帧正常挥手+爱心。
  - **回归**：`_test_greet_nap.py greet_nap_v3525` 仍 `Wave: greeting skipped (sleeping)`；`_test_nap_explicit.py nap_explicit_v3525` 通过（`reason=drop poseOut=clear` 直立落地、`Lie: on`、`reason=greet poseOut=blend` + 挥手）；`_release_e2e.py` 8 场景全部 `exit=0`（`actions_release/summary.json` 更新，日志 `actions/release_e2e_v3525.txt`）。
  - **成品**：壳 `3,777,111 B / 289D0F5EE48E6676E0F22A10BC30D9A00F33EB6D4B9DCD0DC22C27F5CF4E0780`；`wg3d.dll` 未变 `4,071,156 B / 9563EC14...`；模型未变 `B8D0FB5E...`；演示 GIF 与 v3.5.18 起相同（128 帧 / 7.8 s / `2,699,174 B / 2D0FDF11...`，本版未重录）。
- **说明同步**：`Q版说明.md` 启动问好、免打扰开关、输入避让三处语义更新为“4 秒触发点遇低打扰取消本次、不延后补发”，新增 v3.5.25 小节与正反证据。
- 继续沿用 `v3.5.24-qban` 的打盹时仅成功照顾动作唤醒、`v3.5.23-qban` 的空投坠落途中拒绝打盹/躺睡与满值文案校准、`v3.5.22-qban` 的启动问好打盹跳过与轻养成表格校准、`v3.5.21-qban` 的低打扰/打盹边界修复、`v3.5.20-qban` 的打盹/躺睡过渡修复、`v3.5.18-qban` 的躺睡枕头与小被子 2D billboard、`v3.5.17-qban` 的托盘「躺下睡会儿」、`v3.5.16-qban` 的尾链运动增益 `motionGain=3.0`、`v3.5.15-qban` 的 `surprised` 引擎权重加强及全部低打扰/轻养成/Toon 逻辑。

## 本版要点

- 全年龄 Q版 3D 鲸鱼女仆，默认窗口 150×220；模型 35,488 三角 / 28 关节 / 408 morph targets。
- 默认 Toon + 1px 描边；低打扰规则（输入区让位、全屏自动隐藏、托盘免打扰开关）；轻养成与托盘菜单。
- 回归：`_release_e2e.py` 8 场景全部 `exit=0`；`_probe_greet_dnd.py greet_dnd_fixed`、`_test_greet_normal.py greet_normal_v3525`、`_test_greet_nap.py greet_nap_v3525`、`_test_nap_explicit.py nap_explicit_v3525` 通过。
- `whale_girl_qban.wgm` SHA-256：`B8D0FB5E148B837D21B648310ACE080C9EBF6EF420C857BA059C9136D51FED5D`（未变）
- `whale3d.exe` SHA-256：`289D0F5EE48E6676E0F22A10BC30D9A00F33EB6D4B9DCD0DC22C27F5CF4E0780`（3,777,111 字节，本版更新）
- `wg3d.dll` SHA-256：`9563EC140E1843DBB0CBED5E70D6A039593B52970F68496122E216E87D098E0C`（4,071,156 字节，0.168.0，本版未变）
- 尾/裙逐三角碰撞门禁 `GATE: PASS`（模型未变沿用）；动作惯性包络审计按尾链 gain=3.0 沿用 `GATE: PASS`（模型/引擎未变；细节见 `Q版说明.md`）。

## 已知限制

- 未签名，SmartScreen 会提示未知发布者。
- 解压/安装路径请使用纯英文或数字；中文路径下 2D 卡面层清单可能加载失败（核心 3D 与启动问好不受影响）。
- 惊讶未加汗滴/震惊符号/镜头抖动，v3.5.15 加强后的瞪眼 + 抬眉 + O 形张嘴 + 壳层短促 squash/回弹在 150×220 下已明显可辨；`surprised` 强度不再列为主打磨项。
- 坐姿/躺睡打盹是关节姿态 + 壳层变换而非动画 clip：v3.5.13 起入座/计时醒有缓动，v3.5.14 起坐姿双手放膝；v3.5.17 躺睡为「坐姿关节姿态 + 整模 -85° 倾斜与平移」，v3.5.18 起叠加屏幕朝向的 2D 椭圆枕头与小被子 billboard（不是 3D 布料/蒙皮，不随呼吸起伏与透视变化），无翻身；只验证 150×220 与 450×660；v3.5.20 起点击/拖动（含坐姿任意左键按下）、托盘唤醒、计时与照顾动作唤醒均为 0.28 s 缓出，醒后缓出窗口内请求新打盹/躺睡会 `ignored (waking)`，仅转圈/跳跃/坐→躺直接切换仍即时清姿；v3.5.21 起暂停自动漫步时步态同步淡出，打盹中点「空投下来」会即时唤醒落地、点「打个招呼」会先 0.28 s 缓出唤醒再挥手；v3.5.22 起启动自动问好若撞上已开始的打盹/躺睡会直接取消并写 `Wave: greeting skipped (sleeping)`；v3.5.23 起空投坠落途中请求打盹/躺睡会被拒绝（`ignored (busy)`），落地后再响应；v3.5.24 起打盹/躺睡时只有成功的喂食/洗澡/玩球/打工才唤醒，失败请求与换个性格不唤醒；v3.5.25 起 4 秒触发点遇免打扰/输入/全屏则取消本次启动问好并写 `Wave: greeting skipped (low-disturb ...)`，解除后不再补发；未加前臂弯曲（再折易穿裙），头部/躯干未另做低头；尾巴/头发仍由引擎弹簧接管。
- 转圈/跳跃的惯性覆盖引擎现成的 3 条弹簧链（尾巴与左右发束），v3.5.16 起尾链运动增益 `3.0`、发束 `1.0`；**裙体本身没有独立弹簧骨**；惯性由虚拟位移折算，不是真实物理角速度积分；水环/气泡为应用层 2D billboard 粒子。
- 许可：Q版应用层为 PolyForm Noncommercial 1.0.0（source-available，非 OSI 开源）；3D 引擎 `wg3d.dll` 为私有专有组件；角色与美术资产仅限个人非商业使用。历史 `main` 分支为 MIT 归档，不适用于本 Q版包。