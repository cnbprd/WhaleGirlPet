# 鲸鱼娘 Q版 3D 桌宠 v1（`v3.5.29-qban` · Pre-release）

> 全年龄 Q版 3D 鲸鱼女仆；Pre-release 测试版，**未签名**。本版是「深挖bug」睡眠表现审计的收口：修复「坐姿打盹/躺睡闭眼睡觉时，鼠标移入窗口仍把角色头部吸过去转向鼠标；残留环境注视也会继续生效」的边界缺陷。只改壳 `hosts/win-shell/main.cpp` 注视目标权重两处条件与 `Q版说明.md`，不改模型、不改 `wg3d.dll`、不改 `pet_care.h`、不改睡眠姿态/计时/唤醒/粒子/低打扰判定/菜单 ID；`v3.5.0-qban` ~ `v3.5.28-qban` 原资产保留作历史版本。

## 下载与校验

- 文件：`WhaleGirlQBan_v1.zip`（9,278,752 字节，约 9.28 MB，12 个文件 + 目录条目）
- SHA-256：`c90cd7b35c6108b4634de8e0e606018261368bd062e3775cb607f3e387bd9866`
- 校验（Windows PowerShell）：

```powershell
Get-FileHash .\WhaleGirlQBan_v1.zip -Algorithm SHA256
# 输出应为 C90CD7B35C6108B4634DE8E0E606018261368BD062E3775CB607F3E387BD9866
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

## 相对 `v3.5.28-qban` 的变化

- **睡眠注视边界修复（只改壳 `hosts/win-shell/main.cpp` 两处注视权重条件；`wg3d.dll` 与模型未变）**：
  - **缺陷**：打盹/躺睡共用 `napping` 状态，但 3D 注视链路只判断 `inside && !dragging && !quietNow`，没有排除 `napping`。角色闭眼睡着时，鼠标移到窗口内仍会把头转向鼠标，残留的环境注视也继续生效。
  - **证据**：修复前探针 `_probe_nap_gaze.py bug_nap_gaze`（450×660，`WHALE3D_NAP_SECONDS=30`）：打盹后鼠标移入仍 `gaze ... at=0.49→0.55`、`look: active=1 weight=0.55 ... axis=(0.16,0.28,0.95)`，换到另一侧 `axis=(-0.32,0.18,0.93)`；抓帧 `actions/bug_nap_gaze_sheet.png` 第 5/6 格可见睡眠中头部左右偏转。
  - **修复**：窗口内跟随改为 `(inside && !dragging && !quietNow && !napping)`；环境注视改为 `(!quietNow && !inside && !dragging && !napping && t < ambientLookUntil)`。
  - **正反实测**：修复后 `actions/nap_gaze_fixed.log`：打盹中鼠标移入/换侧 `gaze at=0.00`、`look: active=0 weight=0.00`，唤醒后恢复 `at=0.55` / `active=1 weight=0.55`；抓帧 `actions/nap_gaze_fixed_sheet.png` 展示清醒跟手→打盹不跟→唤醒恢复。躺睡同链路 `_probe_lie_gaze.py lie_gaze_fixed`：`Lie: on` 后 `at=0.00`、`look active=0`，唤醒后恢复 `at=0.55`、`active=1`；抓帧 `actions/lie_gaze_fixed_sheet.png`。进入睡眠最初约 0.3 s 内原注视权重按既有 6/s 曲线淡出（`nap` 瞬时 0.16、`lie` 0.07 后归零）。
  - **回归**：`_release_e2e.py` 8 场景全部 `exit=0`（`actions/release_e2e_v3529.txt`，`actions_release/summary.json` 更新）。
  - **成品**：壳 `3,777,623 B / 7E08BAC21E04C81A6108E398D40ED23BBF85B91644B8CEF4AF17759DED54C4B6`；`wg3d.dll` 未变 `4,071,156 B / 9563EC14...`；模型未变 `B8D0FB5E...`；演示 GIF 未重录（128 帧 / 7.8 s / `2,699,174 B / 2D0FDF11...`）。
- **说明同步**：`Q版说明.md` 顶部壳 SHA、新增 v3.5.29 小节与已知限制条目；压缩包约 9.28 MB。
- 继续沿用 `v3.5.28-qban` 的转圈/跳跃×漫步暂停、`v3.5.27-qban` 的空投×漫步暂停、`v3.5.26-qban` 的全屏自动隐藏×托盘可见性修复、`v3.5.25-qban` 的启动问好低打扰取消不补发、`v3.5.24-qban` 的打盹时仅成功照顾动作唤醒、`v3.5.23-qban` 的空投坠落途中拒绝打盹/躺睡，以及更早的低打扰/轻养成/Toon 逻辑。

## 本版要点

- 全年龄 Q版 3D 鲸鱼女仆，默认窗口 150×220；模型 35,488 三角 / 28 关节 / 408 morph targets。
- 默认 Toon + 1px 描边；低打扰规则（输入区让位、全屏自动隐藏、托盘免打扰开关）；轻养成与托盘菜单。
- 回归：`_release_e2e.py` 8 场景全部 `exit=0`；`_probe_nap_gaze.py nap_gaze_fixed` 与 `_probe_lie_gaze.py lie_gaze_fixed` 通过。
- `whale_girl_qban.wgm` SHA-256：`B8D0FB5E148B837D21B648310ACE080C9EBF6EF420C857BA059C9136D51FED5D`（未变）
- `whale3d.exe` SHA-256：`7E08BAC21E04C81A6108E398D40ED23BBF85B91644B8CEF4AF17759DED54C4B6`（3,777,623 字节，本版更新）
- `wg3d.dll` SHA-256：`9563EC140E1843DBB0CBED5E70D6A039593B52970F68496122E216E87D098E0C`（4,071,156 字节，0.168.0，本版未变）
- 尾/裙逐三角碰撞门禁 `GATE: PASS`（模型未变沿用）；动作惯性包络审计按尾链 gain=3.0 沿用 `GATE: PASS`（模型/引擎未变；细节见 `Q版说明.md`）。

## 已知限制

- 未签名，SmartScreen 会提示未知发布者。
- 解压/安装路径请使用纯英文或数字；中文路径下 2D 卡面层清单可能加载失败（核心 3D 与启动问好不受影响）。
- 惊讶未加汗滴/震惊符号/镜头抖动，v3.5.15 加强后的瞪眼 + 抬眉 + O 形张嘴 + 壳层短促 squash/回弹在 150×220 下已明显可辨；`surprised` 强度不再列为主打磨项。
- 坐姿/躺睡打盹是关节姿态 + 壳层变换而非动画 clip；v3.5.25 起 4 秒触发点遇免打扰/输入/全屏则取消本次启动问好并写 `Wave: greeting skipped (low-disturb ...)`，解除后不再补发；v3.5.26 起全屏自动隐藏期间点托盘显示/隐藏不会再把 `visible_` 改成 false；v3.5.27 起空投坠落整段暂停自动漫步与环境微动作；v3.5.28 起自动漫步期间点转圈/蹦一下会整段暂停漫步并淡出步态、保持原地，结束后恢复；v3.5.29 起坐姿打盹/躺睡期间鼠标移入或残留环境注视不再让头部跟随，唤醒后恢复；托盘双击隐藏态会短暂显示后再隐藏（最终保持原可见状态）、顶部边缘空投因无坠落空间会立即落地；旋转中再次点转圈仍会从头开始，空投期间点转圈/跳跃仍允许叠加；仅验证 150×220 与 450×660。
- 转圈/跳跃的惯性覆盖引擎现成的 3 条弹簧链（尾巴与左右发束），v3.5.16 起尾链运动增益 `3.0`、发束 `1.0`；**裙体本身没有独立弹簧骨**；惯性由虚拟位移折算，不是真实物理角速度积分；水环/气泡为应用层 2D billboard 粒子。
- 许可：Q版应用层为 PolyForm Noncommercial 1.0.0（source-available，非 OSI 开源）；3D 引擎 `wg3d.dll` 为私有专有组件；角色与美术资产仅限个人非商业使用。历史 `main` 分支为 MIT 归档，不适用于本 Q版包。