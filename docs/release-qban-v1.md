# 鲸鱼娘 Q版 3D 桌宠 v1（`v3.5.7-qban` · Pre-release）

> 全年龄 Q版 3D 鲸鱼女仆；Pre-release 测试版，**未签名**。本版在 `v3.5.6-qban` 基础上新增托盘「打个盹」轻量休息状态（闭眼、慢呼吸、头顶 Zzz 气泡，20 秒自动醒，鼠标/托盘/主动作可提前唤醒）；`v3.5.0-qban` ~ `v3.5.6-qban` 原资产保留作历史版本。

## 下载与校验

- 文件：`WhaleGirlQBan_v1.zip`（9,078,227 字节，约 9.08 MB，13 个条目）
- SHA-256：`b3a8be4784727ad1291a686894d23750af0fb35ba4a6502eec08e774b145cc0b`
- 校验（Windows PowerShell）：

```powershell
Get-FileHash .\WhaleGirlQBan_v1.zip -Algorithm SHA256
# 输出应为 B3A8BE4784727AD1291A686894D23750AF0FB35BA4A6502EEC08E774B145CC0B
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

## 相对 `v3.5.6-qban` 的变化

- **新增托盘「打个盹」休息状态**（改 Q版壳 `shell_ui.cpp/shell_ui.h/fx.h/main.cpp`，未改模型与 `wg3d.dll`）：
  - 新增 `ID_TRAY_NAP = 1025`，托盘菜单在「蹦一下」后新增第 9 项：未休息显示「打个盹」，休息中显示带勾「叫醒她」；`setNapFlags` 同步请求与状态。
  - 进入时保存原表情并闭眼（`applyFaceModeWithBlinkHold(&model, "blink")`）；绘制期叠加 3.2 s 周期慢呼吸（`sx=1-0.008·sin`、`sy=1+0.015·sin`）；每 `1.25 s` 在头顶生成一枚程序化「Z」粒子（`FxSystem::Zzz`，淡青蓝、`size=0.09`、`life=1.35 s`）。
  - 默认持续 20 s（`WHALE3D_NAP_SECONDS` 可覆盖，测试用 3.2 s）；唤醒路径：鼠标点击角色/头部（`Nap: off reason=click`）、拖拽（`reason=press`）、托盘「叫醒她」（`reason=tray`）、计时到点（`reason=timer`）、显式「转个圈」/「蹦一下」/照顾动作（`reason=spin/jump/care`，先醒再执行）。
  - 旋转/跳跃/照顾期间请求打盹会被拒：`Nap: ignored (busy)`；打盹期间暂停漫步与自主微行为，结束后恢复原表情。
  - 实测：450×660 自动醒日志 `Nap: on duration=3.2s face=blink` → 粒子 `0→1→2→0` → `Nap: off reason=timer elapsed=3.2s`；150×220 真实鼠标点击头部 `pick: joint=Head(proximity)` + `Nap: off reason=click elapsed=1.5s`；真实托盘菜单 15 项第 9 项「打个盹」→ 再次打开变为「叫醒她」→ 点击 `Nap: off reason=tray`；打盹中触发旋转/跳跃分别得到 `reason=spin`/`reason=jump` 并正常完成动作。
  - 330×480 演示 GIF 重录：`演示/动作演示.gif` 为 112 帧 / 2,327,908 B（SHA-256 `13C54B516F0F5C6057A583BE45516A41D6B220CA451978B841E34B10F2A81222`），打盹段 94–107、醒后 108–111；其余演示素材不变。
- 继续沿用 `v3.5.6-qban` 的水环/气泡粒子、`v3.5.5-qban` 的「蹦一下」与 `v3.5.4-qban` 的「转个圈」打磨，以及全部低打扰/轻养成/Toon/`surprised` 逻辑。

## 本版要点

- 全年龄 Q版 3D 鲸鱼女仆，默认窗口 150×220；模型 35,488 三角 / 28 关节 / 408 morph targets。
- 默认 Toon + 1px 描边；低打扰规则（输入区让位、全屏自动隐藏、托盘免打扰开关）；轻养成与托盘菜单。
- `whale_girl_qban.wgm` SHA-256：`B8D0FB5E148B837D21B648310ACE080C9EBF6EF420C857BA059C9136D51FED5D`
- `whale3d.exe` SHA-256：`D21D456C776CBC21608C231659C316A475A1F805BA1950B8936807069D3886A1`（3,754,724 字节，链接 `wg3d.dll` `60162C51...` 未变）
- 尾/裙逐三角碰撞门禁：`GATE: PASS`（模型未变；细节见 `Q版说明.md`）。

## 已知限制

- 未签名，SmartScreen 会提示未知发布者。
- 解压/安装路径请使用纯英文或数字；中文路径下 2D 卡面层清单可能加载失败（核心 3D 与启动问好不受影响）。
- 小尺寸下 `surprised` 仍偏细腻：150×220 可区分但不如 450×660 明显；未加汗滴/漫画冲击符号，后续如需更强可再评估。
- 「打个盹」是站姿闭眼 + 慢呼吸 + Zzz 的表现层状态，没有坐下/躺下姿态；450×660 下闭眼线条清晰，150×220 下闭眼幅度较细、主要靠 Zzz 与慢呼吸辨识；水环/气泡为应用层 2D billboard 粒子，不是弹簧骨或布料物理；仍无裙摆/尾巴惯性滞后。
- 尚无坐下/躺下等其它主动作。
- 许可：Q版应用层为 PolyForm Noncommercial 1.0.0（source-available，非 OSI 开源）；3D 引擎 `wg3d.dll` 为私有专有组件；角色与美术资产仅限个人非商业使用。历史 `main` 分支为 MIT 归档，不适用于本 Q版包。