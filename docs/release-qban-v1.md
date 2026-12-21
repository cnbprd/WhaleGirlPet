# 鲸鱼娘 Q版 3D 桌宠 v1（`v3.5.23-qban` · Pre-release）

> 全年龄 Q版 3D 鲸鱼女仆；Pre-release 测试版，**未签名**。本版是「深挖bug」新一轮收口：修复「空投坠落途中请求打盹/躺睡」时角色坐在半空睡着并带 Zzz 落地的边界缺陷，并把轻养成说明中与实现不符的“属性已满会给出明确提示”改为符合实际的描述。只改壳 `hosts/win-shell/main.cpp` 与 `Q版说明.md`，不改模型、不改 `wg3d.dll`、不改 `pet_care.h` 数值、不改计时/菜单 ID/低打扰判定；`v3.5.0-qban` ~ `v3.5.22-qban` 原资产保留作历史版本。

## 下载与校验

- 文件：`WhaleGirlQBan_v1.zip`（9,477,798 字节，约 9.48 MB，12 个文件 + 目录条目）
- SHA-256：`bcafd006470a074f8b9ce14f2ef3e97ddcae840b5497fd55df6a0352e9280e96`
- 校验（Windows PowerShell）：

```powershell
Get-FileHash .\WhaleGirlQBan_v1.zip -Algorithm SHA256
# 输出应为 BCAFD006470A074F8B9CE14F2EF3E97DDCAE840B5497FD55DF6A0352E9280E96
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

## 相对 `v3.5.22-qban` 的变化

- **空投坠落途中打盹/躺睡边界修复（只改壳 `hosts/win-shell/main.cpp`，8 增 2 删；`wg3d.dll` 与模型未变）**：
  - **缺陷**：`trayNap` / `trayLie` 的 busy 条件只包含 `dragging / spinStart / jumpStart / careFace`，没有检查正在进行中的空投坠落（`dropIn`）。空投刚发出、角色还在半空时请求打盹，会在空中直接进入坐姿打盹，并带着 Zzz 落地。修复前实测 `actions/bug_nap_during_drop.log` / `bug_nap_during_drop_sheet.png`：0.20 秒时窗口 y=-576 仍在半空，仍出现 `Nap: on duration=30.0s face=blink` 与 `NapPose ... applied=4/4`，随后 `drop: landed at y=390 impact=2297 px/s`，抓帧显示半空与落地后均为闭眼坐睡带 Zzz。
  - **修复**：`trayNap` 与 `trayLie` 的 busy 条件追加 `dropIn.active || dropIn.flag.load()`；坠落途中请求会被拒绝，写日志 `Nap: ignored (busy)` / `Lie: ignored (busy)`，落地后仍可正常打盹/躺睡。这与 v3.5.21 修复的“先打盹再空投则先唤醒再落下”互为反向顺序，现在两个方向都被守卫。
  - **正反证据**：修复后 `actions/nap_during_drop_fixed.log` / `nap_during_drop_fixed_sheet.png`：同一时序投递 1015→1025→1026，日志只有 `Nap: ignored (busy)`、`Lie: ignored (busy)`，无 `Nap: on`；随后 `drop: landed at y=390 impact=2297 px/s`、`drop: squash impulse=1.00 fx=on`；抓帧后 3 帧均为直立睁眼落地站姿。
  - **回归**：`_test_nap_explicit.py nap_explicit_v3523` 通过（打盹→空投 `Nap: off reason=drop poseOut=clear` 后直立落地；落地后躺睡 `Lie: on`；托盘打招呼 `Nap: off reason=greet poseOut=blend` → 挥手）；`_test_greet_nap.py greet_nap_v3523` 仍 `Wave: greeting skipped (sleeping)`；`_release_e2e.py` 8 场景全部 `exit=0`（`actions_release/summary.json` 更新）。
  - **成品**：壳 `3,776,599 B / F46ACFBC3F5BCFBD66DBC3CD7998158F85248C149E607AF344FB8FD8E2C0153A`；`wg3d.dll` 未变 `4,071,156 B / 9563EC14...`；模型未变 `B8D0FB5E...`；演示 GIF 与 v3.5.18 起相同（128 帧 / 7.8 s / `2,699,174 B / 2D0FDF11...`，本版未重录）。
- **轻养成满值文案校准（只改 `Q版说明.md`，不改玩法代码）**：
  - 旧说明写“币不足/冷却中/精力或饱食不足/属性已满会给出明确提示并写入日志”，但 `pet_care.h` 实际没有“属性已满拒绝”。`_probe_care_full.py` 预置五维全 100、金币 100、亲密度 50 后投递 1017→1017→1018，日志 `feed ok` 两次 + `clean ok` 一次，金币 100→94→88→85，经验 6→12→16，亲密度 50→51→52；实现上喂食/洗澡除主属性外还提供心情/精力/亲密度/经验，满值互动并非纯浪费。本版只把文案改为“主属性已满仍可互动并按需扣币、不给满值拒绝，其余收益照常结算”，不新增满值拒绝逻辑、不改数值。
- 继续沿用 `v3.5.22-qban` 的启动问好打盹跳过与轻养成表格校准、`v3.5.21-qban` 的低打扰/打盹边界修复（暂停自动漫步时步态淡出、打盹中空投先唤醒再落下、打盹中托盘打招呼先缓出唤醒再挥手）、`v3.5.20-qban` 的打盹/躺睡过渡修复、`v3.5.18-qban` 的躺睡枕头与小被子 2D billboard、`v3.5.17-qban` 的托盘「躺下睡会儿」、`v3.5.16-qban` 的尾链运动增益 `motionGain=3.0`、`v3.5.15-qban` 的 `surprised` 引擎权重加强及全部低打扰/轻养成/Toon 逻辑。

## 本版要点

- 全年龄 Q版 3D 鲸鱼女仆，默认窗口 150×220；模型 35,488 三角 / 28 关节 / 408 morph targets。
- 默认 Toon + 1px 描边；低打扰规则（输入区让位、全屏自动隐藏、托盘免打扰开关）；轻养成与托盘菜单。
- 回归：`_release_e2e.py` 8 场景全部 `exit=0`；`_test_nap_during_drop.py nap_during_drop_fixed`、`_test_nap_explicit.py nap_explicit_v3523`、`_test_greet_nap.py greet_nap_v3523` 通过。
- `whale_girl_qban.wgm` SHA-256：`B8D0FB5E148B837D21B648310ACE080C9EBF6EF420C857BA059C9136D51FED5D`（未变）
- `whale3d.exe` SHA-256：`F46ACFBC3F5BCFBD66DBC3CD7998158F85248C149E607AF344FB8FD8E2C0153A`（3,776,599 字节，本版更新）
- `wg3d.dll` SHA-256：`9563EC140E1843DBB0CBED5E70D6A039593B52970F68496122E216E87D098E0C`（4,071,156 字节，0.168.0，本版未变）
- 尾/裙逐三角碰撞门禁 `GATE: PASS`（模型未变沿用）；动作惯性包络审计按尾链 gain=3.0 沿用 `GATE: PASS`（模型/引擎未变；细节见 `Q版说明.md`）。

## 已知限制

- 未签名，SmartScreen 会提示未知发布者。
- 解压/安装路径请使用纯英文或数字；中文路径下 2D 卡面层清单可能加载失败（核心 3D 与启动问好不受影响）。
- 惊讶未加汗滴/震惊符号/镜头抖动，v3.5.15 加强后的瞪眼 + 抬眉 + O 形张嘴 + 壳层短促 squash/回弹在 150×220 下已明显可辨；`surprised` 强度不再列为主打磨项。
- 坐姿/躺睡打盹是关节姿态 + 壳层变换而非动画 clip：v3.5.13 起入座/计时醒有缓动，v3.5.14 起坐姿双手放膝；v3.5.17 躺睡为「坐姿关节姿态 + 整模 -85° 倾斜与平移」，v3.5.18 起叠加屏幕朝向的 2D 椭圆枕头与小被子 billboard（不是 3D 布料/蒙皮，不随呼吸起伏与透视变化），无翻身；只验证 150×220 与 450×660；v3.5.20 起点击/拖动（含坐姿任意左键按下）、托盘唤醒、计时与照顾动作唤醒均为 0.28 s 缓出，醒后缓出窗口内请求新打盹/躺睡会 `ignored (waking)`，仅转圈/跳跃/坐→躺直接切换仍即时清姿；v3.5.21 起暂停自动漫步时步态同步淡出，打盹中点「空投下来」会即时唤醒落地、点「打个招呼」会先 0.28 s 缓出唤醒再挥手；v3.5.22 起启动自动问好若撞上已开始的打盹/躺睡会直接取消并写 `Wave: greeting skipped (sleeping)`；v3.5.23 起空投坠落途中请求打盹/躺睡会被拒绝（`ignored (busy)`），落地后再响应；未加前臂弯曲（再折易穿裙），头部/躯干未另做低头；尾巴/头发仍由引擎弹簧接管。
- 转圈/跳跃的惯性覆盖引擎现成的 3 条弹簧链（尾巴与左右发束），v3.5.16 起尾链运动增益 `3.0`、发束 `1.0`；**裙体本身没有独立弹簧骨**；惯性由虚拟位移折算，不是真实物理角速度积分；水环/气泡为应用层 2D billboard 粒子。
- 许可：Q版应用层为 PolyForm Noncommercial 1.0.0（source-available，非 OSI 开源）；3D 引擎 `wg3d.dll` 为私有专有组件；角色与美术资产仅限个人非商业使用。历史 `main` 分支为 MIT 归档，不适用于本 Q版包。