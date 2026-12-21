# 鲸鱼娘 Q版 3D 桌宠 v1（`v3.5.10-qban` · Pre-release）

> 全年龄 Q版 3D 鲸鱼女仆；Pre-release 测试版，**未签名**。本版在 `v3.5.9-qban` 的转圈/跳跃头发与尾巴惯性滞后基础上，补做动作包络下的尾/发/裙逐三角审计，发现原增益把 2 节发束链打到接近 clamp 并切入裙/躯干，因此下调惯性增益并复跑门禁；`v3.5.0-qban` ~ `v3.5.9-qban` 原资产保留作历史版本。

## 下载与校验

- 文件：`WhaleGirlQBan_v1.zip`（9,140,061 字节，约 9.14 MB，13 个条目）
- SHA-256：`350928fa20ea99b18599d4000b56c59375dc24baf89ef039117b71a78b9ea7b7`
- 校验（Windows PowerShell）：

```powershell
Get-FileHash .\WhaleGirlQBan_v1.zip -Algorithm SHA256
# 输出应为 350928FA20EA99B18599D4000B56C59375DC24BAF89EF039117B71A78B9EA7B7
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

- **动作惯性幅值收敛（只改 Q版壳 `main.cpp`，引擎仓提交 `e0396ea`，未改 `wg3d.dll`、未改模型、未改唤醒/互斥/低打扰/轻养成逻辑）**：
  - 新增 `build/qban_v1/audit_action_springs.py`（Blender 4.5，逐三角 BVH 交叉检测）：以 `whale_girl_qban.vrm` 与引擎相同的 local-rotation 分布数学建模，按引擎真实目标公式（运动项 + 待机摆动，hair 幅值 0.10 / tail 0.14）取最坏目标包络并遍历左右发束 x/z 全符号组合（16 个姿态）审计。
  - 审计发现：v3.5.9 原增益（`spinRate×3.0 / hopV×40 / jumpV×12`）下 `spin_mid` hair-skirt 63 对、hair-torso 34 对；2 节发束链对角度非常敏感（一轮中间调参 `spin 0.8/hop 12` 在 150×220 回下载实测 hair.R az 达 0.170，最坏包络下 hair-skirt 17–40 对）。tail 侧按旧尾/裙门禁（`tail3` 对裙 0 命中、间距 ≥0.030 m、裙重叠 ≤1.2× 基线且穿入 ≤基线+5 mm），hair 侧按对裙/躯干/腿新增 0（rest 贴臂 258 对为基线）判定。
  - 调参后：`virtX += spinRate * 0.25f`、`virtY += hopV * 8.0f`、`virtY += jumpV * 3.0f`；`WHALE3D_INERTIA_TRACE=1` 日志扩展为三条链 `tail=(ax,az) hairL=(ax,az) hairR=(ax,az)`。
  - 实测：450×660 转圈 `inertia6_spin_450.log` `virt=(1.9,-0.2)`，`tail` 由 `(0.126,0.079)` 摆到 `(-0.013,-0.010)`，`hairL` 峰值 `-0.106`，`hairR` az 峰值 `0.055`；跳跃 `inertia6_jump_450.log` `virtY=+2.0/-2.4`，`hairL -0.127`、`hairR 0.075`、`tail ax 0.083→0.001`。审计复跑 `actions/action_spring_audit.txt`：hair 对裙/躯干/腿新增均为 0、`tail3` 对裙 0 命中、tail3 最小间距 0.0679–0.0885 m、裙重叠 380–398 对（基线 394，≤472）、裙最大穿入 0.0585–0.0629 m（≤0.0691），`GATE: PASS`（退出码 0）；tail-hair 重叠仅作信息记录（旧门禁不含）。
  - 演示 GIF 重录：`演示/动作演示.gif` 112 帧 / 2,383,178 B（SHA-256 `4E65B0614BEA71AD66AF413BD884A7F8AC4A3AD97791C50195DD7203FE74DF3E`）。
- 继续沿用 `v3.5.9-qban` 的转圈/跳跃惯性滞后、`v3.5.8-qban` 的打盹可辨识度打磨（蓝色加粗 Zzz + 轻摆）、`v3.5.7-qban` 的托盘「打个盹」、`v3.5.6-qban` 的水环/气泡粒子及全部低打扰/轻养成/Toon/`surprised` 逻辑。

## 本版要点

- 全年龄 Q版 3D 鲸鱼女仆，默认窗口 150×220；模型 35,488 三角 / 28 关节 / 408 morph targets。
- 默认 Toon + 1px 描边；低打扰规则（输入区让位、全屏自动隐藏、托盘免打扰开关）；轻养成与托盘菜单。
- `whale_girl_qban.wgm` SHA-256：`B8D0FB5E148B837D21B648310ACE080C9EBF6EF420C857BA059C9136D51FED5D`
- `whale3d.exe` SHA-256：`9251A3A92A6792686DDE0A49364B5480D211CDDFE6653A731F931B386CAF06B9`（3,759,163 字节，链接 `wg3d.dll` `60162C51...` 未变）
- 尾/裙逐三角碰撞门禁：`GATE: PASS`；动作惯性包络审计：`GATE: PASS`（模型未变；细节见 `Q版说明.md`）。

## 已知限制

- 未签名，SmartScreen 会提示未知发布者。
- 解压/安装路径请使用纯英文或数字；中文路径下 2D 卡面层清单可能加载失败（核心 3D 与启动问好不受影响）。
- 小尺寸下 `surprised` 仍偏细腻：150×220 可区分但不如 450×660 明显；未加汗滴/漫画冲击符号，后续如需更强可再评估。
- 「打个盹」是站姿闭眼 + 慢呼吸 + 轻摆 + Zzz 的表现层状态，没有坐下/躺下姿态；150×220 下闭眼线条本身仍细，但蓝色 Zzz 与轻摆已能清晰表达在打盹。
- 转圈/跳跃的惯性只覆盖引擎现成的 3 条弹簧链（尾巴与左右发束），**裙体本身没有独立弹簧骨**；惯性由虚拟位移折算，不是真实物理角速度积分；水环/气泡为应用层 2D billboard 粒子。
- 尚无坐下/躺下等其它主动作。
- 许可：Q版应用层为 PolyForm Noncommercial 1.0.0（source-available，非 OSI 开源）；3D 引擎 `wg3d.dll` 为私有专有组件；角色与美术资产仅限个人非商业使用。历史 `main` 分支为 MIT 归档，不适用于本 Q版包。