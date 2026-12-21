# 鲸鱼娘 Q版 3D 桌宠 v1（`v3.5.22-qban` · Pre-release）

> 全年龄 Q版 3D 鲸鱼女仆；Pre-release 测试版，**未签名**。本版是「深挖bug」新一轮收口：修复启动约 4 秒的自动问好撞上用户已开始的打盹/躺睡时「只冒爱心、不挥手、不唤醒」的边界缺陷，并按 `pet_care.h` 实际实现校准轻养成说明表格。只改壳 `hosts/win-shell/main.cpp` 与 `Q版说明.md`，不改模型、不改 `wg3d.dll`、不改 `pet_care.h` 数值、不改计时/菜单 ID/低打扰判定；`v3.5.0-qban` ~ `v3.5.21-qban` 原资产保留作历史版本。

## 下载与校验

- 文件：`WhaleGirlQBan_v1.zip`（9,475,494 字节，约 9.48 MB，12 个文件 + 目录条目）
- SHA-256：`f0b4504c5c3d5b0422a101b2ca904b03882170db1c969e719441a3837877ffe8`
- 校验（Windows PowerShell）：

```powershell
Get-FileHash .\WhaleGirlQBan_v1.zip -Algorithm SHA256
# 输出应为 F0B4504C5C3D5B0422A101B2CA904B03882170DB1C969E719441A3837877FFE8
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

## 相对 `v3.5.21-qban` 的变化

- **启动自动问好 × 打盹边界修复（只改壳 `hosts/win-shell/main.cpp`，17 增 6 删；`wg3d.dll` 与模型未变）**：
  - **缺陷**：`greetPending` 在启动约 4 秒后触发，旧条件只检查输入/全屏/免打扰，未检查 `napping`。若用户在前 4 秒内点了「打个盹 / 躺下睡会儿」，到点仍会生成爱心并安装挥手 IK；但打盹的坐/躺手臂 override 盖住了挥手，于是画面上只有一颗爱心飘在闭眼睡觉的角色头顶，右臂没有抬起。这与 v3.5.21 修复的托盘「打个招呼」问题同源，只是入口换成了自动问好。
  - **修复**：启动问好判断先看 `napping`——已打盹/躺睡则取消本次自动问好，写日志 `Wave: greeting skipped (sleeping)`，不生成爱心、不安装挥手 IK、不强行唤醒；醒着时仍按原有输入/全屏/免打扰条件触发挥手 + 爱心。
  - **正反证据**：修复前 `actions/bug_greet_nap.log` / `bug_greet_nap_sheet.png`：`Nap: on` 后仍 `Wave: triggered by greeting` / `Wave: chain RightArm ready`，图里闭眼坐睡 + 爱心、无挥手；修复后 `actions/greet_nap_fixed.log` / `greet_nap_fixed_sheet.png`：6 帧均保持闭眼坐睡、无爱心无挥手，仅 `Wave: greeting skipped (sleeping)`；正向对照 `actions/greet_normal_fixed.log` / `greet_normal_fixed_sheet.png`：不打盹启动仍 `Wave: triggered by greeting` → `Wave: chain RightArm ready`，抓帧可见右臂抬起 + 爱心。
  - **回归**：`_test_nap_explicit.py nap_explicit_v3522` 通过（打盹→空投 `Nap: off reason=drop poseOut=clear`；躺睡→打招呼 `Nap: off reason=greet poseOut=blend` + 挥手）；`_release_e2e.py` 8 场景全部 `exit=0`（`actions_release/summary.json` 更新）。
  - **成品**：壳 `3,777,111 B / 030F3969BB84F84E412D5B649FE841619AC76AFF1080EC56AD635503A733288D`；`wg3d.dll` 未变 `4,071,156 B / 9563EC14...`；模型未变 `B8D0FB5E...`；演示 GIF 与 v3.5.18 起相同（128 帧 / 7.8 s / `2,699,174 B / 2D0FDF11...`，本版未重录）。
- **轻养成说明表格校准（只改 `Q版说明.md`，不改玩法代码）**：
  - 旧表写洗澡心情 +5、玩球心情 +12/清洁 -4/亲密度 +3、打工清洁 -6/心情 -3/亲密度 +1，且未列精力/经验；`pet_care.h` 实际实现一直是喂食心情 +6/精力 +2/经验 +6，洗澡心情 +4/精力 +4/经验 +4，玩球心情 +15/清洁 -2/精力 -10/亲密度 +2/经验 +8，打工清洁 -4/心情 -2/精力 -12/经验 +10 且不加亲密度；玩球门槛精力 ≥ 8、打工门槛饱食 ≥ 15 且精力 ≥ 15，在线精力每分钟 -0.18。本版按实现逐项修正表格，不给打工暗加亲密度。
- 继续沿用 `v3.5.21-qban` 的低打扰/打盹边界修复（暂停自动漫步时步态淡出、打盹中空投先唤醒再落下、打盹中托盘打招呼先缓出唤醒再挥手）、`v3.5.20-qban` 的打盹/躺睡过渡修复、`v3.5.18-qban` 的躺睡枕头与小被子 2D billboard、`v3.5.17-qban` 的托盘「躺下睡会儿」、`v3.5.16-qban` 的尾链运动增益 `motionGain=3.0`、`v3.5.15-qban` 的 `surprised` 引擎权重加强及全部低打扰/轻养成/Toon 逻辑。

## 本版要点

- 全年龄 Q版 3D 鲸鱼女仆，默认窗口 150×220；模型 35,488 三角 / 28 关节 / 408 morph targets。
- 默认 Toon + 1px 描边；低打扰规则（输入区让位、全屏自动隐藏、托盘免打扰开关）；轻养成与托盘菜单。
- 回归：`_release_e2e.py` 8 场景全部 `exit=0`；`_test_greet_nap.py`、`_test_greet_normal.py` 正反对照与 `_test_nap_explicit.py nap_explicit_v3522` 通过。
- `whale_girl_qban.wgm` SHA-256：`B8D0FB5E148B837D21B648310ACE080C9EBF6EF420C857BA059C9136D51FED5D`（未变）
- `whale3d.exe` SHA-256：`030F3969BB84F84E412D5B649FE841619AC76AFF1080EC56AD635503A733288D`（3,777,111 字节，本版更新）
- `wg3d.dll` SHA-256：`9563EC140E1843DBB0CBED5E70D6A039593B52970F68496122E216E87D098E0C`（4,071,156 字节，0.168.0，本版未变）
- 尾/裙逐三角碰撞门禁 `GATE: PASS`（模型未变沿用）；动作惯性包络审计按尾链 gain=3.0 沿用 `GATE: PASS`（模型/引擎未变；细节见 `Q版说明.md`）。

## 已知限制

- 未签名，SmartScreen 会提示未知发布者。
- 解压/安装路径请使用纯英文或数字；中文路径下 2D 卡面层清单可能加载失败（核心 3D 与启动问好不受影响）。
- 惊讶未加汗滴/震惊符号/镜头抖动，v3.5.15 加强后的瞪眼 + 抬眉 + O 形张嘴 + 壳层短促 squash/回弹在 150×220 下已明显可辨；`surprised` 强度不再列为主打磨项。
- 坐姿/躺睡打盹是关节姿态 + 壳层变换而非动画 clip：v3.5.13 起入座/计时醒有缓动，v3.5.14 起坐姿双手放膝；v3.5.17 躺睡为「坐姿关节姿态 + 整模 -85° 倾斜与平移」，v3.5.18 起叠加屏幕朝向的 2D 椭圆枕头与小被子 billboard（不是 3D 布料/蒙皮，不随呼吸起伏与透视变化），无翻身；只验证 150×220 与 450×660；v3.5.20 起点击/拖动（含坐姿任意左键按下）、托盘唤醒、计时与照顾动作唤醒均为 0.28 s 缓出，醒后缓出窗口内请求新打盹/躺睡会 `ignored (waking)`，仅转圈/跳跃/坐→躺直接切换仍即时清姿；v3.5.21 起暂停自动漫步时步态同步淡出，打盹中点「空投下来」会即时唤醒落地、点「打个招呼」会先 0.28 s 缓出唤醒再挥手；v3.5.22 起启动自动问好若撞上已开始的打盹/躺睡会直接取消并写 `Wave: greeting skipped (sleeping)`；未加前臂弯曲（再折易穿裙），头部/躯干未另做低头；尾巴/头发仍由引擎弹簧接管。
- 转圈/跳跃的惯性覆盖引擎现成的 3 条弹簧链（尾巴与左右发束），v3.5.16 起尾链运动增益 `3.0`、发束 `1.0`；**裙体本身没有独立弹簧骨**；惯性由虚拟位移折算，不是真实物理角速度积分；水环/气泡为应用层 2D billboard 粒子。
- 许可：Q版应用层为 PolyForm Noncommercial 1.0.0（source-available，非 OSI 开源）；3D 引擎 `wg3d.dll` 为私有专有组件；角色与美术资产仅限个人非商业使用。历史 `main` 分支为 MIT 归档，不适用于本 Q版包。