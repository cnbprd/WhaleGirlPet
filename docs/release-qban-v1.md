# 鲸鱼娘 Q版 3D 桌宠 v1（`v3.5.14-qban` · Pre-release）

> 全年龄 Q版 3D 鲸鱼女仆；Pre-release 测试版，**未签名**。本版在 `v3.5.13-qban` 的坐姿打盹缓动基础上，让双臂同步内收、双手放到膝上，使打盹上半身不再像站着；只改壳层 `main.cpp`，不改 `wg3d.dll`/模型/表情/唤醒/互斥逻辑；`v3.5.0-qban` ~ `v3.5.13-qban` 原资产保留作历史版本。

## 下载与校验

- 文件：`WhaleGirlQBan_v1.zip`（8,889,674 字节，约 8.89 MB，13 个条目）
- SHA-256：`589a72fde4dc95831304006bb5a0eadc8d91a5bfadb880e707e4c3ea980eca76`
- 校验（Windows PowerShell）：

```powershell
Get-FileHash .\WhaleGirlQBan_v1.zip -Algorithm SHA256
# 输出应为 589A72FDE4DC95831304006BB5A0EADC8D91A5BFADB880E707E4C3EA980ECA76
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

## 相对 `v3.5.13-qban` 的变化

- **打盹双手放膝（只改壳 `hosts/win-shell/main.cpp`；`wg3d.dll` 0.168.0 未变）**：
  - `LeftArm`/`RightArm` 绕局部 X 轴 `-0.60 rad`（两侧同号内收；实测右臂同号 `-X` 才会内收，异号会把一侧外展），`ForeArm` 保持 0；角度乘以 smoothstep `eased`，随入座 0.36 s / 计时醒 0.28 s 一起平滑收放；直接交互/动作唤醒仍立即清全部 override（`poseOut=clear`）。
  - 日志：`NapPose: self joint ... applied=4/4 dropY=0.160 arms=4/4 arm=x-0.60*1 fore=x0.00*1`。
  - 实测：450×660 `_test_nap_blend.py` → `actions/nap_arms_blend_450_sheet.png`（入座中段手臂随腿一起从身侧收到膝上、计时醒平滑放回）；150×220 `actions/nap_arms_150_sheet.png` 双手贴在围裙/膝上，小尺寸可辨。调参对比：`arm_sweep1..6.png`、`arm_final3.png`（x `-0.55/-0.60/-0.65` 中取 `-0.60`）。
  - 演示 GIF 重录：`演示/动作演示.gif` 112 帧 / 2,330,964 B（SHA-256 `99C6491C3F0DCEA5E2CFF7995C64AC3CA1792233223616BB1DE952B378ADB545`）。
- 继续沿用 `v3.5.13-qban` 的坐姿缓动与 `v3.5.12-qban` 的引擎 selfSkel 姿态 hook（`wg3d.dll` 0.168.0）、`v3.5.11-qban` 的 `surprised` startle 冲量、`v3.5.10-qban` 的动作惯性幅值收敛及全部低打扰/轻养成/Toon 逻辑。

## 本版要点

- 全年龄 Q版 3D 鲸鱼女仆，默认窗口 150×220；模型 35,488 三角 / 28 关节 / 408 morph targets。
- 默认 Toon + 1px 描边；低打扰规则（输入区让位、全屏自动隐藏、托盘免打扰开关）；轻养成与托盘菜单。
- `whale_girl_qban.wgm` SHA-256：`B8D0FB5E148B837D21B648310ACE080C9EBF6EF420C857BA059C9136D51FED5D`
- `whale3d.exe` SHA-256：`C43B12F0F15695EDE43E71A8C1E07C87EC8E4620D649CEA9E09BFF06C71BCD96`（3,766,398 字节，链接 `wg3d.dll` `D92CD31B...`）
- `wg3d.dll` SHA-256：`D92CD31B8CFCC0E1EA0CE9A9544332637497EA27C3AEE0C9AA7C0160B3EA4A6`（4,065,506 字节，0.168.0）
- 尾/裙逐三角碰撞门禁 `GATE: PASS`；动作惯性包络审计 `GATE: PASS`；`_release_e2e.py` 8 场景 `exit=0`（模型/引擎未变；细节见 `Q版说明.md`）。

## 已知限制

- 未签名，SmartScreen 会提示未知发布者。
- 解压/安装路径请使用纯英文或数字；中文路径下 2D 卡面层清单可能加载失败（核心 3D 与启动问好不受影响）。
- 小尺寸下 `surprised` 仍偏细腻：150×220 可区分但不如 450×660 明显；未加汗滴/漫画冲击符号，后续如需更强可再评估。
- 坐姿打盹是关节姿态 + 壳层下移而非动画 clip：v3.5.13 起入座/计时醒有缓动，v3.5.14 起打盹时双手放膝；直接点击/拖动/旋转/跳跃唤醒仍即时清除姿态；未加前臂弯曲（再折易穿裙），头部/躯干未另做低头；尾巴/头发仍由引擎弹簧接管。
- 转圈/跳跃的惯性只覆盖引擎现成的 3 条弹簧链（尾巴与左右发束），**裙体本身没有独立弹簧骨**；惯性由虚拟位移折算，不是真实物理角速度积分；水环/气泡为应用层 2D billboard 粒子。
- 尚无躺下主动作。
- 许可：Q版应用层为 PolyForm Noncommercial 1.0.0（source-available，非 OSI 开源）；3D 引擎 `wg3d.dll` 为私有专有组件；角色与美术资产仅限个人非商业使用。历史 `main` 分支为 MIT 归档，不适用于本 Q版包。