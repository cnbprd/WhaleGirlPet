# 鲸鱼娘 Q版 3D 桌宠 v1（`v3.5.21-qban` · Pre-release）

> 全年龄 Q版 3D 鲸鱼女仆；Pre-release 测试版，**未签名**。本版是「深挖bug」第二轮沿低打扰/打盹状态机边界的收口：修复免打扰/输入/全屏暂停时漫步动画冻结在步行步态、打盹时「空投下来」继续睡着坠落、打盹时「打个招呼」只冒爱心不挥手。只改壳 `hosts/win-shell/main.cpp`，不改模型、不改 `wg3d.dll`、不改计时/菜单 ID/低打扰判定/轻养成逻辑；`v3.5.0-qban` ~ `v3.5.20-qban` 原资产保留作历史版本。

## 下载与校验

- 文件：`WhaleGirlQBan_v1.zip`（9,475,012 字节，约 9.48 MB，12 个文件 + 目录条目）
- SHA-256：`9121c47ec76323a5393f5edac0a0447e7c4fe0e893b77fa43b93a96dcdaf2862`
- 校验（Windows PowerShell）：

```powershell
Get-FileHash .\WhaleGirlQBan_v1.zip -Algorithm SHA256
# 输出应为 9121C47EC76323A5393F5EDAC0A0447E7C4FE0E893B77FA43B93A96DCDAF2862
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

## 相对 `v3.5.20-qban` 的变化

- **低打扰暂停与显式主动作边界修复（只改壳 `hosts/win-shell/main.cpp`，24 增 10 删；`wg3d.dll` 与模型未变）**：
  - **暂停时漫步动画冻在步行态**：旧循环在 `quietNow || napping` 时直接跳过 `wander.step`，窗口停住但 `gait` 与 `setClipBlend(1.0)` 留在 1.0，原地继续迈步。现 `WanderState::step` 增加 `paused` 参数：暂停时窗口不动、步态权重按原 6/s 速率淡出到 0 并释放 override，解除后重新爬升；新增日志 `wander: paused=1/0 enabled=1`。
  - **打盹时「空投下来」继续睡着坠落**：旧逻辑 `dropIn.step` 不检查 `napping`，窗口被抬到屏外再落下，期间 `Nap: on` 未结束。现 `dropIn.step` 前拦截 `napping && dropIn.flag && !dragging` → `endNap("drop")`（`poseOut=clear`），先直立再执行空投。
  - **打盹时「打个招呼」只冒爱心不挥手**：旧 `trayGreet` 直接设 `waveUntil`，但打盹姿态 override 覆盖双臂，抓帧只飘爱心仍闭眼躺睡。现先 `endNap("greet")`（纳入 0.28 s 缓出集合）再挥手 + 爱心。
  - 证据：`actions/bug_wander_dnd_sheet.png` / `bug_wander_dnd.log`（修复前 DND 帧仍迈步、无 gait 递减）vs `actions/wander_dnd_final_sheet.png` / `wander_dnd_final.log`（DND 帧待机站姿、窗口 x `1518→1518` 冻结、`paused=1` → `gait=0.82→0.05`，解除后 `paused=0` → `gait=0.18→0.95`、x `1398→1340` 恢复）；`actions/bug_nap_explicit_sheet.png` / `bug_nap_explicit.log`（修复前空投/打招呼仍睡着）vs `actions/nap_explicit_final_sheet.png` / `nap_explicit_final.log`（`Nap: off reason=drop ... poseOut=clear` → `drop: landed`；`Nap: off reason=greet ... poseOut=blend` → `Wave: triggered by tray greet`，帧可见站起挥手 + 爱心）。
  - 成品：壳 `3,777,111 B / DD1461084D3A9C16D6EF50457ED97AE69E01E6465D25BA4057A15C1404D49A09`；`wg3d.dll` 未变 `4,071,156 B / 9563EC14...`；模型未变 `B8D0FB5E...`；演示 GIF 与 v3.5.18 起相同（128 帧 / 7.8 s / `2,699,174 B / 2D0FDF11...`，本版未重录）。
- 继续沿用 `v3.5.20-qban` 的打盹/躺睡过渡修复（托盘唤醒与照顾唤醒 0.28 s 缓出、醒后残余 blend 守卫、躺睡菜单单勾、坐姿任意左键缓出）、`v3.5.18-qban` 的躺睡枕头与小被子 2D billboard、`v3.5.17-qban` 的托盘「躺下睡会儿」侧卧打盹（-85° 整模倾斜/平移、20 s 计时、缓动）、`v3.5.16-qban` 的尾链运动增益 `motionGain=3.0`、`v3.5.15-qban` 的 `surprised` 引擎权重加强、`v3.5.14-qban` 的坐姿打盹双手放膝与缓动、`v3.5.12-qban` 的引擎 selfSkel 姿态 hook 及全部低打扰/轻养成/Toon 逻辑。

## 本版要点

- 全年龄 Q版 3D 鲸鱼女仆，默认窗口 150×220；模型 35,488 三角 / 28 关节 / 408 morph targets。
- 默认 Toon + 1px 描边；低打扰规则（输入区让位、全屏自动隐藏、托盘免打扰开关）；轻养成与托盘菜单。
- 回归：`_release_e2e.py` 8 场景全部 `exit=0`；`_test_wander_dnd.py`（DND 开/关正反对照）与 `_test_nap_explicit.py`（打盹+空投/打招呼）正反证据通过。
- `whale_girl_qban.wgm` SHA-256：`B8D0FB5E148B837D21B648310ACE080C9EBF6EF420C857BA059C9136D51FED5D`（未变）
- `whale3d.exe` SHA-256：`DD1461084D3A9C16D6EF50457ED97AE69E01E6465D25BA4057A15C1404D49A09`（3,777,111 字节，本版更新）
- `wg3d.dll` SHA-256：`9563EC140E1843DBB0CBED5E70D6A039593B52970F68496122E216E87D098E0C`（4,071,156 字节，0.168.0，本版未变）
- 尾/裙逐三角碰撞门禁 `GATE: PASS`（模型未变沿用）；动作惯性包络审计按尾链 gain=3.0 沿用 `GATE: PASS`（模型/引擎未变；细节见 `Q版说明.md`）。

## 已知限制

- 未签名，SmartScreen 会提示未知发布者。
- 解压/安装路径请使用纯英文或数字；中文路径下 2D 卡面层清单可能加载失败（核心 3D 与启动问好不受影响）。
- 惊讶未加汗滴/震惊符号/镜头抖动，v3.5.15 加强后的瞪眼 + 抬眉 + O 形张嘴 + 壳层短促 squash/回弹在 150×220 下已明显可辨；`surprised` 强度不再列为主打磨项。
- 坐姿/躺睡打盹是关节姿态 + 壳层变换而非动画 clip：v3.5.13 起入座/计时醒有缓动，v3.5.14 起坐姿双手放膝；v3.5.17 躺睡为「坐姿关节姿态 + 整模 -85° 倾斜与平移」，v3.5.18 起叠加屏幕朝向的 2D 椭圆枕头与小被子 billboard（不是 3D 布料/蒙皮，不随呼吸起伏与透视变化），无翻身；只验证 150×220 与 450×660；v3.5.20 起点击/拖动（含坐姿任意左键按下）、托盘唤醒、计时与照顾动作唤醒均为 0.28 s 缓出，醒后缓出窗口内请求新打盹/躺睡会 `ignored (waking)`，仅转圈/跳跃/坐→躺直接切换仍即时清姿；v3.5.21 起暂停自动漫步时步态同步淡出，打盹中点「空投下来」会即时唤醒落地、点「打个招呼」会先 0.28 s 缓出唤醒再挥手；未加前臂弯曲（再折易穿裙），头部/躯干未另做低头；尾巴/头发仍由引擎弹簧接管。
- 转圈/跳跃的惯性覆盖引擎现成的 3 条弹簧链（尾巴与左右发束），v3.5.16 起尾链运动增益 `3.0`、发束 `1.0`；**裙体本身没有独立弹簧骨**；惯性由虚拟位移折算，不是真实物理角速度积分；水环/气泡为应用层 2D billboard 粒子。
- 许可：Q版应用层为 PolyForm Noncommercial 1.0.0（source-available，非 OSI 开源）；3D 引擎 `wg3d.dll` 为私有专有组件；角色与美术资产仅限个人非商业使用。历史 `main` 分支为 MIT 归档，不适用于本 Q版包。