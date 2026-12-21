# 鲸鱼娘 Q版 3D 桌宠 v1（`v3.5.17-qban` · Pre-release）

> 全年龄 Q版 3D 鲸鱼女仆；Pre-release 测试版，**未签名**。本版在 `v3.5.16-qban` 的尾链运动增益基础上，给托盘打盹新增第二个睡姿入口「躺下睡会儿」：复用 20 s 打盹计时、闭眼、慢呼吸、Zzz 粒子、点击/拖动/托盘/轻养成唤醒与 0.36 s/0.28 s 缓动，在壳层渲染世界矩阵叠加 `-85°` 内平面旋转与 `(-0.65, +0.50)` 平移，并同步修正 Zzz 生成位置。只改壳 `hosts/win-shell/{main.cpp,shell_ui.cpp,shell_ui.h}`，不改模型、不改 `wg3d.dll`、不改表情/低打扰/轻养成逻辑；`v3.5.0-qban` ~ `v3.5.16-qban` 原资产保留作历史版本。

## 下载与校验

- 文件：`WhaleGirlQBan_v1.zip`（9,363,529 字节，约 9.36 MB，12 个文件 + `3d/assets/` 目录条目）
- SHA-256：`d87172bd1ba05fc3f92f1f8af1c7fcc9d8e356fee42a4758809e815b3d3b4f15`
- 校验（Windows PowerShell）：

