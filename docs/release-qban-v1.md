# 鲸鱼娘 Q版 3D 桌宠 v1（`v3.5.9-qban` · Pre-release）

> 全年龄 Q版 3D 鲸鱼女仆；Pre-release 测试版，**未签名**。本版在 `v3.5.8-qban` 基础上给「转个圈」「蹦一下」补上头发与尾巴的惯性滞后：复用引擎 `Model::setMotionInput` 接口，把旋转角速度与跳跃竖直速度折算为虚拟位移，驱动引擎现有的三条 spring 链（尾巴、左右发束）；`v3.5.0-qban` ~ `v3.5.8-qban` 原资产保留作历史版本。

## 下载与校验

- 文件：`WhaleGirlQBan_v1.zip`（9,118,148 字节，约 9.12 MB，13 个条目）
- SHA-256：`e42be29a1caa1c040d494077cb2972a8cda1bc448027baf316d8984418dbe210`
- 校验（Windows PowerShell）：

```powershell
Get-FileHash .\WhaleGirlQBan_v1.zip -Algorithm SHA256
# 输出应为 E42BE29A1CAA1C040D494077CB2972A8CDA1BC448027BAF316D8984418DBE210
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

## 相对 `v3.5.8-qban` 的变化

- **转圈/跳跃的头发与尾巴惯性滞后**（只改 Q版壳 `main.cpp`，未改 `wg3d.dll`、未改模型、未改唤醒/互斥/低打扰/轻养成逻辑）：
  - 复用 `Model::setMotionInput(dx, dy)`：引擎把输入折算为三条 spring 链（`tail` / `hair.L` / `hair.R`）的目标角与拖拽倾身；Q版模型日志为 `Springs mapped: 3/3 chains`。
  - 转圈期间 `virtX = spinRate·3.0 + 窗口位移`、`virtY = hopV·40.0 + 窗口位移`（`spinRate=2π·6u(1−u)/T` 为平滑旋转角速度，`hopV` 为小跳速度）；跳跃期间 `virtY = jumpV·12.0`（腾空竖直速度）。非动作状态与原来的窗口位移完全一致。新增 `WHALE3D_INERTIA_TRACE=1` 日志。
  - 实测：450×660 干净转圈 `inertia_spin_450.log`：静止 `spring[0] tail angleX=0.0000 angleZ=0.0027` → 转圈中 `Inertia: rate=6.56 spring0=(-0.084,0.257)`，采样 `tail angleZ=0.2896`、`hair.L angleZ=0.2496`、`hair.R angleZ=0.3156`（接近目标上限 ±0.32 rad）；干净跳跃 `inertia_jump_450.log`：起跳 `virtY=+7.9`、下落 `virtY=-8.9`，落地 `tail angleX=-0.1306 angleZ=-0.0958`（静止基线 0.0009）；联系表可见发梢/尾巴甩起后回落。
  - 回归：`_test_action_busy.py` 蹦一下期间请求转圈 → `Spin: ignored (busy)`、跳跃正常完成；`_release_e2e.py` 8 场景 `exit=0`。
  - 演示 GIF 重录：`演示/动作演示.gif` 112 帧 / 2,363,008 B（SHA-256 `9C4A4292BE6A924F17054576380219DBBEE768947239152E3B1F8DD51BAA6FE6`），关键帧 `actions/qban_inertia_contact.png`。
- 继续沿用 `v3.5.8-qban` 的打盹可辨识度打磨（蓝色加粗 Zzz + 轻摆）、`v3.5.7-qban` 的托盘「打个盹」、`v3.5.6-qban` 的水环/气泡粒子及全部低打扰/轻养成/Toon/`surprised` 逻辑。

## 本版要点

- 全年龄 Q版 3D 鲸鱼女仆，默认窗口 150×220；模型 35,488 三角 / 28 关节 / 408 morph targets。
- 默认 Toon + 1px 描边；低打扰规则（输入区让位、全屏自动隐藏、托盘免打扰开关）；轻养成与托盘菜单。
- `whale_girl_qban.wgm` SHA-256：`B8D0FB5E148B837D21B648310ACE080C9EBF6EF420C857BA059C9136D51FED5D`
- `whale3d.exe` SHA-256：`6A8DD645325EC8468C2B0FB19DC09EBFB88A7D57458D8BBA7DF87627BBCC4AB1`（3,759,163 字节，链接 `wg3d.dll` `60162C51...` 未变）
- 尾/裙逐三角碰撞门禁：`GATE: PASS`（模型未变；细节见 `Q版说明.md`）。

## 已知限制

- 未签名，SmartScreen 会提示未知发布者。
- 解压/安装路径请使用纯英文或数字；中文路径下 2D 卡面层清单可能加载失败（核心 3D 与启动问好不受影响）。
- 小尺寸下 `surprised` 仍偏细腻：150×220 可区分但不如 450×660 明显；未加汗滴/漫画冲击符号，后续如需更强可再评估。
- 「打个盹」是站姿闭眼 + 慢呼吸 + 轻摆 + Zzz 的表现层状态，没有坐下/躺下姿态；150×220 下闭眼线条本身仍细，但蓝色 Zzz 与轻摆已能清晰表达在打盹。
- 转圈/跳跃的惯性只覆盖引擎现成的 3 条弹簧链（尾巴与左右发束），**裙体本身没有独立弹簧骨**；惯性由虚拟位移折算，不是真实物理角速度积分；水环/气泡为应用层 2D billboard 粒子。
- 尚无坐下/躺下等其它主动作。
- 许可：Q版应用层为 PolyForm Noncommercial 1.0.0（source-available，非 OSI 开源）；3D 引擎 `wg3d.dll` 为私有专有组件；角色与美术资产仅限个人非商业使用。历史 `main` 分支为 MIT 归档，不适用于本 Q版包。