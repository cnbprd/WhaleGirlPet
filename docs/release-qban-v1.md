# 鲸鱼娘 Q版 3D 桌宠 v1（`v3.5.28-qban` · Pre-release）

> 全年龄 Q版 3D 鲸鱼女仆；Pre-release 测试版，**未签名**。本版是「深挖bug」新一轮收口：修复「自动漫步（让她走走）开启时点托盘『转个圈』/『蹦一下』，窗口仍继续横向滑动，原地主动作变成边滑边转跳」的边界缺陷。只改壳 `hosts/win-shell/main.cpp` 一行暂停条件与 `Q版说明.md`，不改模型、不改 `wg3d.dll`、不改 `pet_care.h` 数值与拒绝规则、不改旋转/跳跃曲线、漫步速度/步态参数、低打扰判定/菜单 ID；`v3.5.0-qban` ~ `v3.5.27-qban` 原资产保留作历史版本。

## 下载与校验

- 文件：`WhaleGirlQBan_v1.zip`（9,279,062 字节，约 9.28 MB，12 个文件 + 目录条目）
- SHA-256：`8355013a9c1be56a2da5448503f07858d4ce3acc65c0bff37c569edd56c1d0bf`
- 校验（Windows PowerShell）：

```powershell
Get-FileHash .\WhaleGirlQBan_v1.zip -Algorithm SHA256
# 输出应为 8355013A9C1BE56A2DA5448503F07858D4CE3ACC65C0BFF37C569EDD56C1D0BF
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

## 相对 `v3.5.27-qban` 的变化

- **自动漫步 × 「转个圈 / 蹦一下」边界修复（只改壳 `hosts/win-shell/main.cpp` 一行暂停条件；`wg3d.dll` 与模型未变）**：
  - **缺陷**：v3.5.27 只把空投纳入漫步暂停条件；托盘「转个圈」（1.25 秒原地 360°）与「蹦一下」（0.78 秒原地跳）不在 `paused` 条件里，自动漫步开启时点这两个主动作，窗口会继续按 88 px/s 横向滑走，角色一边转圈/起跳一边平移，步态权重维持 1.0。修复前探针 `_probe_spin_wander.py bug_spin_wander`（`WHALE3D_WANDER=1` + `WHALE3D_WANDER_TRACE=1`，450×660）：点转圈前窗口 `(1407,390)`，转圈段 x 从 `1398 → 1260` 持续左移约 132 px，`Spin: start` 到 `Spin: done` 之间 38 行含 36 行 `wander: x=`、`wander: gait` 0 行；点跳跃前 `(1174,390)`，跳跃段 x 从 `1165 → 1079` 持续左移约 80 px，25 行含 23 行 `wander: x=`；全程无 `wander: paused` 日志。
  - **修复**：`wander.step(...)` 的 `paused` 条件追加 `spinStart >= 0.0f || jumpStart >= 0.0f`（与 v3.5.27 的 `dropIn.active || dropIn.flag.load()` 同一处），主动作整段暂停自动漫步并让步态淡出，结束后自动恢复。不改旋转/跳跃曲线、速度/步态参数。
  - **正反证据**：修复后 `actions/spin_wander_fixed.log`：转圈段窗口 x 采样全程固定 `1424`（0.08–1.61 s），`Spin: start` 到 `Spin: done` 13 行含 `wander: x=` 0 行、`wander: gait` 8 行，结束后 `wander: paused=0 enabled=1` 恢复移动（1.88 s 采样 x=1402）；跳跃段窗口 x 采样全程固定 `1351`（0.08–0.68 s），12 行含 `wander: x=` 0 行、`wander: gait` 8 行，结束后 0.93 s 起继续左移；`wander: paused=1/0` 各出现两次。抓帧 `actions/spin_wander_fixed_sheet.png` 展示转圈→跳跃→恢复行走。
  - **回归**：`_release_e2e.py` 8 场景全部 `exit=0`（`actions/release_e2e_v3528.txt`，`actions_release/summary.json` 更新）；`_probe_drop_wander.py drop_wander_v3528` 仍无坠落段 `wander: x=`、x 全程固定 1335。
  - **成品**：壳 `3,777,623 B / 365A1FEC652DC6EB90B9B1B48024E50D059F93DC6506C5A5467C953703DC9F5A`；`wg3d.dll` 未变 `4,071,156 B / 9563EC14...`；模型未变 `B8D0FB5E...`；演示 GIF 未重录（128 帧 / 7.8 s / `2,699,174 B / 2D0FDF11...`）。
- **说明同步**：`Q版说明.md` 顶部壳 SHA、新增 v3.5.28 小节与已知限制条目；压缩包约 9.28 MB。
- 继续沿用 `v3.5.27-qban` 的空投×漫步暂停、`v3.5.26-qban` 的全屏自动隐藏×托盘可见性修复、`v3.5.25-qban` 的启动问好低打扰取消不补发、`v3.5.24-qban` 的打盹时仅成功照顾动作唤醒、`v3.5.23-qban` 的空投坠落途中拒绝打盹/躺睡与满值文案校准，以及更早的低打扰/轻养成/Toon 逻辑。

## 本版要点

- 全年龄 Q版 3D 鲸鱼女仆，默认窗口 150×220；模型 35,488 三角 / 28 关节 / 408 morph targets。
- 默认 Toon + 1px 描边；低打扰规则（输入区让位、全屏自动隐藏、托盘免打扰开关）；轻养成与托盘菜单。
- 回归：`_release_e2e.py` 8 场景全部 `exit=0`；`_probe_spin_wander.py spin_wander_fixed` 通过；`_probe_drop_wander.py drop_wander_v3528` 通过。
- `whale_girl_qban.wgm` SHA-256：`B8D0FB5E148B837D21B648310ACE080C9EBF6EF420C857BA059C9136D51FED5D`（未变）
- `whale3d.exe` SHA-256：`365A1FEC652DC6EB90B9B1B48024E50D059F93DC6506C5A5467C953703DC9F5A`（3,777,623 字节，本版更新）
- `wg3d.dll` SHA-256：`9563EC140E1843DBB0CBED5E70D6A039593B52970F68496122E216E87D098E0C`（4,071,156 字节，0.168.0，本版未变）
- 尾/裙逐三角碰撞门禁 `GATE: PASS`（模型未变沿用）；动作惯性包络审计按尾链 gain=3.0 沿用 `GATE: PASS`（模型/引擎未变；细节见 `Q版说明.md`）。

## 已知限制

- 未签名，SmartScreen 会提示未知发布者。
- 解压/安装路径请使用纯英文或数字；中文路径下 2D 卡面层清单可能加载失败（核心 3D 与启动问好不受影响）。
- 惊讶未加汗滴/震惊符号/镜头抖动，v3.5.15 加强后的瞪眼 + 抬眉 + O 形张嘴 + 壳层短促 squash/回弹在 150×220 下已明显可辨；`surprised` 强度不再列为主打磨项。
- 坐姿/躺睡打盹是关节姿态 + 壳层变换而非动画 clip；v3.5.25 起 4 秒触发点遇免打扰/输入/全屏则取消本次启动问好并写 `Wave: greeting skipped (low-disturb ...)`，解除后不再补发；v3.5.26 起全屏自动隐藏期间点托盘显示/隐藏不会再把 `visible_` 改成 false；v3.5.27 起空投坠落整段暂停自动漫步与环境微动作；v3.5.28 起自动漫步期间点转圈/蹦一下会整段暂停漫步并淡出步态、保持原地，结束后恢复；托盘双击隐藏态会短暂显示后再隐藏（最终保持原可见状态）、顶部边缘空投因无坠落空间会立即落地；旋转中再次点转圈仍会从头开始，空投期间点转圈/跳跃仍允许叠加；仅验证 150×220 与 450×660。
- 转圈/跳跃的惯性覆盖引擎现成的 3 条弹簧链（尾巴与左右发束），v3.5.16 起尾链运动增益 `3.0`、发束 `1.0`；**裙体本身没有独立弹簧骨**；惯性由虚拟位移折算，不是真实物理角速度积分；水环/气泡为应用层 2D billboard 粒子。
- 许可：Q版应用层为 PolyForm Noncommercial 1.0.0（source-available，非 OSI 开源）；3D 引擎 `wg3d.dll` 为私有专有组件；角色与美术资产仅限个人非商业使用。历史 `main` 分支为 MIT 归档，不适用于本 Q版包。