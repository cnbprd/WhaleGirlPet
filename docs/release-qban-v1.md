# 鲸鱼娘 Q版 3D 桌宠 v1（`v3.5.11-qban` · Pre-release）

> 全年龄 Q版 3D 鲸鱼女仆；Pre-release 测试版，**未签名**。本版在 `v3.5.10-qban` 的动作惯性幅值收敛基础上，给 `surprised` 表情到达时补一个 Q 版“一缩 + 回弹”的壳层 squash 冲量，提高 150×220 下惊讶辨识度（不改 `wg3d.dll`、不改模型 morph）；`v3.5.0-qban` ~ `v3.5.10-qban` 原资产保留作历史版本。

## 下载与校验

- 文件：`WhaleGirlQBan_v1.zip`（9,215,498 字节，约 9.22 MB，13 个条目）
- SHA-256：`0208675eef97f6c83cea25d408b21b32fbdbc463f88c41c0689beff01adc7330`
- 校验（Windows PowerShell）：

```powershell
Get-FileHash .\WhaleGirlQBan_v1.zip -Algorithm SHA256
# 输出应为 0208675EEF97F6C83CEA25D408B21B32FBDBC463F88C41C0689BEFF01ADC7330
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
- `3d/whale3d.exe`、`SDL3.dll`、`wg3d.dll`、`assets/models/whale_girl_qban.wgm`
- `assets/2d_bridge/atlas.png`、`manifest.json`
- `Q版说明.md`
- `演示/总览海报.png`、`启动问好.gif`、`动作演示.gif`、`尺寸对照.png`

## 相对 `v3.5.10-qban` 的变化

- **`surprised` 惊讶“一缩”冲量（只改 Q版壳 `main.cpp`，引擎仓提交 `9b1752e`，未改 `wg3d.dll`、未改模型、未改表情白名单/打盹/低打扰/动作互斥逻辑）**：
  - UDP emotion 成功应用且名称为 `surprised`/`surprise`、`intensity>0.05`、dynamics 开启时：`dynamics.applyImpulse(0, 0, clamp(0.45·intensity, 0.08, 0.55))`；日志 `Emotion startle: surprised intensity=0.90 squashImpulse=0.40`。
  - 实测 `_test_surprised_strength.py`（标签 `startle`，`ignored_count 0`）：450×660 相对 neutral 全帧平均像素差 surprised `2.30/2.40/2.72`（happy `2.43/2.64/2.98`、sad `1.88/2.36/2.95`），面部 ROI `14.89/13.60/13.54`；150×220 全帧 `4.84/5.12/5.96`（happy `4.29/4.50/5.02`、sad `1.86/1.97/2.51`），面部 ROI `33.49/31.20/33.96`；对照此前 450 口径 1.46–2.02 已明显提升至不低于 happy。
  - 演示 GIF 重录：`演示/动作演示.gif` 112 帧 / 2,458,971 B（SHA-256 `69CCFF40C78A70211D53E385F688AC29B5B659BDB9141F2068939EDBB95D4BF1`）。
- 继续沿用 `v3.5.10-qban` 的动作惯性幅值收敛（spin 0.25 / hop 8 / jump 3.0，最坏目标包络 `audit_action_springs.py` `GATE: PASS`）、`v3.5.9-qban` 的转圈/跳跃惯性滞后、`v3.5.8-qban` 的打盹可辨识度打磨及全部低打扰/轻养成/Toon 逻辑。

## 本版要点

- 全年龄 Q版 3D 鲸鱼女仆，默认窗口 150×220；模型 35,488 三角 / 28 关节 / 408 morph targets。
- 默认 Toon + 1px 描边；低打扰规则（输入区让位、全屏自动隐藏、托盘免打扰开关）；轻养成与托盘菜单。
- `whale_girl_qban.wgm` SHA-256：`B8D0FB5E148B837D21B648310ACE080C9EBF6EF420C857BA059C9136D51FED5D`
- `whale3d.exe` SHA-256：`3607BFEC56253B1639395B2D8D56FD06EBCA1EAE4D314535C46CAA99648912D1`（3,760,187 字节，链接 `wg3d.dll` `60162C51...` 未变）
- 尾/裙逐三角碰撞门禁：`GATE: PASS`；动作惯性包络审计：`GATE: PASS`（模型未变；细节见 `Q版说明.md`）。

## 已知限制

- 未签名，SmartScreen 会提示未知发布者。
- 解压/安装路径请使用纯英文或数字；中文路径下 2D 卡面层清单可能加载失败（核心 3D 与启动问好不受影响）。
- 小尺寸下 `surprised` 仍偏细腻：150×220 可区分但不如 450×660 明显；未加汗滴/漫画冲击符号，后续如需更强可再评估。
- 「打个盹」是站姿闭眼 + 慢呼吸 + 轻摆 + Zzz 的表现层状态，没有坐下/躺下姿态；150×220 下闭眼线条本身仍细，但蓝色 Zzz 与轻摆已能清晰表达在打盹。
- 转圈/跳跃的惯性只覆盖引擎现成的 3 条弹簧链（尾巴与左右发束），**裙体本身没有独立弹簧骨**；惯性由虚拟位移折算，不是真实物理角速度积分；水环/气泡为应用层 2D billboard 粒子。
- 尚无坐下/躺下等其它主动作。
- 许可：Q版应用层为 PolyForm Noncommercial 1.0.0（source-available，非 OSI 开源）；3D 引擎 `wg3d.dll` 为私有专有组件；角色与美术资产仅限个人非商业使用。历史 `main` 分支为 MIT 归档，不适用于本 Q版包。