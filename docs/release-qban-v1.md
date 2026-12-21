# 鲸鱼娘 Q版 3D 桌宠 v1（`v3.5.3-qban` · Pre-release）

> 全年龄 Q版 3D 鲸鱼女仆；Pre-release 测试版，**未签名**。本版在 `v3.5.2-qban` 基础上新增托盘「转个圈」原地 360° 旋转主动作，并重新录制包含该动作的演示 GIF；`v3.5.0-qban` / `v3.5.1-qban` / `v3.5.2-qban` 原资产保留作历史版本。

## 下载与校验

- 文件：`WhaleGirlQBan_v1.zip`（8,308,122 字节，约 8.31 MB，13 个条目）
- SHA-256：`761eb22d832f9d87f2e5938be94d9c1ab20229d4d490d8cb9bdea5b5bb8cbe6a`
- 校验（Windows PowerShell）：

```powershell
Get-FileHash .\WhaleGirlQBan_v1.zip -Algorithm SHA256
# 输出应为 761EB22D832F9D87F2E5938BE94D9C1AB20229D4D490D8CB9BDEA5B5BB8CBE6A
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

## 相对 `v3.5.2-qban` 的变化

- **新增托盘「转个圈」原地 360° 旋转主动作**：
  - 菜单在「打个招呼」后新增「转个圈」（`ID_TRAY_SPIN=1023`）；点击后约 1.15 秒 `smoothstep` 平滑旋转一周，结束时无残留姿态；日志 `Spin: requested from the tray` / `Spin: start duration=1.15s nodes=30 self_path=1` / `Spin: done elapsed=1.15s`。
  - 工程实现：QBan 走引擎程序化 `animator=self` 路径，`Model::setNodeRotation` 在该路径会被 `updateSelf()` 提前返回绕过（实测 `ok=1` 但画面不转）；因此改在壳的绘制循环中对节点世界矩阵左乘绕竖直 Y 轴四元数。命中掩码由同一 GL 渲染回读，自动同步旋转，旋转后可正常点击/拖拽。
  - 显式托盘触发在免打扰（DND）下也允许，不自动触发；旋转期间纳入 `busy`，不与其它主动作叠加。
  - 真实托盘鼠标路径实测：真实右键桌宠弹出 `#32768` 菜单 13 项 → 第 6 项「转个圈」→ 真实左键点击 → 日志完整 `Spin: requested/start/done`，抓帧可见正面→侧面→背面→侧面→正面；`_release_e2e.py` 8 场景回归 `exit=0`。
- **演示素材同步**：`演示/动作演示.gif` 重新录制为 76 帧 / 330×480 / 1,552,227 B（SHA-256 `CD72C047CF198005330B87681F48C373B11804C02743603F0558126AB2A72593`），在待机→摸头挥手→happy→surprised 之后追加「转个圈」360° 旋转片段；其余演示素材不变。
- 本版沿用 `v3.5.2-qban` 的 `surprised` 表情强度打磨（`EyeWide` 1.30/1.08、`BrowOuterUp` +0.055、惊讶专用大 O 形嘴；未改 `JawOpen` 等说话/其它情绪路径）。

## 本版要点

- 全年龄 Q版 3D 鲸鱼女仆，默认窗口 150×220；模型 35,488 三角 / 28 关节 / 408 morph targets。
- 默认 Toon + 1px 描边；低打扰规则（输入区让位、全屏自动隐藏、托盘免打扰开关）；轻养成与托盘菜单。
- `whale_girl_qban.wgm` SHA-256：`B8D0FB5E148B837D21B648310ACE080C9EBF6EF420C857BA059C9136D51FED5D`
- `whale3d.exe` SHA-256：`936DC997117801B295DEA8C76B10ECD5AFA4FEFCF214B3F5EE34551559960ABA`（3,744,672 字节，链接 `wg3d.dll` `60162C51...` 未变）
- 尾/裙逐三角碰撞门禁：`GATE: PASS`（细节见 `Q版说明.md`）。

## 已知限制

- 未签名，SmartScreen 会提示未知发布者。
- 解压/安装路径请使用纯英文或数字；中文路径下 2D 卡面层清单可能加载失败（核心 3D 与启动问好不受影响）。
- 小尺寸下 `surprised` 仍偏细腻：150×220 可区分但不如 450×660 明显；未加汗滴/漫画冲击符号，后续如需更强可再评估。
- 「转个圈」当前为整模型绕竖直 Y 轴的干转，没有裙摆/尾巴惯性滞后、起跳挤压或小跳；观感干净但偏机械，后续表现打磨可再增强，不影响现有接口。
- 尚无独立跳跃、坐下/睡觉等其它新增主动作。
- 许可：Q版应用层为 PolyForm Noncommercial 1.0.0（source-available，非 OSI 开源）；3D 引擎 `wg3d.dll` 为私有专有组件；角色与美术资产仅限个人非商业使用。历史 `main` 分支为 MIT 归档，不适用于本 Q版包。