# 鲸鱼娘 Q版 3D 桌宠 v1（`v3.5.16-qban` · Pre-release）

> 全年龄 Q版 3D 鲸鱼女仆；Pre-release 测试版，**未签名**。本版在 `v3.5.15-qban` 的 `surprised` 权重加强基础上，给引擎弹簧链加入逐链运动增益 `motionGain`，并让 Q版壳默认把尾链运动增益设为 `3.0`（发束保持 `1.0`），让转圈/跳跃时尾巴甩动更明显；同时同步更新动作包络审计并复跑 `GATE: PASS`。只改引擎 `src/model_impl.h` / `src/model.cpp` 与壳 `hosts/win-shell/main.cpp` 的默认 env 一行，不改模型、不改表情/打盹/低打扰/轻养成逻辑；`v3.5.0-qban` ~ `v3.5.15-qban` 原资产保留作历史版本。

## 下载与校验

- 文件：`WhaleGirlQBan_v1.zip`（8,820,948 字节，约 8.82 MB，12 个文件 + `3d/assets/` 目录条目）
- SHA-256：`03809aff60c08ed93b7853fe88f843359695e090f3db3a9b6f18e97d60e2bee2`
- 校验（Windows PowerShell）：

```powershell
Get-FileHash .\WhaleGirlQBan_v1.zip -Algorithm SHA256
# 输出应为 03809AFF60C08ED93B7853FE88F843359695E090F3DB3A9B6F18E97D60E2BEE2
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
- `3d/whale3d.exe`、`SDL3.dll`、`wg3d.dll`（0.168.0，本版更新尾链运动增益）、`assets/models/whale_girl_qban.wgm`
- `assets/2d_bridge/atlas.png`、`manifest.json`
- `Q版说明.md`
- `演示/总览海报.png`、`启动问好.gif`、`动作演示.gif`、`尺寸对照.png`

## 相对 `v3.5.15-qban` 的变化

- **尾链分链惯性增益（`src/model_impl.h` + `src/model.cpp` + 壳默认 env 一行）**：
  - `SpringState` 新增 `float motionGain = 1.0f`；初始化时对名称含 `tail` 的弹簧链读取 `WHALE3D_SPRING_TAIL_GAIN`（clamp `0..3`，默认 `1.0`），发束链保持 `1.0`。
  - `applySpringBonesSelf` 中 `motionX/motionY` 项乘 `spring.motionGain`；idle 摆动项与硬钳位不变；`WHALE3D_SPRING_TRACE` 追加 `gain=%.2f`。
  - Q版壳未显式设置该 env 时写入 `WHALE3D_SPRING_TAIL_GAIN=3.0`（调用方仍可覆盖，便于 A/B）；同位置保留 `WHALE3D_IDLE_POSE=0`。
  - 默认启动日志（未设 env）`actions/v3516_spin.log`：`spring[0] tail angleX=0.0000 angleZ=0.0027 gain=3.00 root=4 tip=14`，确认壳默认生效且只作用尾链。
  - 同环境 A/B（`WHALE3D_INERTIA_TRACE`）：跳跃 `virt=(0,2.0)` 帧尾链 x 响应由 gain=1 的 `0.042 → -0.002`（Δ≈0.044）扩大到 gain=3 的 `0.014 → -0.077`（Δ≈0.091，约 2×）；转圈全程尾链 x 约 `0.067 → -0.072`；联系表 `actions/tailg1/g2/g3_{spin,jump}_sheet.png` 与 `actions/v3516_{spin,jump}_sheet.png`。idle 相位每次启动不同，起止绝对值有噪声，故用同帧虚拟位移段对比响应量。
  - 审计包络同步（`audit_action_springs.py`）：按尾链 gain=3.0 更新最坏目标包络——转圈尾链 `|x|≤0.2043, |z|≤0.2134`、跳跃 `|x|≤0.2928, |z|≤0.112`（`0.2928` 仍在硬钳位 `0.30` 内；发束包络不变）；Blender 4.5 headless 复跑 `violations: none`、`GATE: PASS`（`actions/action_spring_audit.txt` / `.json`）。
  - 成品：壳 `3,766,398 B / 1CBEE4AC689397E2A07D14E36418C55E9F2D7EE963278183423168F0588897E9`；`wg3d.dll` `4,071,156 B / 9563EC140E1843DBB0CBED5E70D6A039593B52970F68496122E216E87D098E0C`；模型未变 `B8D0FB5E...`。
  - 演示 GIF 重录：`演示/动作演示.gif` 写入 112 帧（GIF 实际 108 帧 / 6.72 s）/ 2,257,168 B（SHA-256 `75E427291AD6B6246BDCD65688168A4B2A23A3F9C3F8A45B167D9FF281D4B0D7`）。
- 继续沿用 `v3.5.15-qban` 的 `surprised` 引擎权重加强、`v3.5.14-qban` 的坐姿打盹双手放膝与缓动、`v3.5.12-qban` 的引擎 selfSkel 姿态 hook、`v3.5.11-qban` 的 `surprised` startle 冲量、`v3.5.10-qban` 的动作惯性幅值收敛及全部低打扰/轻养成/Toon 逻辑。

## 本版要点

- 全年龄 Q版 3D 鲸鱼女仆，默认窗口 150×220；模型 35,488 三角 / 28 关节 / 408 morph targets。
- 默认 Toon + 1px 描边；低打扰规则（输入区让位、全屏自动隐藏、托盘免打扰开关）；轻养成与托盘菜单。
- `whale_girl_qban.wgm` SHA-256：`B8D0FB5E148B837D21B648310ACE080C9EBF6EF420C857BA059C9136D51FED5D`（未变）
- `whale3d.exe` SHA-256：`1CBEE4AC689397E2A07D14E36418C55E9F2D7EE963278183423168F0588897E9`（3,766,398 字节，本版更新默认 env）
- `wg3d.dll` SHA-256：`9563EC140E1843DBB0CBED5E70D6A039593B52970F68496122E216E87D098E0C`（4,071,156 字节，0.168.0，本版更新尾链增益）
- 尾/裙逐三角碰撞门禁 `GATE: PASS`（模型未变沿用）；动作惯性包络审计按 gain=3.0 重跑 `GATE: PASS`；`_release_e2e.py` 8 场景 `exit=0`（细节见 `Q版说明.md`）。

## 已知限制

- 未签名，SmartScreen 会提示未知发布者。
- 解压/安装路径请使用纯英文或数字；中文路径下 2D 卡面层清单可能加载失败（核心 3D 与启动问好不受影响）。
- 惊讶未加汗滴/震惊符号/镜头抖动，v3.5.15 加强后的瞪眼 + 抬眉 + O 形张嘴 + 壳层短促 squash/回弹在 150×220 下已明显可辨；`surprised` 强度不再列为主打磨项。
- 坐姿打盹是关节姿态 + 壳层下移而非动画 clip：v3.5.13 起入座/计时醒有缓动，v3.5.14 起打盹时双手放膝；直接点击/拖动/旋转/跳跃唤醒仍即时清除姿态；未加前臂弯曲（再折易穿裙），头部/躯干未另做低头；尾巴/头发仍由引擎弹簧接管。
- 转圈/跳跃的惯性覆盖引擎现成的 3 条弹簧链（尾巴与左右发束），v3.5.16 起尾链运动增益 `3.0`、发束 `1.0`；**裙体本身没有独立弹簧骨**；惯性由虚拟位移折算，不是真实物理角速度积分；水环/气泡为应用层 2D billboard 粒子。
- 尚无躺下主动作。
- 许可：Q版应用层为 PolyForm Noncommercial 1.0.0（source-available，非 OSI 开源）；3D 引擎 `wg3d.dll` 为私有专有组件；角色与美术资产仅限个人非商业使用。历史 `main` 分支为 MIT 归档，不适用于本 Q版包。