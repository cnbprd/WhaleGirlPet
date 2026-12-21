# 鲸鱼娘 Q版 3D 桌宠 v1（`v3.5.10-qban` · Pre-release）

> 全年龄 Q版 3D 鲸鱼女仆；Pre-release 测试版，**未签名**。本版在 `v3.5.9-qban` 的转圈/跳跃头发与尾巴惯性滞后基础上，补做动作包络下的尾/发/裙逐三角审计，发现原增益把 2 节发束链打到接近 clamp 并切入裙/躯干，因此下调惯性增益并复跑门禁；`v3.5.0-qban` ~ `v3.5.9-qban` 原资产保留作历史版本。

## 下载与校验

- 文件：`WhaleGirlQBan_v1.zip`（9,120,888 字节，约 9.12 MB，13 个条目）
- SHA-256：`20c1cae34228383f241020c8cd0ec1d5085eb186d85f3bb0ff171ffe5e001c16`
- 校验（Windows PowerShell）：

```powershell
Get-FileHash .\WhaleGirlQBan_v1.zip -Algorithm SHA256
# 输出应为 20C1CAE34228383F241020C8CD0EC1D5085EB186D85F3BB0FF171FFE5E001C16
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

## 相对 `v3.5.9-qban` 的变化

- **动作惯性幅值收敛（只改 Q版壳 `main.cpp`，引擎仓提交 `6455ddb`，未改 `wg3d.dll`、未改模型、未改唤醒/互斥/低打扰/轻养成逻辑）**：
  - 新增 `build/qban_v1/audit_action_springs.py`（Blender 4.5，逐三角 BVH 交叉检测）：以 `whale_girl_qban.vrm` 与引擎相同的 local-rotation 分布数学建模，审计 rest + 转圈/跳跃实测峰值 + ×1.25 裕量 + 16 组信息性 clamp 姿态。
  - 审计发现：v3.5.9 原增益（`spinRate×3.0 / hopV×40 / jumpV×12`）下 `spin_mid` hair-skirt 63 对、hair-torso 34 对；幅值 ×0.65 起头发再切入裙；2 节发束链角度 >约 0.16 rad 即切入裙/躯干。tail 侧按旧尾/裙门禁（`tail3` 对裙 0 命中、间距 ≥0.030 m、裙重叠 ≤1.2× 基线且穿入 ≤基线+5 mm），hair 侧按对裙/躯干/腿新增 0（rest 贴臂 258 对为基线）判定。
  - 调参后：`virtX += spinRate * 0.8f`、`virtY += hopV * 12.0f`、`virtY += jumpV * 3.5f`；`WHALE3D_INERTIA_TRACE=1` 日志扩展为三条链 `tail=(ax,az) hairL=(ax,az) hairR=(ax,az)`。
  - 实测：450×660 转圈 `inertia4_spin_450.log` 峰值 `tail=(0.075,0.149)`、`hairL=(-0.100,0.029)`、`hairR=(-0.044,0.105)`；跳跃 `inertia4_jump_450.log` 峰值 `hairL=-0.131`、`hairR=0.096`、`tail=(-0.021,-0.029)`。审计复跑 `actions/action_spring_audit.txt`：`tail3` 对裙 0 命中、tail3 最小间距 0.0661–0.0819 m、裙最大穿入 0.0583–0.0639 m（基线 0.0641 m）、hair 对裙/躯干/腿新增均为 0，`GATE: PASS`（退出码 0）；tail-hair 重叠仅作信息记录（旧门禁不含）。
  - 演示 GIF 重录：`演示/动作演示.gif` 112 帧 / 2,363,746 B（SHA-256 `CC380612761723AF8C7B31999182E77A8A3EAF609A5796609AC8B48AFCEBF83A`）。
- 继续沿用 `v3.5.9-qban` 的转圈/跳跃惯性滞后、`v3.5.8-qban` 的打盹可辨识度打磨（蓝色加粗 Zzz + 轻摆）、`v3.5.7-qban` 的托盘「打个盹」、`v3.5.6-qban` 的水环/气泡粒子及全部低打扰/轻养成/Toon/`surprised` 逻辑。

## 本版要点

- 全年龄 Q版 3D 鲸鱼女仆，默认窗口 150×220；模型 35,488 三角 / 28 关节 / 408 morph targets。
- 默认 Toon + 1px 描边；低打扰规则（输入区让位、全屏自动隐藏、托盘免打扰开关）；轻养成与托盘菜单。
- `whale_girl_qban.wgm` SHA-256：`B8D0FB5E148B837D21B648310ACE080C9EBF6EF420C857BA059C9136D51FED5D`
- `whale3d.exe` SHA-256：`53B73552531DB1241790F1C1C7F013F7159FCB54CE909E380C1357988C7DF355`（3,759,163 字节，链接 `wg3d.dll` `60162C51...` 未变）
- 尾/裙逐三角碰撞门禁：`GATE: PASS`；动作惯性包络审计：`GATE: PASS`（模型未变；细节见 `Q版说明.md`）。

## 已知限制

- 未签名，SmartScreen 会提示未知发布者。
- 解压/安装路径请使用纯英文或数字；中文路径下 2D 卡面层清单可能加载失败（核心 3D 与启动问好不受影响）。
- 小尺寸下 `surprised` 仍偏细腻：150×220 可区分但不如 450×660 明显；未加汗滴/漫画冲击符号，后续如需更强可再评估。
- 「打个盹」是站姿闭眼 + 慢呼吸 + 轻摆 + Zzz 的表现层状态，没有坐下/躺下姿态；150×220 下闭眼线条本身仍细，但蓝色 Zzz 与轻摆已能清晰表达在打盹。
- 转圈/跳跃的惯性只覆盖引擎现成的 3 条弹簧链（尾巴与左右发束），**裙体本身没有独立弹簧骨**；惯性由虚拟位移折算，不是真实物理角速度积分；水环/气泡为应用层 2D billboard 粒子。
- 尚无坐下/躺下等其它主动作。
- 许可：Q版应用层为 PolyForm Noncommercial 1.0.0（source-available，非 OSI 开源）；3D 引擎 `wg3d.dll` 为私有专有组件；角色与美术资产仅限个人非商业使用。历史 `main` 分支为 MIT 归档，不适用于本 Q版包。