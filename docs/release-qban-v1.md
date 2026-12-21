# 鲸鱼娘 Q版 3D 桌宠 v1（`v3.5.15-qban` · Pre-release）

> 全年龄 Q版 3D 鲸鱼女仆；Pre-release 测试版，**未签名**。本版在 `v3.5.14-qban` 的坐姿打盹双手放膝基础上，加强引擎层 `surprised` 的瞪眼/张嘴/抬眉权重，让 150×220 与 450×660 下惊讶表情一眼可辨；只改引擎 `src/model.cpp`，不改模型、不改壳、不改其他情绪/TTS/低打扰/打盹逻辑；`v3.5.0-qban` ~ `v3.5.14-qban` 原资产保留作历史版本。

## 下载与校验

- 文件：`WhaleGirlQBan_v1.zip`（8,907,187 字节，约 8.91 MB，13 个条目）
- SHA-256：`d4774289c45d9fd69367d2e2dee8ab672d2ef3f4bdab82fb71d9661b624c26d6`
- 校验（Windows PowerShell）：

```powershell
Get-FileHash .\WhaleGirlQBan_v1.zip -Algorithm SHA256
# 输出应为 D4774289C45D9FD69367D2E2DEE8AB672D2EF3F4BDAB82FB71D9661B624C26D6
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
- `3d/whale3d.exe`、`SDL3.dll`、`wg3d.dll`（0.168.0，本版更新权重）、`assets/models/whale_girl_qban.wgm`
- `assets/2d_bridge/atlas.png`、`manifest.json`
- `Q版说明.md`
- `演示/总览海报.png`、`启动问好.gif`、`动作演示.gif`、`尺寸对照.png`

## 相对 `v3.5.14-qban` 的变化

- **`surprised` 表情加强（只改 `F:\whale3d\WhaleGirl3DEngine-0156-build\src\model.cpp` 的 `buildMorphWeights`；模型 `whale_girl_qban.wgm` 与壳 `whale3d.exe` 未变）**：
  - `EyeWideLeft/Right` `0.80 → 1.00`；`JawOpen` `0.35 → 0.90`；`MouthFunnel` `0.10 → 0.70`；`BrowOuterUpLeft/Right` `0.90 → 1.00`；`BrowInnerUp` 保持 `0.75`。`JawOpen`/`MouthFunnel` 仍与 TTS `speakingBlend` 取 `max`，不遮挡说话口型。
  - 调试覆盖：`WHALE3D_SURPRISE_EYE/JAW/FUNNEL/BROW/BROWIN`（默认即正式值）；`WHALE3D_MORPH_TRACE=1` 输出 `MorphWeights surprise=... EyeWideL=... JawOpen=... MouthFunnel=...`。
  - 权重日志：`MorphWeights surprise=0.625 BrowOuterUpL=0.625 BrowInnerUp=0.469 EyeWideL=0.625 JawOpen=0.563 MouthFunnel=0.438`（= 0.625 × 默认权重，公式生效）。
  - 同脚本 A/B（`_test_surprised_strength.py`，旧权重 0.80/0.35/0.10/0.90 → 新默认）：150×220 全帧像素差 `3.26–4.31 → 4.78–5.94`，面部 ROI `20.69/18.92/20.63 → 33.11/30.74/33.62`（约 +60%，高于同次 happy 面部 ROI `29.63/28.79/30.48` 与 sad `12.90/11.85/14.34`）；450×660 全帧 `2.94–3.70 → 3.04–3.85`，面部 ROI `17.35/16.42/17.26 → 18.69/17.33/16.86`。
  - 视觉证据：`actions/surprised_face_compare_450x660_{before,v3515}.png`、`actions/surprised_face_compare_150x220_{before,v3515}.png`：睫毛线上抬、眼白更大、眉毛上挑、嘴从半开变成明显圆 O 形大张嘴；150×220 一眼可辨，未穿模到刘海/下巴。
  - 演示 GIF 重录：`演示/动作演示.gif` 112 帧 / 2,346,436 B（SHA-256 `B7DD3F5B00B892D37293D18C7FA3606A0D7C529B246D80A9C1C6C0877D8F5C54`）。
- 继续沿用 `v3.5.14-qban` 的坐姿打盹双手放膝与缓动、`v3.5.12-qban` 的引擎 selfSkel 姿态 hook、`v3.5.11-qban` 的 `surprised` startle 冲量、`v3.5.10-qban` 的动作惯性幅值收敛及全部低打扰/轻养成/Toon 逻辑。

## 本版要点

- 全年龄 Q版 3D 鲸鱼女仆，默认窗口 150×220；模型 35,488 三角 / 28 关节 / 408 morph targets。
- 默认 Toon + 1px 描边；低打扰规则（输入区让位、全屏自动隐藏、托盘免打扰开关）；轻养成与托盘菜单。
- `whale_girl_qban.wgm` SHA-256：`B8D0FB5E148B837D21B648310ACE080C9EBF6EF420C857BA059C9136D51FED5D`（未变）
- `whale3d.exe` SHA-256：`C43B12F0F15695EDE43E71A8C1E07C87EC8E4620D649CEA9E09BFF06C71BCD96`（3,766,398 字节，未变）
- `wg3d.dll` SHA-256：`DB67086E60740DBDF4792C14749180B00BBFF5D65C2A0B89347E6901AF4750EC`（4,070,832 字节，0.168.0，本版更新）
- 尾/裙逐三角碰撞门禁 `GATE: PASS`；动作惯性包络审计 `GATE: PASS`（模型未变沿用）；`_release_e2e.py` 8 场景 `exit=0`（细节见 `Q版说明.md`）。

## 已知限制

- 未签名，SmartScreen 会提示未知发布者。
- 解压/安装路径请使用纯英文或数字；中文路径下 2D 卡面层清单可能加载失败（核心 3D 与启动问好不受影响）。
- 惊讶未加汗滴/震惊符号/镜头抖动，靠瞪眼 + 抬眉 + O 形张嘴 + 壳层短促 squash/回弹；`surprised` 表情强度已不再列为主打磨项。
- 坐姿打盹是关节姿态 + 壳层下移而非动画 clip：v3.5.13 起入座/计时醒有缓动，v3.5.14 起打盹时双手放膝；直接点击/拖动/旋转/跳跃唤醒仍即时清除姿态；未加前臂弯曲（再折易穿裙），头部/躯干未另做低头；尾巴/头发仍由引擎弹簧接管。
- 转圈/跳跃的惯性只覆盖引擎现成的 3 条弹簧链（尾巴与左右发束），**裙体本身没有独立弹簧骨**；惯性由虚拟位移折算，不是真实物理角速度积分；水环/气泡为应用层 2D billboard 粒子。
- 尚无躺下主动作。
- 许可：Q版应用层为 PolyForm Noncommercial 1.0.0（source-available，非 OSI 开源）；3D 引擎 `wg3d.dll` 为私有专有组件；角色与美术资产仅限个人非商业使用。历史 `main` 分支为 MIT 归档，不适用于本 Q版包。