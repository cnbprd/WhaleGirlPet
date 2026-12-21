# 鲸鱼娘 Q版 3D 桌宠 v1（`v3.5.12-qban` · Pre-release）

> 全年龄 Q版 3D 鲸鱼女仆；Pre-release 测试版，**未签名**。本版给引擎补上 selfSkel 关节旋转 override 最小接口，并把「打个盹」升级为坐姿（双腿折叠 + 整体下移贴地）；`v3.5.0-qban` ~ `v3.5.11-qban` 原资产保留作历史版本。

## 下载与校验

- 文件：`WhaleGirlQBan_v1.zip`（8,874,685 字节，约 8.87 MB，13 个条目）
- SHA-256：`5ada567a7713bf4de0cba1c1a8a8e65e1587befa4848a0daebc6e558ac24c0f4`
- 校验（Windows PowerShell）：

```powershell
Get-FileHash .\WhaleGirlQBan_v1.zip -Algorithm SHA256
# 输出应为 5ADA567A7713BF4DE0CBA1C1A8A8E65E1587BEFA4848A0DAEBC6E558AC24C0F4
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
- `3d/whale3d.exe`、`SDL3.dll`、`wg3d.dll`（0.168.0）、`assets/models/whale_girl_qban.wgm`
- `assets/2d_bridge/atlas.png`、`manifest.json`
- `Q版说明.md`
- `演示/总览海报.png`、`启动问好.gif`、`动作演示.gif`、`尺寸对照.png`

## 相对 `v3.5.11-qban` 的变化

- **引擎 selfSkel 姿态 hook 最小闭环（`wg3d.dll` 0.168.0，基于当前 0.168.0 源码工作区重编）**：
  - `include/wg3d/model.h` / `src/model.cpp` / `src/model_impl.h` 新增 `Model::setSelfJointRotation(name,x,y,z,w)`、`clearSelfJointRotation(name)`、`clearSelfJointRotations()`；在 `selfLocals` 动画采样后、`applyPoseOffsetsSelfSkel` 前对命中的 selfSkel 关节左乘局部四元数。
  - 解决上一轮证实的阻塞：`Model::setNodeRotation` 只作用于 `m.nodes`，对 Q版自绑定 wgm 的 `selfSkel` 关节零效果；新接口实测 `applied=4/4`。
  - `wg3d.dll`：4,065,506 B / SHA-256 `D92CD31B8CFCC0E1EA0CE9A9544332637497EA27C3AEE0C9AA7C016A0B3EA4A6`。
- **坐姿打盹（壳 `hosts/win-shell/main.cpp`）**：
  - 打盹开始：`leftUpperLeg/rightUpperLeg` 绕局部 X 轴 `+1.45 rad`、`leftLowerLeg/rightLowerLeg` 绕局部 X 轴 `-1.45 rad`，绘制矩阵下移 `0.160`；结束/点击/唤醒时 `clearSelfJointRotations()` 恢复站姿。
  - 日志：`NapPose: self joint axis=x angle=1.45 lowerMul=-1.00 mirror=0.00 applied=4/4`、`NapPose: dropY=0.160`、`NapPose: self joint overrides cleared`。
  - 实测：450×660 `nap_sit_release_sheet.png`（f00 站姿 / f01–f06 坐姿闭眼呼吸+Zzz / f07+after 站姿恢复）；底边基线 `612` vs 坐姿 `614` 贴地，头顶 `216 → 260`；150×220 `nap_sj_150_sheet.png` 可辨。
  - 演示 GIF 重录：`演示/动作演示.gif` 112 帧 / 2,317,981 B（SHA-256 `BC9E3507AE96F3C5B9F16F991E01CBD4993C98F69D133D17C5F469CDDE55ADC8`），打盹段已为坐姿。
- 继续沿用 `v3.5.11-qban` 的 `surprised` 壳层 startle 冲量、`v3.5.10-qban` 的动作惯性幅值收敛（`audit_action_springs.py` `GATE: PASS`）、`v3.5.9-qban` 惯性滞后、`v3.5.8-qban` 打盹 Zzz 打磨及全部低打扰/轻养成/Toon 逻辑。

## 本版要点

- 全年龄 Q版 3D 鲸鱼女仆，默认窗口 150×220；模型 35,488 三角 / 28 关节 / 408 morph targets。
- 默认 Toon + 1px 描边；低打扰规则（输入区让位、全屏自动隐藏、托盘免打扰开关）；轻养成与托盘菜单。
- `whale_girl_qban.wgm` SHA-256：`B8D0FB5E148B837D21B648310ACE080C9EBF6EF420C857BA059C9136D51FED5D`
- `whale3d.exe` SHA-256：`81C4EF6AE3CB376AB3D32272C3631FADF61FE54BBBAF0353A651FC821CEFA025`（3,761,859 字节，链接 `wg3d.dll` `D92CD31B...`）
- `wg3d.dll` SHA-256：`D92CD31B8CFCC0E1EA0CE9A9544332637497EA27C3AEE0C9AA7C016A0B3EA4A6`（4,065,506 字节，0.168.0）
- 尾/裙逐三角碰撞门禁：`GATE: PASS`；动作惯性包络审计：`GATE: PASS`（模型未变；细节见 `Q版说明.md`）。

## 已知限制

- 未签名，SmartScreen 会提示未知发布者。
- 解压/安装路径请使用纯英文或数字；中文路径下 2D 卡面层清单可能加载失败（核心 3D 与启动问好不受影响）。
- 小尺寸下 `surprised` 仍偏细腻：150×220 可区分但不如 450×660 明显；未加汗滴/漫画冲击符号，后续如需更强可再评估。
- 坐姿打盹是局部关节静态姿态 + 壳层下移，不是动画 clip：没有站→坐插值、唤醒瞬间回站姿；手臂未另调（自然垂在身侧）；尾巴/头发仍由引擎弹簧接管。
- 转圈/跳跃的惯性只覆盖引擎现成的 3 条弹簧链（尾巴与左右发束），**裙体本身没有独立弹簧骨**；惯性由虚拟位移折算，不是真实物理角速度积分；水环/气泡为应用层 2D billboard 粒子。
- 尚无躺下主动作。
- 许可：Q版应用层为 PolyForm Noncommercial 1.0.0（source-available，非 OSI 开源）；3D 引擎 `wg3d.dll` 为私有专有组件；角色与美术资产仅限个人非商业使用。历史 `main` 分支为 MIT 归档，不适用于本 Q版包。