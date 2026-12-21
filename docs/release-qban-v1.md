# 鲸鱼娘 Q版 3D 桌宠 v1（`v3.5.8-qban` · Pre-release）

> 全年龄 Q版 3D 鲸鱼女仆；Pre-release 测试版，**未签名**。本版在 `v3.5.7-qban` 基础上打磨「打个盹」在 150×220 下的可辨识度：Zzz 改为加粗饱和蓝、尺寸更大更亮，慢呼吸幅度约加倍并加入轻微左右轻摆；`v3.5.0-qban` ~ `v3.5.7-qban` 原资产保留作历史版本。

## 下载与校验

- 文件：`WhaleGirlQBan_v1.zip`（9,152,643 字节，约 9.15 MB，13 个条目）
- SHA-256：`1ced9809d303ee9bd79cdc86e8b8ddaa487429f8eb827790f0a6fb3a462a2a03`
- 校验（Windows PowerShell）：

```powershell
Get-FileHash .\WhaleGirlQBan_v1.zip -Algorithm SHA256
# 输出应为 1CED9809D303EE9BD79CDC86E8B8DDAA487429F8EB827790F0A6FB3A462A2A03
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

## 相对 `v3.5.7-qban` 的变化

- **「打个盹」150×220 可辨识度打磨**（只改 Q版壳 `fx.h` 与 `main.cpp`，未改模型与 `wg3d.dll`，未改唤醒/互斥/低打扰/轻养成逻辑）：
  - `fx.h`：Z 字形笔画加粗（横/斜笔画半宽 0.11→0.145、斜笔 0.14→0.185），`spawnZ` 尺寸 `0.090→0.125`、寿命 `1.35→1.45 s`，颜色由近白浅青 `(0.78,0.93,1.0)` 改为饱和蓝 `(0.16,0.47,0.95)`，浅色与深色桌面都清晰可见。
  - `main.cpp`：慢呼吸幅度约加倍（`sx=1-0.015·sin`、`sy=1+0.028·sin`，周期 3.2 s 不变）；新增 6.4 s 周期的轻微左右倾斜 `napLean=0.055·sin(...)`（约 ±3.2°，绘制矩阵叠加 Z 轴旋转）；Z 生成间隔 `1.25→1.10 s`，起始高度 `1.50→1.47`。
  - 实测：150×220 干净抓帧 `nap2_150.log` / `nap2_150_sheet.png` 粒子 `0→1→2→1→0`、`Nap: off reason=timer elapsed=4.0s`；相对各自开场睁眼基线的平均像素差（150×220 五帧）：v3.5.7 `6.31 / 6.54 / 8.77 / 6.06 / 5.70` → v3.5.8 `16.13 / 16.90 / 16.39 / 11.41 / 8.27`（约 2 倍）；450×660 同步提升（旧 `5.09–6.49` → 新 `7.95–11.96`）。
  - 真实鼠标复核：点击头部仍为 `pick: joint=Head(proximity)` + `Nap: off reason=click`；尝试拖拽唤醒时同样先触发 `reason=click`，`reason=press` 分支未观测到可达路径（如实保留为代码分支，不再宣称已实测）。
  - 回归：打盹中请求「转个圈」/「蹦一下」分别 `Nap: off reason=spin/jump` 并正常完成；`_release_e2e.py` 8 场景 `exit=0`。
  - 演示 GIF 重录：`演示/动作演示.gif` 112 帧 / 2,399,489 B（SHA-256 `6E3BDF957578F513A4EA6869DC75359EF0B6BE5909C94B8A3CC34F669A717E5D`），关键帧 `actions/qban_nap2_contact.png`。
- 继续沿用 `v3.5.7-qban` 的托盘「打个盹」、`v3.5.6-qban` 的水环/气泡粒子、「转个圈」「蹦一下」及全部低打扰/轻养成/Toon/`surprised` 逻辑。

## 本版要点

- 全年龄 Q版 3D 鲸鱼女仆，默认窗口 150×220；模型 35,488 三角 / 28 关节 / 408 morph targets。
- 默认 Toon + 1px 描边；低打扰规则（输入区让位、全屏自动隐藏、托盘免打扰开关）；轻养成与托盘菜单。
- `whale_girl_qban.wgm` SHA-256：`B8D0FB5E148B837D21B648310ACE080C9EBF6EF420C857BA059C9136D51FED5D`
- `whale3d.exe` SHA-256：`CE9723FAA6EA4DFD0992A7514660763BE64EC3979E198F2CBDD3442E7F4F4CC4`（3,756,772 字节，链接 `wg3d.dll` `60162C51...` 未变）
- 尾/裙逐三角碰撞门禁：`GATE: PASS`（模型未变；细节见 `Q版说明.md`）。

## 已知限制

- 未签名，SmartScreen 会提示未知发布者。
- 解压/安装路径请使用纯英文或数字；中文路径下 2D 卡面层清单可能加载失败（核心 3D 与启动问好不受影响）。
- 小尺寸下 `surprised` 仍偏细腻：150×220 可区分但不如 450×660 明显；未加汗滴/漫画冲击符号，后续如需更强可再评估。
- 「打个盹」是站姿闭眼 + 慢呼吸 + 轻摆 + Zzz 的表现层状态，没有坐下/躺下姿态；150×220 下闭眼线条本身仍细，但蓝色 Zzz 与轻摆已能清晰表达在打盹；水环/气泡为应用层 2D billboard 粒子，不是弹簧骨或布料物理；仍无裙摆/尾巴惯性滞后。
- 尚无坐下/躺下等其它主动作。
- 许可：Q版应用层为 PolyForm Noncommercial 1.0.0（source-available，非 OSI 开源）；3D 引擎 `wg3d.dll` 为私有专有组件；角色与美术资产仅限个人非商业使用。历史 `main` 分支为 MIT 归档，不适用于本 Q版包。