# 鲸鱼娘 Q版 3D 桌宠 v1（`v3.5.36-qban` · Pre-release）

> 全年龄 Q版 3D 鲸鱼女仆；Pre-release 测试版，**未签名**。本版是「深挖bug」空投×照顾边界修复：修复「空投坠落途中点喂食/洗澡/陪她玩球/去打工仍会成功执行，半空冒爱心/气泡/水环、切微笑脸并立即扣金币/消耗冷却/写入数值」的缺陷。现在空投请求已排队或坠落进行中时，一切照顾命令统一记 `Care: ignored (busy)`，不执行、不扣费、不写存档、不冒粒子、不改临时表情与数值；落地后再点正常执行。只改壳 `hosts/win-shell/main.cpp` 的 `careCmd` 入口守卫与 `Q版说明.md`，不改模型、不改 `wg3d.dll`、不改 `pet_care.h` 数值/冷却、不改照顾粒子与表情时长、不改空投/挥手/旋转/跳跃/睡眠/低打扰逻辑；`v3.5.0-qban` ~ `v3.5.35-qban` 原资产保留作历史版本。

## 下载与校验

- 文件：`WhaleGirlQBan_v1.zip`（9,284,934 字节，约 9.28 MB，12 个文件 + 目录条目）
- SHA-256：`32f79507585cbefac9afc189d21b8427b557011eea1dca5f6070f621801efcf7`
- 校验（Windows PowerShell）：

