# 鲸鱼娘 Q版 3D 桌宠 v1（`v3.5.33-qban` · Pre-release）

> 全年龄 Q版 3D 鲸鱼女仆；Pre-release 测试版，**未签名**。本版是「深挖bug」空投×问候互斥修复：修复「空投坠落尚未落地时点托盘『打个招呼』会在半空挥手冒爱心，以及启动 4 秒自动问好撞上坠落也会半空触发」的缺陷。现在坠落期间显式问候被拒绝并记 `Greet: ignored (busy)`，启动问好撞坠落记 `Wave: greeting skipped (dropping)` 并直接取消本次启动问好；落地后再点『打个招呼』恢复正常。只改壳 `hosts/win-shell/main.cpp` 问候守卫与 `Q版说明.md`，不改模型、不改 `wg3d.dll`、不改 `pet_care.h`、不改挥手 IK/目标/爱心粒子、空投重力/落点、低打扰/睡眠逻辑；`v3.5.0-qban` ~ `v3.5.32-qban` 原资产保留作历史版本。

## 下载与校验

- 文件：`WhaleGirlQBan_v1.zip`（9,281,921 字节，约 9.28 MB，12 个文件 + 目录条目）
- SHA-256：`deaf8e7e2a662620778ee4d7ff09231d887ddeda44075e20bced2a97b1308b42`
- 校验（Windows PowerShell）：

