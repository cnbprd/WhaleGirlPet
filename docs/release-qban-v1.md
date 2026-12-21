# 鲸鱼娘 Q版 3D 桌宠 v1（`v3.5.4-qban` · Pre-release）

> 全年龄 Q版 3D 鲸鱼女仆；Pre-release 测试版，**未签名**。本版在 `v3.5.3-qban` 基础上打磨托盘「转个圈」表现：加入起跳前下蹲、腾空小跳与落地挤压缓冲，并补齐 DND 下旋转、旋转中点击的真实鼠标实测；`v3.5.0-qban` / `v3.5.1-qban` / `v3.5.2-qban` / `v3.5.3-qban` 原资产保留作历史版本。

## 下载与校验

- 文件：`WhaleGirlQBan_v1.zip`（8,326,037 字节，约 8.33 MB，13 个条目）
- SHA-256：`315b195bdce5f4c8d352bda85f77c4704b92a8e95de4385e57e4c735d91f144a`
- 校验（Windows PowerShell）：

```powershell
Get-FileHash .\WhaleGirlQBan_v1.zip -Algorithm SHA256
# 输出应为 315B195BDCE5F4C8D352BDA85F77C4704B92A8E95DE4385E57E4C735D91F144A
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

## 相对 `v3.5.3-qban` 的变化

- **「转个圈」表现打磨（只改 Q版壳 `main.cpp` 的旋转时间轴）**：
  - 时长 `1.15 → 1.25 s`；新增 `spinScaleX/spinScaleY/spinHopY` 三个绘制期变换量，按 `T(0,hop,0)·S(sx,sy,sx)·Ry(yaw)` 左乘节点世界矩阵。
  - 起跳前 0–16% 与落地 84–100% 走 `sin(π·t)` 挤压包络（峰值 `sx=1.055 / sy=0.925`）；腾空 12–88% 走 `sin(π·t)` 抬升与轻微拉伸（峰值 `hop=0.045 m`、`sx=0.975 / sy=1.040`）；结束时全部归零，无残影。
  - 450×660 干净背景逐帧测得：基线包围盒 `top=218 / bottom=612 / h=395 / w=327`；腾空帧 `top=189 / bottom=595`（整体上移约 17–29 px）；落地缓冲帧 `h=374 / w=313` 后回到基线。
  - 命中掩码与 `Model::draw()` 的 `lastModel/lastViewProj` 同源：旋转开始时约 0.28 s 对头部连点 3 次真实左键，日志均命中 `pick: joint=Head(proximity/Head) ... kind=head` 并触发 `Wave: triggered by head pat`、`Care: pat ok`，证明旋转中点击跟随新姿态而不是旧坐标。
  - DND 下真实鼠标实测：右键菜单点「免打扰」→ 日志 `LowDisturb: dnd on`；再次右键点「转个圈」→ `Spin: requested/start/done` 完整执行；测试后再次点击关闭 `dnd off`。显式托盘触发在 DND 下仍可用，不自动触发。
  - 330×480 演示 GIF 重录：`演示/动作演示.gif` 为 76 帧 / 1,568,010 B（SHA-256 `A0FCE44611B85FC589494BB2D7AA8EFA551BB41E60FE2172BB49BE60A8F694E0`），旋转段已含下蹲/小跳；其余演示素材不变。
- 继续沿用 `v3.5.3-qban` 的托盘「转个圈」旋转链路与 `v3.5.2-qban` 的 `surprised` 表情强度打磨。

## 本版要点

- 全年龄 Q版 3D 鲸鱼女仆，默认窗口 150×220；模型 35,488 三角 / 28 关节 / 408 morph targets。
- 默认 Toon + 1px 描边；低打扰规则（输入区让位、全屏自动隐藏、托盘免打扰开关）；轻养成与托盘菜单。
- `whale_girl_qban.wgm` SHA-256：`B8D0FB5E148B837D21B648310ACE080C9EBF6EF420C857BA059C9136D51FED5D`
- `whale3d.exe` SHA-256：`6ECF6E4CF8C0515F78C874CFFB3AF75572E63D27C2960D758C8BB42509ECE234`（3,747,528 字节，链接 `wg3d.dll` `60162C51...` 未变）
- 尾/裙逐三角碰撞门禁：`GATE: PASS`（细节见 `Q版说明.md`）。

## 已知限制

- 未签名，SmartScreen 会提示未知发布者。
- 解压/安装路径请使用纯英文或数字；中文路径下 2D 卡面层清单可能加载失败（核心 3D 与启动问好不受影响）。
- 小尺寸下 `surprised` 仍偏细腻：150×220 可区分但不如 450×660 明显；未加汗滴/漫画冲击符号，后续如需更强可再评估。
- 「转个圈」已带起跳前下蹲、腾空小跳与落地挤压缓冲，但仍无裙摆/尾巴惯性滞后或旋转风粒子（绘制期整体变换不会驱动引擎弹簧骨）；后续如需更夸张演出可再增强。
- 尚无独立跳跃、坐下/睡觉等其它新增主动作。
- 许可：Q版应用层为 PolyForm Noncommercial 1.0.0（source-available，非 OSI 开源）；3D 引擎 `wg3d.dll` 为私有专有组件；角色与美术资产仅限个人非商业使用。历史 `main` 分支为 MIT 归档，不适用于本 Q版包。