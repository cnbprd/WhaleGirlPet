# 鲸鱼娘 Q版 3D 桌宠 v1（`v3.5.2-qban` · Pre-release）

> 全年龄 Q版 3D 鲸鱼女仆；Pre-release 测试版，**未签名**。本版汇总 `v3.5.0-qban` 的 Q版模型表现修订与演示素材同步；`v3.5.0-qban` / `v3.5.1-qban` 原资产保留作历史版本。

## 下载与校验

- 文件：`WhaleGirlQBan_v1.zip`（7,893,499 字节，约 7.89 MB，13 个条目）
- SHA-256：`1611f14dfa41885c8683ca0b95c25676de5d6d5d3891c2dcdea02754f0716ce8`
- 校验（Windows PowerShell）：

```powershell
Get-FileHash .\WhaleGirlQBan_v1.zip -Algorithm SHA256
# 输出应为 1611F14DFA41885C8683CA0B95C25676DE5D6D5D3891C2DCDEA02754F0716CE8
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

## 相对 `v3.5.0-qban` 的变化

- **`surprised` 表情强度打磨（只改 Q版模型形状键，未改引擎/壳）**：
  - `EyeWide` 竖直因子 `1.14 → 1.30`、横向 `1.06 → 1.08`（仅 surprised 使用），morph 最大位移 `0.01344 → 0.02880 m`（2.14×）；
  - `BrowOuterUp` 抬升 `0.032 → 0.055`（仅 surprised 使用），morph 最大位移 `0.032 → 0.055 m`（1.72×）；
  - `BrowOuterUpLeft/Right` 新增惊讶专用嘴部形变（大 O 形张嘴/收窄），不依赖 `JawOpen`；`JawOpen` / `MouthFunnel` / `BrowInnerUp` 均保持原值，TTS 说话与 happy/sad/neutral 路径不变（GLB 对照最大位移 1.00×）。
- 真实壳抓帧：450×660 下 surprised 眼睛明显更大、眉毛抬高、O 形张嘴更明显；150×220 仍可区分但较细腻。证据见 `build/qban_v1/actions/surprised_face_compare_450x660_{old,new}.png` 与 `150x220` 对照，以及 `_test_surprised_strength.py` 四情绪 UDP 实测（`Emotion ignored=0`）。
- 回归：`_release_e2e.py` 发布目录新模型 8 场景 `exit=0`；`audit_tail_skirt.py` 重跑 `GATE: PASS`（顶点/三角数未变）。
- **演示素材同步**：重新实拍/录制 `演示/总览海报.png` 与 `演示/动作演示.gif`（含新 `surprised`）；`启动问好.gif` 与 `尺寸对照.png` 不含 `surprised` 变化，保持不变。

## 本版要点

- 全年龄 Q版 3D 鲸鱼女仆，默认窗口 150×220；模型 35,488 三角 / 28 关节 / 408 morph targets。
- 默认 Toon + 1px 描边；低打扰规则（输入区让位、全屏自动隐藏、托盘免打扰开关）；轻养成与托盘菜单。
- `whale_girl_qban.wgm` SHA-256：`B8D0FB5E148B837D21B648310ACE080C9EBF6EF420C857BA059C9136D51FED5D`
- `whale3d.exe` SHA-256：`12B4A56FF10933DDBF33186287DD0A838502A60FA5A6012F8ACE50DA7716F55A`
- 尾/裙逐三角碰撞门禁：`GATE: PASS`（细节见 `Q版说明.md`）。

## 已知限制

- 未签名，SmartScreen 会提示未知发布者。
- 解压/安装路径请使用纯英文或数字；中文路径下 2D 卡面层清单可能加载失败（核心 3D 与启动问好不受影响）。
- 小尺寸下 `surprised` 仍偏细腻：150×220 可区分但不如 450×660 明显；未加汗滴/漫画冲击符号，后续如需更强可再评估。
- 许可：Q版应用层为 PolyForm Noncommercial 1.0.0（source-available，非 OSI 开源）；3D 引擎 `wg3d.dll` 为私有专有组件；角色与美术资产仅限个人非商业使用。历史 `main` 分支为 MIT 归档，不适用于本 Q版包。