```powershell
Get-FileHash .\WhaleGirlQBan_v1.zip -Algorithm SHA256
# 输出应为 32F79507585CBEFAC9AFC189D21B8427B557011EEA1DCA5F6070F621801EFCF7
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

## 相对 `v3.5.35-qban` 的变化

- **空投坠落途中照顾动作统一拒绝（只改壳 `hosts/win-shell/main.cpp` 的 `careCmd` 入口；`wg3d.dll`、模型与 `pet_care.h` 未变）**：
  - **缺陷**：v3.5.32–v3.5.35 已分别拦住坠落中/逆序的转圈、跳跃、问候与挥手，但托盘的喂食、洗澡、陪她玩球、去打工在坠落期间没有 busy 守卫；空投后约 0.18 s 发喂食，半空仍会 `Care: feed ok` 并冒爱心、切微笑脸、扣金币；玩球同样 `Care: play ok`，落地后想再点直接被 19.0 s 冷却拒绝——资源与状态在未落地时被提前消耗。
  - **证据**：修复前 `_probe_drop_care.py bug_drop_care_feed_v3535 1017` 日志 `drop: from y=-620 to y=390 (1010 px)` → `Care: requested from the tray: feed` → `Care: feed ok: hunger=100 mood=86 energy=87 coins=24 exp=6/50 intimacy=11` → `drop: landed ...`，抓帧 `actions/bug_drop_care_feed_v3535_sheet.png` 坠落段可见头顶爱心与微笑脸；`bug_drop_care_play_v3535 1019` 落地重试为 `Care: play rejected: cooldown=19.0s`。
  - **修复**：在 `careCmd.exchange(0)` 之后增加 `if (dropIn.flag.load() || dropIn.active) { SDL_Log("Care: ignored (busy)"); } else { ...原 care.apply/唤醒/粒子/冲量/表情/存档/UI 更新整段... }`；空投已排队或坠落中都只记 `Care: ignored (busy)`，不执行、不扣金币/冷却、不写存档、不改临时表情与数值，不排队不补发；备份 `build\qban_v1\_backup_shell_pre_dropcare.cpp`（182,147 B）。
  - **正反实测**：修复后 `actions/drop_care_fixed_feed_v3536.log`、`drop_care_fixed_clean_v3536.log`、`drop_care_fixed_play_v3536.log`、`drop_care_fixed_work_v3536.log`：坠落中发 1017/1018/1019/1020 均只记 `Care: ignored (busy)` → `drop: landed ...`，落地后再发同一命令全部正常（`Care: feed ok` / `Care: clean ok` / `Care: play ok` / `Care: work ok`）；`drop_care_fixed_feed_v3536_sheet.png` 第 1–4 格坠落/落地段无爱心、无提前微笑，落地重试后才出现爱心。回归 `_probe_drop_busy.py drop_spin_reg_v3536 1023`、`_probe_drop_wave.py drop_wave_reg_v3536`、`_probe_greet_drop.py greet_drop_explicit_v3536`、`_probe_care_nap.py` 通过；`_release_e2e.py` 8 场景全部 `exit=0`（`actions/release_e2e_v3536.txt`，`actions_release/summary.json` 更新）。
  - **成品**：壳 `3,779,218 B / 0FC438168F12DD473AF208D7EDA1B15E2B998D1CC178150B6263D81E1F18DC83`；`wg3d.dll` 未变 `4,071,156 B / 9563EC14...`；模型未变 `B8D0FB5E...`；演示 GIF 未重录（128 帧 / 7.8 s / `2,699,174 B / 2D0FDF11...`）。
- **说明同步**：`Q版说明.md` 顶部壳 SHA/大小、新增 v3.5.36 小节与已知限制条目；压缩包 9,284,934 字节（约 9.28 MB）。
- 继续沿用 `v3.5.35-qban` 的挥手×空投取消、`v3.5.34-qban` 的转圈/跳跃×空投双向互斥、`v3.5.33-qban` 的空投×问候修复、`v3.5.32-qban` 的空投坠落途中拒绝转圈/蹦一下、`v3.5.31-qban` 的照顾/环境临时表情窗口打盹/躺睡修复、`v3.5.30-qban` 的转圈重复触发修复、`v3.5.29-qban` 的睡眠注视边界修复、`v3.5.28-qban` 的转圈/跳跃×漫步暂停、`v3.5.27-qban` 的空投×漫步暂停、`v3.5.26-qban` 的全屏自动隐藏×托盘可见性修复、`v3.5.25-qban` 的启动问好低打扰取消不补发、`v3.5.24-qban` 的打盹时仅成功照顾动作唤醒、`v3.5.23-qban` 的空投坠落途中拒绝打盹/躺睡，以及更早的低打扰/轻养成/Toon 逻辑。

## 本版要点

- 全年龄 Q版 3D 鲸鱼女仆，默认窗口 150×220；模型 35,488 三角 / 28 关节 / 408 morph targets。
- 默认 Toon + 1px 描边；低打扰规则（输入区让位、全屏自动隐藏、托盘免打扰开关）；轻养成与托盘菜单。
- 回归：`_release_e2e.py` 8 场景全部 `exit=0`；`_probe_drop_care.py` 四种照顾动作修复前后对照通过。
- `whale_girl_qban.wgm` SHA-256：`B8D0FB5E148B837D21B648310ACE080C9EBF6EF420C857BA059C9136D51FED5D`（未变）
- `whale3d.exe` SHA-256：`0FC438168F12DD473AF208D7EDA1B15E2B998D1CC178150B6263D81E1F18DC83`（3,779,218 字节，本版更新）
- `wg3d.dll` SHA-256：`9563EC140E1843DBB0CBED5E70D6A039593B52970F68496122E216E87D098E0C`（4,071,156 字节，0.168.0，本版未变）
- 尾/裙逐三角碰撞门禁 `GATE: PASS`（模型未变沿用）；动作惯性包络审计按尾链 gain=3.0 沿用 `GATE: PASS`（模型/引擎未变；细节见 `Q版说明.md`）。

## 已知限制

- 未签名，SmartScreen 会提示未知发布者。
- 解压/安装路径请使用纯英文或数字；中文路径下 2D 卡面层清单可能加载失败（核心 3D 与启动问好不受影响）。
- 惊讶未加汗滴/震惊符号/镜头抖动，v3.5.15 加强后的瞪眼 + 抬眉 + O 形张嘴 + 壳层短促 squash/回弹在 150×220 下已明显可辨；全窗平均像素差相对 neutral 仍偏弱（Q 版表现打磨项，非链路缺陷）。
- 坐姿/躺睡打盹是关节姿态 + 壳层变换而非动画 clip；v3.5.25 起 4 秒触发点遇免打扰/输入/全屏则取消本次启动问好并写 `Wave: greeting skipped (low-disturb ...)`，解除后不再补发；v3.5.26 起全屏自动隐藏期间点托盘显示/隐藏不会再把 `visible_` 改成 false；v3.5.27 起空投坠落整段暂停自动漫步与环境微动作；v3.5.28 起自动漫步期间点转圈/蹦一下会整段暂停漫步并淡出步态、保持原地，结束后恢复；v3.5.29 起坐姿打盹/躺睡期间鼠标移入或残留环境注视不再让头部跟随，唤醒后恢复；v3.5.30 起旋转中再次点「转个圈」记 `Spin: ignored (busy)`，当前旋转结束后再点可正常开始（与「蹦一下」一致）；v3.5.31 起照顾/环境临时表情窗口内点「打个盹」/「躺下睡会儿」不再被 `ignored (busy)`，会立即取消临时表情入睡并在唤醒后恢复原基础表情；v3.5.32 起空投坠落途中点「转个圈」/「蹦一下」记 `ignored (busy)`，落地后再点正常执行；v3.5.33 起空投坠落途中点「打个招呼」记 `Greet: ignored (busy)`，启动 4 秒问好撞上坠落记 `Wave: greeting skipped (dropping)` 并取消，落地后再点正常执行；v3.5.34 起转圈/跳跃进行中点「空投下来」记 `Drop: ignored (busy)` 并丢弃本次请求，动作结束后再点正常执行；v3.5.35 起空投开始时若已有挥手包络在播放，记 `Wave: cancelled (drop)` 并立即结束挥手（沿用 0.50 s IK 淡出收臂），空投仍正常执行，落地后再问候正常；v3.5.36 起空投请求排队或坠落进行中点喂食/洗澡/陪玩/打工/换性格统一记 `Care: ignored (busy)`，不扣金币/冷却、不写存档、不冒粒子不改表情，落地后再点正常执行；托盘双击隐藏态会短暂显示后再隐藏（最终保持原可见状态）、顶部边缘空投因无坠落空间会立即落地；仅验证 150×220 与 450×660。
- 转圈/跳跃的惯性覆盖引擎现成的 3 条弹簧链（尾巴与左右发束），v3.5.16 起尾链运动增益 `3.0`、发束 `1.0`；**裙体本身没有独立弹簧骨**；惯性由虚拟位移折算，不是真实物理角速度积分；水环/气泡为应用层 2D billboard 粒子。
- 许可：Q版应用层为 PolyForm Noncommercial 1.0.0（source-available，非 OSI 开源）；3D 引擎 `wg3d.dll` 为私有专有组件；角色与美术资产仅限个人非商业使用。历史 `main` 分支为 MIT 归档，不适用于本 Q版包。