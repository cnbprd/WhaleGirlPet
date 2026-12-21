# 鲸鱼娘 Q版 3D 桌宠 v1（`v3.5.6-qban` · Pre-release）

> 全年龄 Q版 3D 鲸鱼女仆；Pre-release 测试版，**未签名**。本版在 `v3.5.5-qban` 基础上给「转个圈」与「蹦一下」补上轻量水环/气泡粒子反馈（旋转水环、起跳光点、落地水花），并刷新演示 GIF 与回下载验收；`v3.5.0-qban` ~ `v3.5.5-qban` 原资产保留作历史版本。

## 下载与校验

- 文件：`WhaleGirlQBan_v1.zip`（8,736,573 字节，约 8.74 MB，13 个条目）
- SHA-256：`e486096cb819b9ffddc06f0fccf9bb373386888f28341cc33ff6387fba179c4c`
- 校验（Windows PowerShell）：

```powershell
Get-FileHash .\WhaleGirlQBan_v1.zip -Algorithm SHA256
# 输出应为 E486096CB819B9FFDDC06F0FCCF9BB373386888F28341CC33FF6387FBA179C4C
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

## 相对 `v3.5.5-qban` 的变化

- **主动作水环 / 气泡粒子反馈**（改 Q版壳 `fx.h`、`main.cpp`，未改模型与 `wg3d.dll`）：
  - `FxSystem` 新增 `spawnSwirl(cx, cy, cz, radius, count, dirSign, kind)`：在脚边环形布置粒子并给切向初速；`Ring` 为蓝色水环，`Circle` 为淡黄色光点。
  - 「转个圈」：启动喷 6 枚 `Ring`（`y=0.06, r=0.28`）+ 4 枚 `Ring`（`y=0.32, r=0.24`）；旋转期间每 `0.11 s` 追加 2 枚 `Ring`，按 `y=0.06/0.17/0.28` 三档高度循环；动作结束自然消散并清零累加器。
  - 「蹦一下」：起跳瞬间脚边喷 4 枚 `Circle`；`u>=0.82` 落地阶段喷 6 枚 `Ring`（`y=0.06, r=0.17`）+ 3 枚 `Circle`（`y=0.18, r=0.13`），日志 `Jump: landing fx=on`；结束无残留。
  - 粒子沿用 `FxSystem` 现有 2D billboard 通道，在模型 pass 与命中掩码回读之后绘制，不参与 picking；`screenRects` 会把粒子范围并入窗口 cutout。
  - 实测粒子数（`WHALE3D_FX_TRACE=1`）：旋转待机 `0` → 旋转中 `12 → 17 → 11` → 结束 `0`；跳跃待机 `0` → 起跳 `4` → 落地 `9` → 结束 `0`。
  - 150×220 真实鼠标复测：`tray_spin_fx2`、`tray_jump_fx2` 均走 14 项真实托盘菜单并完成动作；小窗下粒子为细小水环/光点，可辨识但较克制。
  - 330×480 演示 GIF 重录：`演示/动作演示.gif` 为 94 帧 / 1,979,309 B（SHA-256 `60E19EC85AECED6232B00AD8C7F54E57DCB21139E077B1CB2ABF6AC5795744BC`），旋转段与跳跃段均含粒子；其余演示素材不变。
- 继续沿用 `v3.5.5-qban` 的「蹦一下」独立小跳与 `v3.5.4-qban` 的「转个圈」下蹲/小跳/缓冲，以及全部低打扰/轻养成/Toon/`surprised` 打磨逻辑。

## 本版要点

- 全年龄 Q版 3D 鲸鱼女仆，默认窗口 150×220；模型 35,488 三角 / 28 关节 / 408 morph targets。
- 默认 Toon + 1px 描边；低打扰规则（输入区让位、全屏自动隐藏、托盘免打扰开关）；轻养成与托盘菜单。
- `whale_girl_qban.wgm` SHA-256：`B8D0FB5E148B837D21B648310ACE080C9EBF6EF420C857BA059C9136D51FED5D`
- `whale3d.exe` SHA-256：`F90046E68D9A18CF1BDA9AA5C3A4BFFAA08E03CC259D10DE83B976084E7286DC`（3,751,964 字节，链接 `wg3d.dll` `60162C51...` 未变）
- 尾/裙逐三角碰撞门禁：`GATE: PASS`（模型未变；细节见 `Q版说明.md`）。

## 已知限制

- 未签名，SmartScreen 会提示未知发布者。
- 解压/安装路径请使用纯英文或数字；中文路径下 2D 卡面层清单可能加载失败（核心 3D 与启动问好不受影响）。
- 小尺寸下 `surprised` 仍偏细腻：150×220 可区分但不如 450×660 明显；未加汗滴/漫画冲击符号，后续如需更强可再评估。
- 水环/气泡为应用层 2D billboard 粒子，不是弹簧骨或布料物理；仍无裙摆/尾巴惯性滞后；150×220 下水环/光点较克制。
- 尚无坐下/睡觉等其它新增主动作。
- 许可：Q版应用层为 PolyForm Noncommercial 1.0.0（source-available，非 OSI 开源）；3D 引擎 `wg3d.dll` 为私有专有组件；角色与美术资产仅限个人非商业使用。历史 `main` 分支为 MIT 归档，不适用于本 Q版包。