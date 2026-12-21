# 鲸鱼娘 Q版 3D 桌宠 v1（`v3.5.24-qban` · Pre-release）

> 全年龄 Q版 3D 鲸鱼女仆；Pre-release 测试版，**未签名**。本版是「深挖bug」新一轮收口：修复「打盹/躺睡时被失败或被拒绝的照顾命令、以及『换个性格』无意义唤醒」的边界缺陷。只改壳 `hosts/win-shell/main.cpp` 与 `Q版说明.md`，不改模型、不改 `wg3d.dll`、不改 `pet_care.h` 数值与拒绝规则、不改计时/菜单 ID/低打扰判定；`v3.5.0-qban` ~ `v3.5.23-qban` 原资产保留作历史版本。

## 下载与校验

- 文件：`WhaleGirlQBan_v1.zip`（9,478,877 字节，约 9.48 MB，12 个文件 + 目录条目）
- SHA-256：`45d16bcce59c4841b99288d9d595e6b687ee1814358617502a0cf6ec0e86fa3f`
- 校验（Windows PowerShell）：

```powershell
Get-FileHash .\WhaleGirlQBan_v1.zip -Algorithm SHA256
# 输出应为 45D16BCCE59C4841B99288D9D595E6B687EE1814358617502A0CF6EC0E86FA3F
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

## 相对 `v3.5.23-qban` 的变化

- **打盹/躺睡 × 照顾命令唤醒条件修复（只改壳 `hosts/win-shell/main.cpp`，9 增 4 删；`wg3d.dll` 与模型未变）**：
  - **缺陷**：旧代码只要 `careCmd` 非 0 就无条件请求 `napWakeRequested=true`（`reason=care`），早于 `PetCare::apply` 的成败判断。修复前实测 `actions/bug_nap_care_reject.log` / `bug_nap_care_reject_sheet.png`：打盹中投递 1019「陪她玩球」（预置 `lastPlay=now` 使其处于冷却），日志先 `Nap: off reason=care elapsed=2.0s poseOut=blend` 再 `Care: play rejected: cooldown=13.2s`，抓帧已直立睁眼，但动作根本没执行；重新打盹后投递 1021「换个性格」，同样先 `Nap: off reason=care ...` 再 `Care: personality ok: 黏人精 (id=1)`，角色也被无意义叫醒。
  - **修复**：删除“`careCmd` 非 0 即唤醒”的预判块，改为在 `careCmd` 处理块先 `care.apply(cmd)`，仅当 `cr.ok && napping && cmd != PetCare::kCyclePersonality` 时调用 `endNap("care")`（0.28 s 缓出）。被拒绝的请求（冷却 / 精力不足 / 饱食不足 / 币不足）与「换个性格」不再改变打盹/躺睡状态；成功执行的喂食/洗澡/玩球/打工仍唤醒并给原有表情/粒子反馈。
  - **正反证据**：修复后 `actions/nap_care_reject_fixed2.log` / `nap_care_reject_fixed2_sheet.png`：打盹中 1019 仅 `Care: play rejected: cooldown=14.8s`，无 `Nap: off`，帧仍为闭眼坐睡带 Zzz；再投 1021 仅 `Care: personality ok: 黏人精 (id=1)`，仍无 `Nap: off`、仍坐睡；随后 1017 → `Care: feed ok: hunger=100 mood=86 energy=87 coins=94 exp=6/50 intimacy=11` → `Nap: off reason=care elapsed=1.3s poseOut=blend`，抓帧 0.15 s / 0.55 s 为起身睁眼 + 爱心 + 笑脸。
  - **回归**：`_test_nap_explicit.py nap_explicit_v3524` 通过（打盹→空投 `reason=drop poseOut=clear` 后直立落地；落地后躺睡 `Lie: on`；躺睡→打招呼 `reason=greet poseOut=blend` → 挥手）；`_test_greet_nap.py greet_nap_v3524` 仍 `Wave: greeting skipped (sleeping)`；`_release_e2e.py` 8 场景全部 `exit=0`（`actions_release/summary.json` 更新，日志 `actions/release_e2e_v3524.txt`）。
  - **成品**：壳 `3,776,599 B / BB47A27E04D77B2F35D4EC98D6356991F7E49F200DB5239AAEE73DFC860647C6`；`wg3d.dll` 未变 `4,071,156 B / 9563EC14...`；模型未变 `B8D0FB5E...`；演示 GIF 与 v3.5.18 起相同（128 帧 / 7.8 s / `2,699,174 B / 2D0FDF11...`，本版未重录）。
- **说明同步**：`Q版说明.md` 轻养成要点新增“打盹/躺睡时只有成功执行的喂食/洗澡/玩球/打工才缓出唤醒；被拒绝动作与换个性格不会唤醒”，新增 v3.5.24 小节与正反证据。
- 继续沿用 `v3.5.23-qban` 的空投坠落途中拒绝打盹/躺睡与满值文案校准、`v3.5.22-qban` 的启动问好打盹跳过与轻养成表格校准、`v3.5.21-qban` 的低打扰/打盹边界修复（暂停自动漫步时步态淡出、打盹中空投先唤醒再落下、打盹中托盘打招呼先缓出唤醒再挥手）、`v3.5.20-qban` 的打盹/躺睡过渡修复、`v3.5.18-qban` 的躺睡枕头与小被子 2D billboard、`v3.5.17-qban` 的托盘「躺下睡会儿」、`v3.5.16-qban` 的尾链运动增益 `motionGain=3.0`、`v3.5.15-qban` 的 `surprised` 引擎权重加强及全部低打扰/轻养成/Toon 逻辑。

## 本版要点

- 全年龄 Q版 3D 鲸鱼女仆，默认窗口 150×220；模型 35,488 三角 / 28 关节 / 408 morph targets。
- 默认 Toon + 1px 描边；低打扰规则（输入区让位、全屏自动隐藏、托盘免打扰开关）；轻养成与托盘菜单。
- 回归：`_release_e2e.py` 8 场景全部 `exit=0`；`_probe_nap_care_reject.py nap_care_reject_fixed2`、`_test_nap_explicit.py nap_explicit_v3524`、`_test_greet_nap.py greet_nap_v3524` 通过。
- `whale_girl_qban.wgm` SHA-256：`B8D0FB5E148B837D21B648310ACE080C9EBF6EF420C857BA059C9136D51FED5D`（未变）
- `whale3d.exe` SHA-256：`BB47A27E04D77B2F35D4EC98D6356991F7E49F200DB5239AAEE73DFC860647C6`（3,776,599 字节，本版更新）
- `wg3d.dll` SHA-256：`9563EC140E1843DBB0CBED5E70D6A039593B52970F68496122E216E87D098E0C`（4,071,156 字节，0.168.0，本版未变）
- 尾/裙逐三角碰撞门禁 `GATE: PASS`（模型未变沿用）；动作惯性包络审计按尾链 gain=3.0 沿用 `GATE: PASS`（模型/引擎未变；细节见 `Q版说明.md`）。

## 已知限制

- 未签名，SmartScreen 会提示未知发布者。
- 解压/安装路径请使用纯英文或数字；中文路径下 2D 卡面层清单可能加载失败（核心 3D 与启动问好不受影响）。
- 惊讶未加汗滴/震惊符号/镜头抖动，v3.5.15 加强后的瞪眼 + 抬眉 + O 形张嘴 + 壳层短促 squash/回弹在 150×220 下已明显可辨；`surprised` 强度不再列为主打磨项。
- 坐姿/躺睡打盹是关节姿态 + 壳层变换而非动画 clip：v3.5.13 起入座/计时醒有缓动，v3.5.14 起坐姿双手放膝；v3.5.17 躺睡为「坐姿关节姿态 + 整模 -85° 倾斜与平移」，v3.5.18 起叠加屏幕朝向的 2D 椭圆枕头与小被子 billboard（不是 3D 布料/蒙皮，不随呼吸起伏与透视变化），无翻身；只验证 150×220 与 450×660；v3.5.20 起点击/拖动（含坐姿任意左键按下）、托盘唤醒、计时与照顾动作唤醒均为 0.28 s 缓出，醒后缓出窗口内请求新打盹/躺睡会 `ignored (waking)`，仅转圈/跳跃/坐→躺直接切换仍即时清姿；v3.5.21 起暂停自动漫步时步态同步淡出，打盹中点「空投下来」会即时唤醒落地、点「打个招呼」会先 0.28 s 缓出唤醒再挥手；v3.5.22 起启动自动问好若撞上已开始的打盹/躺睡会直接取消并写 `Wave: greeting skipped (sleeping)`；v3.5.23 起空投坠落途中请求打盹/躺睡会被拒绝（`ignored (busy)`），落地后再响应；v3.5.24 起打盹/躺睡时只有成功的喂食/洗澡/玩球/打工才唤醒，失败请求与换个性格不唤醒；未加前臂弯曲（再折易穿裙），头部/躯干未另做低头；尾巴/头发仍由引擎弹簧接管。
- 转圈/跳跃的惯性覆盖引擎现成的 3 条弹簧链（尾巴与左右发束），v3.5.16 起尾链运动增益 `3.0`、发束 `1.0`；**裙体本身没有独立弹簧骨**；惯性由虚拟位移折算，不是真实物理角速度积分；水环/气泡为应用层 2D billboard 粒子。
- 许可：Q版应用层为 PolyForm Noncommercial 1.0.0（source-available，非 OSI 开源）；3D 引擎 `wg3d.dll` 为私有专有组件；角色与美术资产仅限个人非商业使用。历史 `main` 分支为 MIT 归档，不适用于本 Q版包。