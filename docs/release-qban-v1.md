# 鲸鱼娘 Q版 3D 桌宠 v1（`v3.5.20-qban` · Pre-release）

> 全年龄 Q版 3D 鲸鱼女仆；Pre-release 测试版，**未签名**。本版是「深挖bug」对打盹/躺睡状态机的收口：修复托盘唤醒与照顾动作唤醒的硬切弹起、醒后缓出窗口内重新打盹的残余姿态复用，以及躺睡时托盘菜单双勾「叫醒她」。只改壳 `hosts/win-shell/{main.cpp,shell_ui.cpp}`，不改模型、不改 `wg3d.dll`、不改计时/表情/低打扰/轻养成逻辑；`v3.5.0-qban` ~ `v3.5.19-qban` 原资产保留作历史版本。

## 下载与校验

- 文件：`WhaleGirlQBan_v1.zip`（9,268,384 字节，约 9.27 MB，12 个文件 + 目录条目）
- SHA-256：`0640252b3a9abe3cebc1762b4a68e1b01496fd03ac52ddbf2010347b7bc6dac6`
- 校验（Windows PowerShell）：

```powershell
Get-FileHash .\WhaleGirlQBan_v1.zip -Algorithm SHA256
# 输出应为 0640252B3A9ABE3CEBC1762B4A68E1B01496FD03AC52DDBF2010347B7BC6DAC6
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

## 相对 `v3.5.19-qban` 的变化

- **打盹/躺睡过渡状态机修复（只改壳 `hosts/win-shell/main.cpp` 与 `shell_ui.cpp`；`wg3d.dll` 与模型未变）**：
  - **托盘唤醒硬切**：`endNap` 的平滑原因集合原只含 `timer`/`click`，托盘「叫醒她 / 叫醒她（躺睡）」走 `reason=tray poseOut=clear`，实测约 40 ms 帧已从躺睡变直立、被枕瞬消。现将 `tray`、`care` 纳入缓出（0.28 s）；坐姿→躺睡直接切换改用独立 `reason=trayswitch` 保持即时清姿，避免以坐姿 blend 直接乘 -85°。
  - **醒后残余 blend 复用**：平滑唤醒后的 0.28 s 内再请求打盹/躺睡会复用残余 `napPoseBlend` 并立刻改 `napLying`，有姿态/道具跳变风险。现 `napPoseBlend > 0` 时拒绝并记 `Nap: ignored (waking)` / `Lie: ignored (waking)`，约 0.28 s 归零后可正常进入。
  - **坐姿任意左键按下缓出**：鼠标按下时只要 `napping` 就置 `napWakeReason="click"`（不再限 `napLying`），坐姿/躺睡点空或点到被子/枕头都走 0.28 s 缓出，拖拽照常；转圈/跳跃仍即时清姿。
  - **托盘菜单双勾**：核心躺睡时 `napActive` 与 `lieActive` 同为 true，旧逻辑两项都打勾。菜单改用 `sitActive = napRaw && !lieActive`；真实 `GetMenuState` 枚举：躺睡时「打个盹」`unchecked+grayed`，仅「叫醒她（躺睡）」`checked+enabled`；坐姿时仅「叫醒她」勾选。
  - 证据：`actions/nap_traywake_lie_450_sheet.png`、`actions/nap_traywake_sit_450_sheet.png`、`actions/nap_switch_lie_450_sheet.png`、`actions/nap_guard_wake_450_sheet.png`、`actions/nap_lie_care_450_sheet.png` 及同名 `.log`（`poseOut=blend`、`reason=trayswitch ... poseOut=clear`、`ignored (waking)`、`reason=care ... poseOut=blend`）；真实菜单 `actions/nap_menu_checks.log` + `_sheet.png`；修复前对照 `actions/bug_traywake_450_sheet.png`（`poseOut=clear`）。
  - 成品：壳 `3,776,595 B / CDAB2FEBA17C97725B863AE6B0BAEF13A282579A8B0587D5CD60051E9CC27282`；`wg3d.dll` 未变 `4,071,156 B / 9563EC14...`；模型未变 `B8D0FB5E...`；演示 GIF 与 v3.5.18/v3.5.19 相同（128 帧 / 7.8 s / `2,699,174 B / 2D0FDF11...`，本版只改过渡时序，未重录）。
- 继续沿用 `v3.5.19-qban` 的躺睡任意左键缓出唤醒、`v3.5.18-qban` 的躺睡枕头与小被子 2D billboard、`v3.5.17-qban` 的托盘「躺下睡会儿」侧卧打盹（-85° 整模倾斜/平移、20 s 计时、缓动）、`v3.5.16-qban` 的尾链运动增益 `motionGain=3.0`、`v3.5.15-qban` 的 `surprised` 引擎权重加强、`v3.5.14-qban` 的坐姿打盹双手放膝与缓动、`v3.5.12-qban` 的引擎 selfSkel 姿态 hook 及全部低打扰/轻养成/Toon 逻辑。

## 本版要点

- 全年龄 Q版 3D 鲸鱼女仆，默认窗口 150×220；模型 35,488 三角 / 28 关节 / 408 morph targets。
- 默认 Toon + 1px 描边；低打扰规则（输入区让位、全屏自动隐藏、托盘免打扰开关）；轻养成与托盘菜单。
- 回归：`_release_e2e.py` 8 场景 `exit=0`；`_test_nap_blend.py`（timer 缓出）、`_test_nap_click_wake.py`（click 缓出）、`_test_nap_busy.py`（spin/jump 清姿后动作正常）、`_test_nap_trans.py` 5 场景与 `_test_menu_nap_checks.py` 真实菜单枚举均通过。
- `whale_girl_qban.wgm` SHA-256：`B8D0FB5E148B837D21B648310ACE080C9EBF6EF420C857BA059C9136D51FED5D`（未变）
- `whale3d.exe` SHA-256：`CDAB2FEBA17C97725B863AE6B0BAEF13A282579A8B0587D5CD60051E9CC27282`（3,776,595 字节，本版更新）
- `wg3d.dll` SHA-256：`9563EC140E1843DBB0CBED5E70D6A039593B52970F68496122E216E87D098E0C`（4,071,156 字节，0.168.0，本版未变）
- 尾/裙逐三角碰撞门禁 `GATE: PASS`（模型未变沿用）；动作惯性包络审计按尾链 gain=3.0 沿用 `GATE: PASS`（模型/引擎未变；细节见 `Q版说明.md`）。

## 已知限制

- 未签名，SmartScreen 会提示未知发布者。
- 解压/安装路径请使用纯英文或数字；中文路径下 2D 卡面层清单可能加载失败（核心 3D 与启动问好不受影响）。
- 惊讶未加汗滴/震惊符号/镜头抖动，v3.5.15 加强后的瞪眼 + 抬眉 + O 形张嘴 + 壳层短促 squash/回弹在 150×220 下已明显可辨；`surprised` 强度不再列为主打磨项。
- 坐姿/躺睡打盹是关节姿态 + 壳层变换而非动画 clip：v3.5.13 起入座/计时醒有缓动，v3.5.14 起坐姿双手放膝；v3.5.17 躺睡为「坐姿关节姿态 + 整模 -85° 倾斜与平移」，v3.5.18 起叠加屏幕朝向的 2D 椭圆枕头与小被子 billboard（不是 3D 布料/蒙皮，不随呼吸起伏与透视变化），无翻身；只验证 150×220 与 450×660；v3.5.20 起点击/拖动（含坐姿任意左键按下）、托盘唤醒、计时与照顾动作唤醒均为 0.28 s 缓出，醒后缓出窗口内请求新打盹/躺睡会 `ignored (waking)`，仅转圈/跳跃/坐→躺直接切换仍即时清姿；未加前臂弯曲（再折易穿裙），头部/躯干未另做低头；尾巴/头发仍由引擎弹簧接管。
- 转圈/跳跃的惯性覆盖引擎现成的 3 条弹簧链（尾巴与左右发束），v3.5.16 起尾链运动增益 `3.0`、发束 `1.0`；**裙体本身没有独立弹簧骨**；惯性由虚拟位移折算，不是真实物理角速度积分；水环/气泡为应用层 2D billboard 粒子。
- 许可：Q版应用层为 PolyForm Noncommercial 1.0.0（source-available，非 OSI 开源）；3D 引擎 `wg3d.dll` 为私有专有组件；角色与美术资产仅限个人非商业使用。历史 `main` 分支为 MIT 归档，不适用于本 Q版包。