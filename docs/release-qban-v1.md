# 鲸鱼娘 Q版 3D 桌宠 v1（`v3.5.31-qban` · Pre-release）

> 全年龄 Q版 3D 鲸鱼女仆；Pre-release 测试版，**未签名**。本版是「深挖bug」托盘睡眠可用性修复：修复「喂食/洗澡/玩球/打工或环境微笑后的临时表情窗口（1.6–2.4 s）内，点托盘『打个盹』/『躺下睡会儿』被 `!careFace.empty()` 误判 busy 拒绝，且不会自动重试」的缺陷。现在会先取消临时表情、立即进入睡眠并把原基础表情记为唤醒恢复目标；唤醒后恢复原基础表情，无 `blink` 残留。只改壳 `hosts/win-shell/main.cpp` 与 `Q版说明.md`，不改模型、不改 `wg3d.dll`、不改 `pet_care.h`、不改低打扰/睡眠姿态/计时/粒子；`v3.5.0-qban` ~ `v3.5.30-qban` 原资产保留作历史版本。

## 下载与校验

- 文件：`WhaleGirlQBan_v1.zip`（9,280,469 字节，约 9.28 MB，12 个文件 + 目录条目）
- SHA-256：`07e0b53029d1ecef4ba9f0bce3de9696dd6eb6f1bdc411f58d0098e7d2b60ee5`
- 校验（Windows PowerShell）：