```powershell
Get-FileHash .\WhaleGirlQBan_v1.zip -Algorithm SHA256
# 输出应为 D87172BD1BA05FC3F92F1F8AF1C7FCC9D8E356FEE42A4758809E815B3D3B4F15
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

## 相对 `v3.5.16-qban` 的变化

- **托盘「躺下睡会儿」侧卧打盹（只改壳 `hosts/win-shell/{main.cpp,shell_ui.cpp,shell_ui.h}`；`wg3d.dll` 与模型未变）**：
  - 菜单：在「打个盹」下新增「躺下睡会儿」（`ID_TRAY_LIE=1026`，日志 `Lie: requested from the tray`）；躺睡中显示「叫醒她（躺睡）」并勾选；坐姿打盹直接点「躺下睡会儿」会先 `Nap: off reason=tray poseOut=clear` 再进入躺睡；动作互斥/拖动/旋转/跳跃中以 `Lie: ignored (busy)` 拒绝。
  - 姿态：复用 20 s 打盹计时、闭眼、慢呼吸、Zzz、点击/拖动/托盘/轻养成提前唤醒与 0.36 s 入 / 0.28 s 出缓动；渲染世界矩阵叠加 `lieBlend = smoothstep(napPoseBlend)`、`totalLean = napLean + (-85°)*lieBlend`、`hopX=-0.65*lieBlend`、`hopY += 0.50*lieBlend`；`napLying` 随 `napPoseBlend` 缓出归零，退出不瞬弹；躺睡时 Zzz 改为在身体上方偏右生成（`zzX=0.35±0.07, zzY=1.30`）。
  - 调试旋钮：`WHALE3D_LIE_ANGLE_DEG / _DX / _DY / _ZZ_X / _ZZ_Y`（默认即正式值 `-85 / -0.65 / 0.50 / 0.35 / 1.30`，仅作 A/B，不设即可）；`lieActive` 与 `napActive` 一并进入低打扰状态机。
  - 证据：`actions/nap_lie_450_sheet.png` / `actions/nap_lie_150_sheet.png`（450×660 与 150×220 入躺→闭眼 Zzz→缓出回站，全程不裁切）；日志 `NapPose: lie target=1.00 dropBase=0.160 blendIn=0.36s blendOut=0.28s angle=-85.0 dx=-0.650 dy=0.500`、`Lie: on duration=3.2s face=blink`、`Nap: off reason=timer ... poseOut=blend`、`overrides cleared`；`actions/lie_switch.log` 证明坐→躺切换不卡；`actions/nap_lie_click.log` 真实鼠标点击躺姿头部 `pick: joint=Head ... kind=head` 后 `Nap: off reason=click ... poseOut=blend`；`_test_nap_realmouse.py` 真实菜单枚举出现 `(9, '躺下睡会儿')`；`_release_e2e.py` 8 场景 `exit=0`。
  - 成品：壳 `3,768,568 B / 97B0E06F5E7C33FA2DAE3C7FDFE7C84E3475BEA4CCE3BE582CD0CB08F33D5A72`；`wg3d.dll` 未变 `4,071,156 B / 9563EC14...`；模型未变 `B8D0FB5E...`。
  - 演示 GIF 重录：`演示/动作演示.gif` 130 帧 / 330×480 / 7.8 s / 2,808,556 B（SHA-256 `1901FA27AE3BB945B126FE4C4C6FAEDD02EFDF40D1487B2986C73474F2BC4FF1`），新增躺睡段。
- 继续沿用 `v3.5.16-qban` 的尾链运动增益 `motionGain=3.0`、`v3.5.15-qban` 的 `surprised` 引擎权重加强、`v3.5.14-qban` 的坐姿打盹双手放膝与缓动、`v3.5.12-qban` 的引擎 selfSkel 姿态 hook、`v3.5.11-qban` 的 `surprised` startle 冲量、`v3.5.10-qban` 的动作惯性幅值收敛及全部低打扰/轻养成/Toon 逻辑。

## 本版要点

- 全年龄 Q版 3D 鲸鱼女仆，默认窗口 150×220；模型 35,488 三角 / 28 关节 / 408 morph targets。
- 默认 Toon + 1px 描边；低打扰规则（输入区让位、全屏自动隐藏、托盘免打扰开关）；轻养成与托盘菜单。
- `whale_girl_qban.wgm` SHA-256：`B8D0FB5E148B837D21B648310ACE080C9EBF6EF420C857BA059C9136D51FED5D`（未变）
- `whale3d.exe` SHA-256：`97B0E06F5E7C33FA2DAE3C7FDFE7C84E3475BEA4CCE3BE582CD0CB08F33D5A72`（3,768,568 字节，本版更新）
- `wg3d.dll` SHA-256：`9563EC140E1843DBB0CBED5E70D6A039593B52970F68496122E216E87D098E0C`（4,071,156 字节，0.168.0，本版未变）
- 尾/裙逐三角碰撞门禁 `GATE: PASS`（模型未变沿用）；动作惯性包络审计按尾链 gain=3.0 重跑 `GATE: PASS`；`_release_e2e.py` 8 场景 `exit=0`（细节见 `Q版说明.md`）。

## 已知限制

- 未签名，SmartScreen 会提示未知发布者。
- 解压/安装路径请使用纯英文或数字；中文路径下 2D 卡面层清单可能加载失败（核心 3D 与启动问好不受影响）。
- 惊讶未加汗滴/震惊符号/镜头抖动，v3.5.15 加强后的瞪眼 + 抬眉 + O 形张嘴 + 壳层短促 squash/回弹在 150×220 下已明显可辨；`surprised` 强度不再列为主打磨项。
- 坐姿/躺睡打盹是关节姿态 + 壳层变换而非动画 clip：v3.5.13 起入座/计时醒有缓动，v3.5.14 起坐姿双手放膝；v3.5.17 躺睡为「坐姿关节姿态 + 整模 -85° 倾斜与平移」，无被子/枕头/翻身，只验证 150×220 与 450×660；直接点击/拖动/旋转/跳跃唤醒仍即时清除姿态（计时/点击为缓出）；未加前臂弯曲（再折易穿裙），头部/躯干未另做低头；尾巴/头发仍由引擎弹簧接管。
- 转圈/跳跃的惯性覆盖引擎现成的 3 条弹簧链（尾巴与左右发束），v3.5.16 起尾链运动增益 `3.0`、发束 `1.0`；**裙体本身没有独立弹簧骨**；惯性由虚拟位移折算，不是真实物理角速度积分；水环/气泡为应用层 2D billboard 粒子。
- 许可：Q版应用层为 PolyForm Noncommercial 1.0.0（source-available，非 OSI 开源）；3D 引擎 `wg3d.dll` 为私有专有组件；角色与美术资产仅限个人非商业使用。历史 `main` 分支为 MIT 归档，不适用于本 Q版包。