```powershell
Get-FileHash .\WhaleGirlQBan_v1.zip -Algorithm SHA256
# 输出应为 DEAF8E7E2A662620778EE4D7FF09231D887DDEDA44075E20BCED2A97B1308B42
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

## 相对 `v3.5.32-qban` 的变化

- **空投坠落途中「打个招呼」与启动问好互斥修复（只改壳 `hosts/win-shell/main.cpp` 问候守卫；`wg3d.dll` 与模型未变）**：
  - **缺陷**：v3.5.32 已让空投坠落途中拒绝转圈/跳跃，但 `trayGreet` 与启动 4 秒自动问好都没有检查 `dropIn.active || dropIn.flag.load()`；坠落途中点托盘「打个招呼」会在半空安装挥手 IK 并冒爱心，启动问好恰好撞上坠落也会半空触发。
  - **证据**：修复前 `_probe_greet_drop.py explicit bug_greet_drop_explicit_v3532`：`drop: from y=-620 to y=390 (1010 px)` 后 0.16 s 点 1016，日志 `Greet: requested from the tray` → `Wave: triggered by tray greet` → `Wave: chain RightArm ready ...` 后才 `drop: landed at y=390`；抓帧 `actions/bug_greet_drop_explicit_v3532_sheet.png` 可见半空挥手与爱心。启动路径 `bug_greet_drop_startup_3_4_v3532`（延迟 3.4 s 发 1015）：`drop: from ...` 后出现 `Wave: triggered by greeting` 与 `Wave: chain RightArm ready ...`，之后才落地。
  - **修复**：`trayGreet` 块增加 `if (dropIn.active || dropIn.flag.load()) SDL_Log("Greet: ignored (busy)"); else { ...原逻辑... }`；启动 4 秒问好链增加 `else if (dropIn.active || dropIn.flag.load()) SDL_Log("Wave: greeting skipped (dropping)");`，在该触发点直接取消本次启动问好、不延后补发；备份 `build\qban_v1\_backup_shell_pre_greetdrop.cpp`（180,527 B）。
  - **正反实测**：修复后 `actions/greet_drop_explicit_fixed_v3533.log`：坠落中 1016 记 `Greet: ignored (busy)`，无 `Wave: triggered by tray greet`/`Wave: chain` 直到 `drop: landed at y=390`；落地后再点 1016 正常 `Wave: triggered by tray greet` + `Wave: chain RightArm ready`；抓帧 `actions/greet_drop_explicit_fixed_v3533_sheet.png` 坠落段无爱心/不挥手，落地后正常冒爱心挥手。`actions/greet_drop_startup_fixed_v3533.log`（延迟 3.3 s 发 1015）：`drop: from ...` → `Wave: greeting skipped (dropping)` → `drop: landed ...`，全程无 `Wave: triggered by greeting`/`Wave: chain`；抓帧 `actions/greet_drop_startup_fixed_v3533_sheet.png`。回归 `_probe_greet_dnd.py greet_dnd_v3533`、`_test_nap_explicit.py nap_explicit_v3533` 通过；`_release_e2e.py` 8 场景全部 `exit=0`（`actions/release_e2e_v3533.txt`，`actions_release/summary.json` 更新）。
  - **成品**：壳 `3,779,218 B / 0F9CB80AB2E1976338BB71879E36AD56BFBF259B1DB6368836FF5380420AF0DF`；`wg3d.dll` 未变 `4,071,156 B / 9563EC14...`；模型未变 `B8D0FB5E...`；演示 GIF 未重录（128 帧 / 7.8 s / `2,699,174 B / 2D0FDF11...`）。
- **说明同步**：`Q版说明.md` 顶部壳 SHA/大小、新增 v3.5.33 小节与已知限制条目；压缩包约 9.28 MB。
- 继续沿用 `v3.5.32-qban` 的空投坠落途中拒绝转圈/蹦一下、`v3.5.31-qban` 的照顾/环境临时表情窗口打盹/躺睡修复、`v3.5.30-qban` 的转圈重复触发修复、`v3.5.29-qban` 的睡眠注视边界修复、`v3.5.28-qban` 的转圈/跳跃×漫步暂停、`v3.5.27-qban` 的空投×漫步暂停、`v3.5.26-qban` 的全屏自动隐藏×托盘可见性修复、`v3.5.25-qban` 的启动问好低打扰取消不补发、`v3.5.24-qban` 的打盹时仅成功照顾动作唤醒、`v3.5.23-qban` 的空投坠落途中拒绝打盹/躺睡，以及更早的低打扰/轻养成/Toon 逻辑。

## 本版要点

- 全年龄 Q版 3D 鲸鱼女仆，默认窗口 150×220；模型 35,488 三角 / 28 关节 / 408 morph targets。
- 默认 Toon + 1px 描边；低打扰规则（输入区让位、全屏自动隐藏、托盘免打扰开关）；轻养成与托盘菜单。
- 回归：`_release_e2e.py` 8 场景全部 `exit=0`；`_probe_greet_drop.py explicit/startup` 修复前后对照通过。
- `whale_girl_qban.wgm` SHA-256：`B8D0FB5E148B837D21B648310ACE080C9EBF6EF420C857BA059C9136D51FED5D`（未变）
- `whale3d.exe` SHA-256：`0F9CB80AB2E1976338BB71879E36AD56BFBF259B1DB6368836FF5380420AF0DF`（3,779,218 字节，本版更新）
- `wg3d.dll` SHA-256：`9563EC140E1843DBB0CBED5E70D6A039593B52970F68496122E216E87D098E0C`（4,071,156 字节，0.168.0，本版未变）
- 尾/裙逐三角碰撞门禁 `GATE: PASS`（模型未变沿用）；动作惯性包络审计按尾链 gain=3.0 沿用 `GATE: PASS`（模型/引擎未变；细节见 `Q版说明.md`）。

## 已知限制

- 未签名，SmartScreen 会提示未知发布者。
- 解压/安装路径请使用纯英文或数字；中文路径下 2D 卡面层清单可能加载失败（核心 3D 与启动问好不受影响）。
- 惊讶未加汗滴/震惊符号/镜头抖动，v3.5.15 加强后的瞪眼 + 抬眉 + O 形张嘴 + 壳层短促 squash/回弹在 150×220 下已明显可辨；全窗平均像素差相对 neutral 仍偏弱（Q 版表现打磨项，非链路缺陷）。
- 坐姿/躺睡打盹是关节姿态 + 壳层变换而非动画 clip；v3.5.25 起 4 秒触发点遇免打扰/输入/全屏则取消本次启动问好并写 `Wave: greeting skipped (low-disturb ...)`，解除后不再补发；v3.5.26 起全屏自动隐藏期间点托盘显示/隐藏不会再把 `visible_` 改成 false；v3.5.27 起空投坠落整段暂停自动漫步与环境微动作；v3.5.28 起自动漫步期间点转圈/蹦一下会整段暂停漫步并淡出步态、保持原地，结束后恢复；v3.5.29 起坐姿打盹/躺睡期间鼠标移入或残留环境注视不再让头部跟随，唤醒后恢复；v3.5.30 起旋转中再次点「转个圈」记 `Spin: ignored (busy)`，当前旋转结束后再点可正常开始（与「蹦一下」一致）；v3.5.31 起照顾/环境临时表情窗口内点「打个盹」/「躺下睡会儿」不再被 `ignored (busy)`，会立即取消临时表情入睡并在唤醒后恢复原基础表情；v3.5.32 起空投坠落途中点「转个圈」/「蹦一下」记 `ignored (busy)`，落地后再点正常执行；v3.5.33 起空投坠落途中点「打个招呼」记 `Greet: ignored (busy)`，启动 4 秒问好撞上坠落记 `Wave: greeting skipped (dropping)` 并取消，落地后再点正常执行；托盘双击隐藏态会短暂显示后再隐藏（最终保持原可见状态）、顶部边缘空投因无坠落空间会立即落地；仅验证 150×220 与 450×660。
- 转圈/跳跃的惯性覆盖引擎现成的 3 条弹簧链（尾巴与左右发束），v3.5.16 起尾链运动增益 `3.0`、发束 `1.0`；**裙体本身没有独立弹簧骨**；惯性由虚拟位移折算，不是真实物理角速度积分；水环/气泡为应用层 2D billboard 粒子。
- 许可：Q版应用层为 PolyForm Noncommercial 1.0.0（source-available，非 OSI 开源）；3D 引擎 `wg3d.dll` 为私有专有组件；角色与美术资产仅限个人非商业使用。历史 `main` 分支为 MIT 归档，不适用于本 Q版包。