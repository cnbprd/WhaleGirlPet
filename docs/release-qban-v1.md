# 鲸鱼娘 Q版 3D 桌宠 v1（`v3.5.13-qban` · Pre-release）

> 全年龄 Q版 3D 鲸鱼女仆；Pre-release 测试版，**未签名**。本版在 `v3.5.12-qban` 的坐姿打盹基础上补上站↔坐缓动（入座 0.36 s、计时醒 0.28 s），只改壳层 `main.cpp`，不改 `wg3d.dll`/模型/表情/唤醒/互斥逻辑；`v3.5.0-qban` ~ `v3.5.12-qban` 原资产保留作历史版本。

## 下载与校验

- 文件：`WhaleGirlQBan_v1.zip`（8,905,743 字节，约 8.91 MB，13 个条目）
- SHA-256：`372f42cc36230f772b926bb2614e6659e036b5de8ff7915b2110da988f9c03e1`
- 校验（Windows PowerShell）：

```powershell
Get-FileHash .\WhaleGirlQBan_v1.zip -Algorithm SHA256
# 输出应为 372F42CC36230F772B926BB2614E6659E036B5DE8FF7915B2110DA988F9C03E1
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

## 相对 `v3.5.12-qban` 的变化

- **坐姿打盹站↔坐缓动（只改壳 `hosts/win-shell/main.cpp`；`wg3d.dll` 0.168.0 未变）**：
  - 新增 `napPoseBlend`（0→1）/`napPoseTarget` 与 `applyNapPose(blend)`：用 smoothstep `b²(3−2b)` 同时缩放四腿关节角与绘制下移量，入座 0.36 s；计时自然醒 0.28 s 缓出（`Nap: off reason=timer ... poseOut=blend`），归零后才 `clearSelfJointRotations()`。
  - 直接交互/动作唤醒（`press`/`spin`/`jump`/`tray`/`care`）立即清 override（`poseOut=clear`），避免拖动或旋转时腿半折叠；`nap_busy.log` 验证打盹中触发转圈/跳跃仍先清姿态再执行。
  - 实测：450×660 `_test_nap_blend.py` → `actions/nap_blend_450_sheet.png`（00_stand → 01/02 入座中段 → 03 坐稳 → 10–15 缓出中段 → 16 站姿）；日志 `NapPose: sit target=1.00 dropBase=0.160 blendIn=0.36s blendOut=0.28s`、`NapPose: self joint axis=x angle=1.45 ... blend=1.000 applied=4/4 dropY=0.160`、`NapPose: self joint overrides cleared`。150×220 `_test_nap_clean.py`（`nap_sit_release_v3513.log`）同样通过。
  - 演示 GIF 重录：`演示/动作演示.gif` 112 帧 / 2,348,961 B（SHA-256 `D4E6A270F97587BEABFE353376EFBB3CE1EA08170DAE76D5C4A48048BB5D2A3E`）。
- 继续沿用 `v3.5.12-qban` 的引擎 selfSkel 姿态 hook（`wg3d.dll` 0.168.0）与坐姿贴地、`v3.5.11-qban` 的 `surprised` 壳层 startle 冲量、`v3.5.10-qban` 的动作惯性幅值收敛（`audit_action_springs.py` `GATE: PASS`）及全部低打扰/轻养成/Toon 逻辑。

## 本版要点

- 全年龄 Q版 3D 鲸鱼女仆，默认窗口 150×220；模型 35,488 三角 / 28 关节 / 408 morph targets。
- 默认 Toon + 1px 描边；低打扰规则（输入区让位、全屏自动隐藏、托盘免打扰开关）；轻养成与托盘菜单。
- `whale_girl_qban.wgm` SHA-256：`B8D0FB5E148B837D21B648310ACE080C9EBF6EF420C857BA059C9136D51FED5D`
- `whale3d.exe` SHA-256：`7304FF45ACAF40C14F5A6A536ED25303EA4632445F02F6C6B427E9EBBE61FE1D`（3,763,838 字节，链接 `wg3d.dll` `D92CD31B...`）
- `wg3d.dll` SHA-256：`D92CD31B8CFCC0E1EA0CE9A9544332637497EA27C3AEE0C9AA7C016A0B3EA4A6`（4,065,506 字节，0.168.0）
- 尾/裙逐三角碰撞门禁 `GATE: PASS`；动作惯性包络审计 `GATE: PASS`；`_release_e2e.py` 8 场景 `exit=0`（模型/引擎未变；细节见 `Q版说明.md`）。

## 已知限制

- 未签名，SmartScreen 会提示未知发布者。
- 解压/安装路径请使用纯英文或数字；中文路径下 2D 卡面层清单可能加载失败（核心 3D 与启动问好不受影响）。
- 小尺寸下 `surprised` 仍偏细腻：150×220 可区分但不如 450×660 明显；未加汗滴/漫画冲击符号，后续如需更强可再评估。
- 坐姿打盹是关节姿态 + 壳层下移而非动画 clip：v3.5.13 起入座/计时醒有缓动，但直接点击/拖动/旋转/跳跃唤醒仍即时清除姿态；手臂未另调（自然垂在身侧）；尾巴/头发仍由引擎弹簧接管。
- 转圈/跳跃的惯性只覆盖引擎现成的 3 条弹簧链（尾巴与左右发束），**裙体本身没有独立弹簧骨**；惯性由虚拟位移折算，不是真实物理角速度积分；水环/气泡为应用层 2D billboard 粒子。
- 尚无躺下主动作。
- 许可：Q版应用层为 PolyForm Noncommercial 1.0.0（source-available，非 OSI 开源）；3D 引擎 `wg3d.dll` 为私有专有组件；角色与美术资产仅限个人非商业使用。历史 `main` 分支为 MIT 归档，不适用于本 Q版包。