```powershell
Get-FileHash .\WhaleGirlQBan_v1.zip -Algorithm SHA256
# 输出应为 07E0B53029D1ECEF4BA9F0BCE3DE9696DD6EB6F1BDC411F58D0098E7D2B60EE5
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

## 相对 `v3.5.30-qban` 的变化

- **照顾/环境临时表情窗口内打盹/躺睡被误拒修复（只改壳 `hosts/win-shell/main.cpp`；`wg3d.dll` 与模型未变）**：
  - **缺陷**：`trayNap`/`trayLie` 的 busy 条件包含 `!careFace.empty()`；而 `careFace` 是环境微笑（约 1.6 s）或喂食/洗澡/玩球/打工后的临时表情（`open`/`smile`，约 2.4 s）。用户在这段窗口内点「打个盹」/「躺下睡会儿」，请求被 `Nap: ignored (busy)` / `Lie: ignored (busy)` 拒绝且不会自动重试，表现为托盘操作失效。
  - **证据**：修复前探针 `_probe_care_nap.py bug_care_nap 1025` / `bug_care_lie 1026`（450×660；先发 1017 喂食，0.2 s 后发 1025/1026）：日志先出现 `Care: feed ok: hunger=100 mood=86 energy=87 coins=24 exp=6/50 intimacy=11`，随后 `Nap: ignored (busy)` / `Lie: ignored (busy)`；抓帧 `actions/bug_care_nap_sheet.png`、`actions/bug_care_lie_sheet.png` 到 2.8 s 仍站立未睡。
  - **修复**：在 `trayNap`/`trayLie` 前新增 `cancelCareFaceForSleep()`：若 `careFace` 非空，清除临时 `careFace` 与到期时间，把 `napRestoreFace` 记为原基础表情（`careRestoreFace`，空则 `"auto"`）并清空 `careRestoreFace`；busy 条件移除 `!careFace.empty()`；入睡时无条件应用 `blink`，并在 `hadCareFace` 时不再用当前临时表情覆盖 `napRestoreFace`；唤醒由 `endNap` 恢复基础表情。备份 `build\qban_v1\_backup_shell_pre_carenap.cpp`（179,400 B）。
  - **正反实测**：修复后 `actions/care_nap_fixed.log`：feed 后 0.2 s 发 1025 直接 `NapPose: sit target=1.00 ...`、`Nap: on duration=30.0s face=blink`，随后 `NapPose: ... blend=1.000 applied=4/4 arms=4/4`；`care_lie_fixed.log`：`NapPose: lie ...`、`Lie: on duration=30.0s face=blink`；抓帧 `care_nap_fixed_sheet.png` 显示 150 ms 半闭→600 ms/1.4 s/2.8 s 闭眼坐睡带 Zzz，`care_lie_fixed_sheet.png` 显示切入躺睡带枕头/被子与 Zzz。再次发同 ID 切醒：`care_nap_wake.log` 记 `Nap: off reason=tray elapsed=3.6s poseOut=blend`、`care_lie_wake.log` 记 `Nap: off reason=tray elapsed=3.7s poseOut=blend` 与 `NapPose: self joint overrides cleared`；抓帧 `care_nap_wake_sheet.png`/`care_lie_wake_sheet.png` 最后一格恢复站立睁眼正常表情。回归 `_probe_nap_care_reject.py nap_care_reject_v3531`、`_test_nap_explicit.py nap_explicit_v3531` 通过；`_release_e2e.py` 8 场景全部 `exit=0`（`actions/release_e2e_v3531.txt`，`actions_release/summary.json` 更新）。
  - **成品**：壳 `3,779,218 B / 34FEFD11ADD8DA18DA09621D29AE2B04F634B4C7B6D8CF4925FA05DB9489CAE7`；`wg3d.dll` 未变 `4,071,156 B / 9563EC14...`；模型未变 `B8D0FB5E...`；演示 GIF 未重录（128 帧 / 7.8 s / `2,699,174 B / 2D0FDF11...`）。
- **说明同步**：`Q版说明.md` 顶部壳 SHA/大小、新增 v3.5.31 小节与已知限制条目；压缩包约 9.28 MB。
- 继续沿用 `v3.5.30-qban` 的转圈重复触发修复、`v3.5.29-qban` 的睡眠注视边界修复、`v3.5.28-qban` 的转圈/跳跃×漫步暂停、`v3.5.27-qban` 的空投×漫步暂停、`v3.5.26-qban` 的全屏自动隐藏×托盘可见性修复、`v3.5.25-qban` 的启动问好低打扰取消不补发、`v3.5.24-qban` 的打盹时仅成功照顾动作唤醒、`v3.5.23-qban` 的空投坠落途中拒绝打盹/躺睡，以及更早的低打扰/轻养成/Toon 逻辑。

## 本版要点

- 全年龄 Q版 3D 鲸鱼女仆，默认窗口 150×220；模型 35,488 三角 / 28 关节 / 408 morph targets。
- 默认 Toon + 1px 描边；低打扰规则（输入区让位、全屏自动隐藏、托盘免打扰开关）；轻养成与托盘菜单。
- 回归：`_release_e2e.py` 8 场景全部 `exit=0`；`_probe_care_nap.py care_nap_fixed/care_lie_fixed/care_nap_wake/care_lie_wake` 通过。
- `whale_girl_qban.wgm` SHA-256：`B8D0FB5E148B837D21B648310ACE080C9EBF6EF420C857BA059C9136D51FED5D`（未变）
- `whale3d.exe` SHA-256：`34FEFD11ADD8DA18DA09621D29AE2B04F634B4C7B6D8CF4925FA05DB9489CAE7`（3,779,218 字节，本版更新）
- `wg3d.dll` SHA-256：`9563EC140E1843DBB0CBED5E70D6A039593B52970F68496122E216E87D098E0C`（4,071,156 字节，0.168.0，本版未变）
- 尾/裙逐三角碰撞门禁 `GATE: PASS`（模型未变沿用）；动作惯性包络审计按尾链 gain=3.0 沿用 `GATE: PASS`（模型/引擎未变；细节见 `Q版说明.md`）。

## 已知限制

- 未签名，SmartScreen 会提示未知发布者。
- 解压/安装路径请使用纯英文或数字；中文路径下 2D 卡面层清单可能加载失败（核心 3D 与启动问好不受影响）。
- 惊讶未加汗滴/震惊符号/镜头抖动，v3.5.15 加强后的瞪眼 + 抬眉 + O 形张嘴 + 壳层短促 squash/回弹在 150×220 下已明显可辨；全窗平均像素差相对 neutral 仍偏弱（Q 版表现打磨项，非链路缺陷）。
- 坐姿/躺睡打盹是关节姿态 + 壳层变换而非动画 clip；v3.5.25 起 4 秒触发点遇免打扰/输入/全屏则取消本次启动问好并写 `Wave: greeting skipped (low-disturb ...)`，解除后不再补发；v3.5.26 起全屏自动隐藏期间点托盘显示/隐藏不会再把 `visible_` 改成 false；v3.5.27 起空投坠落整段暂停自动漫步与环境微动作；v3.5.28 起自动漫步期间点转圈/蹦一下会整段暂停漫步并淡出步态、保持原地，结束后恢复；v3.5.29 起坐姿打盹/躺睡期间鼠标移入或残留环境注视不再让头部跟随，唤醒后恢复；v3.5.30 起旋转中再次点「转个圈」记 `Spin: ignored (busy)`，当前旋转结束后再点可正常开始（与「蹦一下」一致）；v3.5.31 起照顾/环境临时表情窗口内点「打个盹」/「躺下睡会儿」不再被 `ignored (busy)`，会立即取消临时表情入睡并在唤醒后恢复原基础表情；托盘双击隐藏态会短暂显示后再隐藏（最终保持原可见状态）、顶部边缘空投因无坠落空间会立即落地；空投期间点转圈/跳跃仍允许叠加；仅验证 150×220 与 450×660。
- 转圈/跳跃的惯性覆盖引擎现成的 3 条弹簧链（尾巴与左右发束），v3.5.16 起尾链运动增益 `3.0`、发束 `1.0`；**裙体本身没有独立弹簧骨**；惯性由虚拟位移折算，不是真实物理角速度积分；水环/气泡为应用层 2D billboard 粒子。
- 许可：Q版应用层为 PolyForm Noncommercial 1.0.0（source-available，非 OSI 开源）；3D 引擎 `wg3d.dll` 为私有专有组件；角色与美术资产仅限个人非商业使用。历史 `main` 分支为 MIT 归档，不适用于本 Q版包。