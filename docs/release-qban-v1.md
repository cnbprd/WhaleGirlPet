# 鲸鱼娘 Q版 3D 桌宠 v1（`v3.5.5-qban` · Pre-release）

> 全年龄 Q版 3D 鲸鱼女仆；Pre-release 测试版，**未签名**。本版在 `v3.5.4-qban` 基础上新增托盘独立主动作「蹦一下」（原地小跳：下蹲 / 腾空 / 落地缓冲），并补齐真实鼠标、DND 与主动作互斥实测；`v3.5.0-qban` ~ `v3.5.4-qban` 原资产保留作历史版本。

## 下载与校验

- 文件：`WhaleGirlQBan_v1.zip`（8,614,247 字节，约 8.61 MB，13 个条目）
- SHA-256：`060e326d53589e1239fac0951cbe8727be05085c93939ff5eee7ef4a5e8a2162`
- 校验（Windows PowerShell）：

```powershell
Get-FileHash .\WhaleGirlQBan_v1.zip -Algorithm SHA256
# 输出应为 060E326D53589E1239FAC0951CBE8727BE05085C93939FF5EEE7EF4A5E8A2162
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

## 相对 `v3.5.4-qban` 的变化

- **新增托盘独立主动作「蹦一下」**（改 Q版壳 `main.cpp`、`shell_ui.cpp`、`shell_ui.h`，未改模型与 `wg3d.dll`）：
  - 新增 `ID_TRAY_JUMP = 1024`、`setJumpFlag`、`trayJump` 与 `jumpStart/jumpHopY/jumpScaleX/jumpScaleY`，`kJumpDuration = 0.78 s`；托盘菜单在「转个圈」后追加「蹦一下」（共 14 项，第 7 项即「蹦一下」）。
  - 时间轴：0–18% 与 82–100% 走 `sin(π·t)` 下蹲/落地挤压（峰值 `sx=1.080 / sy=0.900`）；18–82% 腾空与轻微拉伸（峰值 `hop=0.150 m / sx=0.965 / sy=1.060`）；结束全部归零，无残影。
  - 绘制期与旋转共用矩阵族：`T(0, spinHopY+jumpHopY, 0)·S(spinScaleX·jumpScaleX, spinScaleY·jumpScaleY, …)·Ry(spinYaw)` 左乘节点世界矩阵；命中掩码与 `lastModel/lastViewProj` 同源，跳跃中点击跟随新姿态。
  - 实测 trace：`u=0.51 hop=0.150 sx=0.965 sy=1.060` → `Jump: done elapsed=0.80s`；450×660 干净背景逐帧包围盒基线 `top=217 / bottom=611`，腾空峰值帧 `top=161 / bottom=565`（上移约 49–56 px），落地缓冲帧 `h=352 / w=290`，随后回稳无残影。
  - 真实鼠标托盘：14 项菜单第 7 项「蹦一下」点击后日志 `Jump: requested/start/done`；DND 下真实鼠标路径再次验证 `LowDisturb: dnd on` → `Jump: requested/start/done` → `dnd off`。
  - 双向忙保护：旋转中请求跳跃 → `Jump: ignored (busy)`；跳跃中请求旋转 → `Spin: ignored (busy)`；各自动作完成后正常结束。
  - 330×480 演示 GIF 重录：`演示/动作演示.gif` 为 91 帧 / 1,858,840 B（SHA-256 `A4F07EE064AE145BB3FC68DC4801A157D71BD1CE0BCF50FAE470D544186B12D2`），旋转段 56–74、跳跃段 76–90；其余演示素材不变。
- 继续沿用 `v3.5.4-qban` 的「转个圈」下蹲/小跳/缓冲、`v3.5.2-qban` 的 `surprised` 强度打磨与全部低打扰/轻养成/Toon 逻辑。

## 本版要点

- 全年龄 Q版 3D 鲸鱼女仆，默认窗口 150×220；模型 35,488 三角 / 28 关节 / 408 morph targets。
- 默认 Toon + 1px 描边；低打扰规则（输入区让位、全屏自动隐藏、托盘免打扰开关）；轻养成与托盘菜单。
- `whale_girl_qban.wgm` SHA-256：`B8D0FB5E148B837D21B648310ACE080C9EBF6EF420C857BA059C9136D51FED5D`
- `whale3d.exe` SHA-256：`8C545A16115E570ED3B91AB90CD70BD874EC8C03B1F4F6598FC4A4D9B944EC9A`（3,749,108 字节，链接 `wg3d.dll` `60162C51...` 未变）
- 尾/裙逐三角碰撞门禁：`GATE: PASS`（模型未变；细节见 `Q版说明.md`）。

## 已知限制

- 未签名，SmartScreen 会提示未知发布者。
- 解压/安装路径请使用纯英文或数字；中文路径下 2D 卡面层清单可能加载失败（核心 3D 与启动问好不受影响）。
- 小尺寸下 `surprised` 仍偏细腻：150×220 可区分但不如 450×660 明显；未加汗滴/漫画冲击符号，后续如需更强可再评估。
- 「转个圈」已带起跳前下蹲、腾空小跳与落地挤压缓冲，「蹦一下」为独立原地跳；仍无裙摆/尾巴惯性滞后或旋转/跳跃风粒子（绘制期整体变换不会驱动引擎弹簧骨）；后续如需更夸张演出可再增强。
- 尚无坐下/睡觉等其它新增主动作。
- 许可：Q版应用层为 PolyForm Noncommercial 1.0.0（source-available，非 OSI 开源）；3D 引擎 `wg3d.dll` 为私有专有组件；角色与美术资产仅限个人非商业使用。历史 `main` 分支为 MIT 归档，不适用于本 Q版包。