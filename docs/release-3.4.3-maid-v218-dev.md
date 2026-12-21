# WhaleGirlPet 3D 女仆测试构建说明（3.4.3-maid-v218-dev）

- 构建日期：2026-12-19（2026-12-20 刷新包内壳与 `wg3d.dll` 后重打包；v309 再次重打包合入 v308 Blink 修复与 v0.153.0 DLL；2026-12-21 v315 合入可选 Toon 描边环境开关；v321 重打包合入 v320 弹簧碰撞体补丁 DLL；v324 重打包合入 v323 肩后双球（v0.156）DLL；v326 重打包合入 v325 加宽肩后球（r0.085→0.092，v0.157）DLL；v327 重打包合入 v325 右肩后球微调（v0.158）DLL；v328 重打包合入 v328 叶片卷发护挡球（v0.159）DLL；v329 重打包合入 v329 右护挡球微调（v0.160）DLL；v330 重打包合入 v330 上卷发护挡球（v0.161）DLL；v331 重打包合入 v331 左上卷发护挡球收紧（v0.162）DLL；v332 重打包合入 v332 下卷发护挡球（v0.163）DLL；v333 重打包合入 v333 右叶护挡球微调（v0.164）DLL；v334 重打包合入 v334 上/前侧双小护挡球（v0.165）DLL；v335 重打包合入 v335 右侧小护挡球微调（v0.166）DLL；v336 重打包合入 v336 右前上护挡球（v0.167）DLL；v337 重打包合入 v337 左前护挡球（v0.168）DLL；v338 重打包合入 v338 左前护挡球微调（v0.169）DLL）
- 资产基线：`whale_girl_b1_maid_v218_relaxedhands`（v218）
- 壳程序：`whale3d.exe` SHA256 `ccb1277e68402f5f27072dfcb4a433f2fd11c8780ddcaddadd9267b113f928c6`（v315 壳：v308 Blink + v311 空投排队修复 + 可选 Toon 描边开关）；`wg3d.dll` 为 v338 弹簧碰撞体补丁（`f5248b46…c912791`，v0.169 微调左前护挡球至 `(+0.09,1.432,-0.005)` r0.062，24 球，静止 0 交叉，五姿态总交叉 5658→5643）
- 定位：**未签名开发测试包**（AppId `WhaleGirlPet3D-Test-MaidV218`，Suffix `-maid-v218-dev`），用于内部验收，不等同正式生产发布包。

## 1. 校验和

| 文件 | 大小 | SHA256 |
|---|---|---|
| `WhaleGirlPet-Setup-3.4.3-maid-v218-dev.exe` | 12,064,878 B | `c1f14f72d894c6fd151fbc9ec299e140ad008bc633f7df4a969dfdc0e4d663e6` |
| `whale3d-maid-v218-dev.zip` | 11,903,414 B | `f50ae19c0220321806a74847b6a7e57f311c75c2f685ecf0d78df311d8fced0a`（32 条目） |
| `3d/assets/models/whale_girl_b1_maid_v218_relaxedhands.vrm` | 12,814,212 B | `2f3fe070fab3565fcdb1bc02634e3047694f306722dd803a108176b458e9d394` |
| `3d/assets/models/whale_girl_b1_maid_v218_relaxedhands.wgm` | 3,763,915 B | `7ec74a39d68a6b02f6bb13db4f63061e8bd33dc95d67934a9c8594dfad38beef` |

安装包同目录 `WhaleGirlPet-Setup-3.4.3-maid-v218-dev.exe.sha256` 侧车内容与实算一致。PowerShell 校验示例：

```powershell
Get-FileHash .\WhaleGirlPet-Setup-3.4.3-maid-v218-dev.exe -Algorithm SHA256
# 应为 c1f14f72d894c6fd151fbc9ec299e140ad008bc633f7df4a969dfdc0e4d663e6
```

## 2. 本版要点

- 资产沿用 v218：在 v215 fingerrig 基础上把双手 24 根手指骨预旋 6° / 20° / 14°（累计约 40°，朝掌心内收），自然微卷 rest 手势直接烘进资产；不改顶点、UV、材质槽、关节数、弹簧数、morph 数。
- 资产硬约束保持不变：`meshes=15 prims=31 tris=119661 joints=188 morphs=95`；物理弹簧 36 条；manifest 3680 条。
- 发布观感：壳层 `applyReleaseToon()` 为亮色 2-band Toon（shadow 0.10 / rim 0.20 / faceLift 0.95 / 无描边），`WHALE3D_TOON=0` 可退回 Standard 对照。
- 认知链与动作：ASR→LLM→TTS→UDP 情绪总线、口型 RMS、ARKit 表情、8 链手指 IK 均沿用既有已验证版本。
- 运行侧摸头手势：2026-12-20 刷新包合入 v248–v270 壳补丁（私有仓 `d2e71d3`），点击头饰/头部触发右臂抬至头饰左缘 + 四指 IK 收拢，约 1.5 s 回落；chibi 回退 `UpperArm.R`；`wg3d.dll` 同步 v0.153.0。v309 重打包合入 v308 ARKit Blink 壳层修复（`40d99ca`）。v324 重打包合入 v323 引擎 DLL（`1bd0b67`）：fallback 实际命中 15 球（含左右上臂 r0.085 肩后双球），发×衣片总交叉静止 885→707、转头 1449→1347 / 2239→1958 / 1449→1338 / 1676→1554。v326 重打包合入 v325 引擎 DLL（`9156c86`）：肩后双球半径 0.085→0.092，总交叉静止 885→490、`head_Y±20°/±30°` 1347 / 1894 / 1324 / 1554（较 v320 降 7.0%–15.4%）。v327 重打包合入 v325 引擎 DLL（`f570c3d`）：右肩后球由局部 `(0,-0.02,-0.04)` r0.092 微调为 `(0.00964,-0.01356,-0.03953)` r0.088（左肩保持 r0.092）；同一离线全 pairs 脚本复算 5 姿态总交叉 488/1353/1896/1335/1548 → 451/1315/1807/1315/1546（每姿态均不高于 r0.092），最大顶点位移增幅 ≤4.5 mm、平均位移增幅 ≤0.9 mm。v328 重打包合入 v328 引擎 DLL（`b041887`）：左右上臂各新增 r0.034 叶片卷发护挡球（世界 `(±0.19,1.33,-0.12)`，局部 `(±0.06436,0.08144,-0.09453)`），实际命中球 15→17；5 姿态总交叉 451/1315/1807/1315/1546 → 334/1315/1807/1315/1546（静止 −117 对 / −25.9%，转头四档不变），最大顶点位移与 rB 持平、静止均值再降 0.3 mm。v329 重打包合入 v329 引擎 DLL（`6757c0c`）：仅右臂护挡球世界中心由 `(-0.19,1.33,-0.12)` 移至 `(-0.19,1.32,-0.13)`（局部 `(-0.07436,0.08144,-0.10453)`，r0.034 不变；左臂不动）；5 姿态总交叉 334/1315/1807/1315/1546 → 294/1315/1799/1315/1546（静止 −40 对 / −12.0%，`headY+30` −8 对），最大顶点位移 3.72/2.97/4.00/1.64/1.19 cm（单姿态峰值增幅 ≤4.5 mm）、均值 0.87/0.77/0.63/0.43/0.35 cm（静止 +0.2 mm）。v330 重打包合入 v330 引擎 DLL（`6a824cc`）：左叶片护挡球改为世界 `(+0.19,1.32,-0.12)` r0.037（局部 `(0.07436,0.08144,-0.09453)`），并新增左右上臂上卷发护挡球各一枚（LeftArm `(+0.17,1.40,-0.14)` r0.048 / `(-0.005643,0.061444,-0.114528)`；RightArm `(-0.16,1.40,-0.13)` r0.044 / `(0.005643,0.051444,-0.104528)`），实际 19 球；5 姿态总交叉 294/1315/1799/1315/1546 → 216/1315/1779/1315/1546（静止 −78 对 / −26.5%，`headY+30` −20 对，合计 −98 对），最大顶点位移 3.73/2.97/3.68/1.64/1.19 cm（静止 +0.1 mm、`headY+30` −3.2 mm）、均值 0.92/0.77/0.48/0.43/0.35 cm（静止 +0.5 mm、`headY+30` −1.5 mm）。v331 重打包合入 v331 引擎 DLL（`988bf2d`，v0.162）：仅把左上卷发护挡球由世界 `(+0.17,1.40,-0.14)` r0.048 收紧为 `(+0.165,1.40,-0.11)` r0.052（局部 `(-0.005643,0.056444,-0.084528)`，其余 18 球不动）；5 姿态总交叉 216/1315/1779/1315/1546 → 151/1315/1779/1315/1546（静止 −65 对 / −30.1%，四档转头不变；相对 v327 rB 451 基线静止 −66.5%），最大顶点位移 3.73/2.97/3.68/1.64/1.19 cm 完全持平、均值 0.97/0.77/0.48/0.43/0.35 cm（静止 +0.5 mm，≤0.9 mm 口径）。v332 重打包合入 v332 引擎 DLL（`b2ad8aa`，v0.163）：在 RightArm 新增一枚下卷发护挡球，世界中心 `(-0.20, 1.325, -0.12)` r0.036（局部 `(-0.069357, 0.091444, -0.094528)`），其余 19 球不动，实际命中 20 球；同一离线全 pairs 脚本复算 5 姿态总交叉 151/1315/1779/1315/1546 → 129/1315/1779/1315/1546（静止 −22 对 / −14.6%，四档转头不变；相对 v327 rB 451 基线静止 −322 对 / −71.4%），最大顶点位移 3.73/2.97/3.68/1.64/1.19 → 4.07/2.97/3.68/1.64/1.19 cm（静止 +3.4 mm ≤4.5 mm）、均值 0.97/0.77/0.48/0.43/0.35 → 0.98/0.77/0.48/0.43/0.35 cm（静止 +0.1 mm ≤0.9 mm）。v333 重打包合入 v333 引擎 DLL（`4d02b70`，v0.164）：仅将右叶护挡球由世界 `(-0.19, 1.32, -0.13)` r0.034 调至 `(-0.20, 1.32, -0.12)` r0.042（局部 `(-0.074357, 0.091444, -0.094528)`），其余 19 球不动，实际命中仍为 20 球；同一离线全 pairs 脚本复算 5 姿态总交叉 6084→6060（静止 129→105，−24 对 / −18.6%，pushes 41→40，四档转头完全不变；相对 v327 rB 451 基线静止 −346 对 / −76.7%），静止峰值 4.065→4.504 cm（+4.39 mm ≤4.5 mm）、均值 0.979→0.994 cm（+0.15 mm ≤0.9 mm），四档转头位移与交叉数均与 v332 完全一致；真实可见窗口 5 场景 A/B 抓帧目视无异常、启动日志 `20 spheres`。v334 重打包合入 v334 引擎 DLL（`210a54c`，v0.165）：在 LeftArm 与 RightArm 各新增一枚上/前侧小护挡球，LeftArm 世界 `(+0.12, 1.49, -0.09)` r0.040（局部 `(-0.095643, 0.011444, -0.064528)`）、RightArm 世界 `(-0.19, 1.30, -0.09)` r0.028（局部 `(-0.094357, 0.081444, -0.064528)`），其余 20 球不动，实际命中 22 球；同一离线全 pairs 脚本复算 5 姿态总交叉 6060→5969（静止 105→14，−91 对 / −86.7%，pushes 40→44，四档转头总交叉完全不变；相对 v327 rB 451 基线静止 −437 对 / −96.9%），静止峰值 4.5044→4.9200 cm（+4.16 mm ≤4.5 mm）、均值 0.9944→1.0400 cm（+0.46 mm ≤0.9 mm），worst 0.0427→0.0321 m，四档转头交叉数与位移均与 v333 一致；真实可见窗口 5 场景 A/B 抓帧目视无异常、启动日志 `22 spheres`。v335 重打包合入 v335 引擎 DLL（`b48eddf`，v0.166）：仅将右侧小护挡球由世界 `(-0.19, 1.30, -0.09)` r0.028 微调至 `(-0.20, 1.30, -0.10)` r0.032（局部 `(-0.094357, 0.091444, -0.074528)`），其余 21 球不动，实际命中仍为 22 球；同一离线全 pairs 脚本复算 5 姿态总交叉 5969→5955（静止 14→0，−14 对 / −100%，pushes 仍然 44，四档转头总交叉完全不变；相对 v327 rB 451 基线静止 −451 对 / −100%），静止峰值 4.9200→5.0000 cm（+0.80 mm ≤4.5 mm）、均值 1.0400 cm 不变（+0.00 mm ≤0.9 mm），worst 0.0321 m 不变，>5 mm 顶点仍 4135；真实可见窗口 5 场景 A/B 抓帧目视无异常、启动日志 `22 spheres`。
v336 重打包合入 v336 引擎 DLL（`a4e98ae`，v0.167）：新增 RightArm 前上护挡球，世界 `(-0.09, 1.43, -0.03)` r0.070（局部 `0.035643, -0.018556, -0.004528`），其余 22 球不动，实际命中 23 球；同一离线全 pairs 脚本复算：静止仍 0 交叉（pushes 44→45、峰值 5.00 cm 与均值 1.04 cm 不变、>5 mm 顶点 4135→4146），`headY+20` 1315→1212（−103）、`headY+30` 1779→1624（−155），五姿态总交叉 5955→5697（−258）；全部姿态最大位移不变，均值增幅 +0.0 / +0.6 / +0.8 / +0.1 / +0.0 mm 均 ≤0.9 mm；真实可见窗口 5 场景 A/B 抓帧目视无异常、启动日志 `23 spheres`。
v337 重打包合入 v337 引擎 DLL（`a572826`，v0.168）：新增 LeftArm 前上护挡球，世界 `(+0.09, 1.43, 0.00)` r0.062（局部 `-0.035644, -0.018556, 0.025472`），其余 23 球不动，实际命中 24 球；同一离线全 pairs 脚本复算：静止仍 0 交叉（pushes 45→49、峰值 5.00 cm 与均值 1.04 cm 不变、worst 0.0321→0.0325 m、>5 mm 顶点 4146 不变），`headY-20` 1315 不变、`headY-30` 1546→1507（−39，−2.5%），五姿态总交叉 5697→5658（−39）；`headY-30` 峰值 1.19→1.26 cm（+0.7 mm）、均值 0.35→0.39 cm（+0.4 mm）、worst 0.0403 m 不变，`headY+20` worst 0.0317→0.0339 m、均值不变，全部姿态峰值/均值增幅 ≤4.5 mm / ≤0.9 mm；真实可见窗口 5 场景 A/B 抓帧目视无异常、启动日志 `24 spheres`。
v338 重打包合入 v338 引擎 DLL（`501fb7a`，v0.169）：将 LeftArm 前上护挡球微调至世界 `(+0.09, 1.432, -0.005)` r0.062（局部 `-0.037644, -0.018556, 0.020472`），球数仍 24；离线五姿态总交叉 5658→5643（−15；`headY-20` 1309 不变、`headY-30` 1507→1498），静止仍 0 交叉（pushes 47、worst 0.0321 m），`headY-30` 峰值 1.19→1.41 cm（+2.2 mm）、均值 0.35→0.41 cm（+0.6 mm）；真实可见窗口 5 场景 A/B 动态 push 相对 v337 下降（idle 1097→1062、gazeR 1060→832、gazeL 1086→1030、drag 1028→1016），idle/gazeR/gazeL/drag worst 0.0159–0.016→0.0148 m，抓帧目视无异常、启动日志 `24 spheres`。

## 3. 已完成的验收（证据索引）

| 项 | 结果 | 台账/证据 |
|---|---|---|
| VRM lint | `meshes=15 prims=31 tris=119661 joints=188 morphs=95 \| OK` | 节 232 / v227 |
| asset_guard | 扫描 3678 / manifest 3680 / 黑名单 30 / 感知哈希 28 → OK | 节 232 / v227 |
| 16 机位差分 vs v215 | TOTAL 1260 px（仅手部相关机位变化，其余 11 机位 0） | 节 232，`build/route_b/v218_*` |
| UDP 四情绪实收 | happy / surprised / sad / neutral 全收（48124） | 节 232，`v218_udp.log` |
| 性能 | idle 66.6–70.9 fps，walk 65.4–74.0 fps，p50 1.27–1.86 ms，hitch 1 | 节 232，`v218_perf_*.json` |
| idle/walk 尾×裙穿模 | 动态新增交叉 0/120 | 节 234，v220 |
| 全身衣片/发肩动态穿模 | 尾×m6p0 恒 55、独立新增 0；发肩静态贴合未恶化 | 节 235，v221 |
| 强拖拽抖动（30–240 px） | 尾×m6p0 恒 55、独立新增 0；发×衣片肩峰值 952–990 后饱和 | 节 238–239，v224/v225 |
| 发肩静态接触定位 | 后颈隐藏接触 65 对 + 前侧长发束贴衣 885 对（仅占肩区头发顶点 2.8%） | 节 240，v226 |
| 安装包 | 静默安装/卸载 exit 0；包内 headless exit 0；包内 0 号机位 vs v218_0 diff=0 | 节 233，v219 |
| 发布候选 QA | 12/12 PASS（哈希、lint、manifest、zip、壳、侧车、guard 全一致） | 节 241，v227 |
| 刷新包冒烟（v294 历史） | 静默安装/卸载 exit 0；包内壳 `e86551b0…74c7b` + `wg3d.dll` v0.152.0；headless 0 号机位 vs `v218_0.png` diff>30=0 px；安装副本可见窗口点击 `(210,60)` 摸头链全就绪 | 节 309，`build/route_b/v294_release_refresh/` |
| v309 重打包（v308 壳 + 0.153.0） | 生产包与 dev 包均静默安装/卸载 exit 0、安装后 exe/dll/wgm 哈希一致；生产包安装副本真实托盘 E2E `BLINK_FIX_OK`（12/12，Blink `eye_cyan` 24→0，Open 22、Auto 24） | 节 321，`build/route_b/v309_release_refresh/` |
| chibi v47 托盘/设置复验（v310） | 托盘 `CHIBI_TRAY_OK` 12/12（表情/动画子菜单、隐藏/托盘左键恢复、退出），纯白眼像素 `eye_white` 基线 32→Blink 0→Open 38；设置窗 `CHIBI_SETTINGS_OK` 8/8（Blink `eye_pupil` 14→5，Open 32） | 节 322，`build/route_b/v310_chibi_tray/` |
| v312 重打包与安装副本回归 | 包内 `whale3d.exe` `f5eb30d2…949822f`（v311）与 `wg3d.dll` `df7b1004…0adbf`；生产包/dev 包静默安装/卸载 exit 0、哈希一致；安装副本 `BLINK_FIX_OK`（12/12）+ `DROPIN_QUEUE_OK`（两次空投排队与落地） | 节 324，`build/route_b/v312_release_refresh/` |
| chibi 漫步中拖拽（v313） | `WHALE3D_WANDER_SPEED=24`：拖拽身体命中 `Chest kind=body`、位移 `(-140,-90)`、按住漂移 `(0,0)`、松开恢复 `+33 px`；行走中点击头部 `Head(proximity)` → `UpperArm.R ready`、`no usable=0`，exit 0 | 节 325，`build/route_b/v313_chibi_wander_drag/` |
| chibi 下落抓取取消 + 双空投排队（v314） | 下落中真实抓取 → `drop: cancelled`，抓后无落地/压缩；松手后连续两次托盘 1015 → `from=3/landed=2/squash=2/cancelled=1`，回到拖拽后位置，exit 0 | 节 326，`build/route_b/v314_chibi_drag_dropin/` |
| Toon 描边开关壳层 A/B（v315） | 新增 `WHALE3D_TOON_OUTLINE_PX` 可选环境开关（默认 0 关闭）；四档可见窗口抓帧 std/toon0/toon_px1/toon_px2，默认无 outline pass，1–2 px 描边有黑边噪点，发布默认保持无描边 | 节 327，`build/route_b/v315_toon_outline/` |
| v315 安装副本双回归（v316） | 生产包安装副本 Blink 托盘/设置 `BLINK_FIX_OK` 12/12 + 空投排队 `DROPIN_QUEUE_OK`，exit 0 无残留 | 节 328，`build/route_b/v316_installed_v315/` |
| v321 重打包（v320 DLL） | 包内 `wg3d.dll` `96f0da9a…f68b6a`、`whale3d.exe` `ccb1277e…f928c6`、`whale_girl.wgm` `0ef77d6a…e52975` 一致；安装副本日志 `Spring colliders: 13 spheres (expanded humanoid fallback)`、119,661 tris、`outlinePx=0.00`；`BLINK_FIX_OK` 12/12 + `DROPIN_QUEUE_OK`，exit 0 无残留 | 节 333，`build/route_b/v321_repack_v320/` |
| v324 重打包（v323 DLL） | 包内 `wg3d.dll` `6ff7cf34…28b6`、`whale3d.exe` `ccb1277e…f928c6`、`whale_girl.wgm` `0ef77d6a…e52975` 一致；安装副本日志 `Spring colliders: 15 spheres (expanded humanoid fallback)`、119,661 tris、`outlinePx=0.00`；`BLINK_FIX_OK` 12/12 + `DROPIN_QUEUE_OK`，exit 0 无残留；dev 安装/卸载 exit 0 | 节 335–336，`build/route_b/v324_release_v323/` |
| v326 重打包（v325 DLL） | 包内 `wg3d.dll` `0b3bde4a…1555`、`whale3d.exe` `ccb1277e…f928c6`、`whale_girl.wgm` `0ef77d6a…e52975` 一致；安装副本日志 `Spring colliders: 15 spheres (expanded humanoid fallback)`、119,661 tris、`outlinePx=0.00`；`BLINK_FIX_OK` 12/12 + `DROPIN_QUEUE_OK`，exit 0 无残留；dev 安装/卸载 exit 0 | 节 337–338，`build/route_b/v326_release_v325/` |
| v327 重打包（右肩后球 v0.158 微调 DLL） | 包内 `wg3d.dll` `74cd0208…54c2`、`whale3d.exe` `ccb1277e…f928c6`、`whale_girl.wgm` `0ef77d6a…e52975` 一致；安装副本日志 `Spring colliders: 15 spheres (expanded humanoid fallback)`、119,661 tris、`outlinePx=0.00`；`BLINK_FIX_OK` 12/12 + `DROPIN_QUEUE_OK`，exit 0 无残留；dev 安装/卸载 exit 0 | 节 339，`build/route_b/v327_shoulder_rb/` |
| v328 重打包（叶片卷发护挡球 v0.159 DLL） | 包内 `wg3d.dll` `48badb24…a6b5`、`whale3d.exe` `ccb1277e…f928c6`、`whale_girl.wgm` `0ef77d6a…e52975` 一致；安装副本日志 `Spring colliders: 17 spheres (expanded humanoid fallback)`、119,661 tris、`outlinePx=0.00`；`BLINK_FIX_OK` 12/12 + `DROPIN_QUEUE_OK`，exit 0 无残留；dev 安装/卸载 exit 0 | 节 340，`build/route_b/v328_leaf_guard/` |
| v329 重打包（右护挡球 v0.160 微调 DLL） | 包内 `wg3d.dll` `76e5e802…10e6`、`whale3d.exe` `ccb1277e…f928c6`、`whale_girl.wgm` `0ef77d6a…e52975` 一致；安装副本日志 `Spring colliders: 17 spheres (expanded humanoid fallback)`、119,661 tris、`outlinePx=0.00`；`BLINK_FIX_OK` 12/12 + `DROPIN_QUEUE_OK`，exit 0 无残留；dev 安装/卸载 exit 0 | 节 341，`build/route_b/v329_right_leaf_asym/` |
| v330 重打包（v0.161 上卷发护挡球 DLL） | 包内 `wg3d.dll` `efb35ba9…67c5`、`whale3d.exe` `ccb1277e…f928c6`、`whale_girl.wgm` `0ef77d6a…e52975` 一致；安装副本日志 `Spring colliders: 19 spheres (expanded humanoid fallback)`、119,661 tris、`outlinePx=0.00`；`BLINK_FIX_OK` 12/12 + `DROPIN_QUEUE_OK`，exit 0 无残留；dev 安装/卸载 exit 0 | 节 342，`build/route_b/v330_upper_guards/` |
| v332 重打包（v0.163 下卷发护挡球 DLL） | 包内 `wg3d.dll` `ab36f785…e0ac`、`whale3d.exe` `ccb1277e…f928c6`、`whale_girl.wgm` `0ef77d6a…e52975` 一致；安装副本日志 `Spring colliders: 20 spheres (expanded humanoid fallback)`、119,661 tris、`outlinePx=0.00`；`BLINK_FIX_OK` 12/12 + `DROPIN_QUEUE_OK`，exit 0 无残留；dev 安装/卸载 exit 0 | 节 344，`build/route_b/v332_tight_right/` |
| v333 重打包（v0.164 右叶护挡球 DLL） | 包内 `wg3d.dll` `bd038cc3…88c2`、`whale3d.exe` `ccb1277e…f928c6`、`whale_girl.wgm` `0ef77d6a…e52975` 一致；工作树与安装副本日志 `Spring colliders: 20 spheres (expanded humanoid fallback)`、119,661 tris、`outlinePx=0.00`；`BLINK_FIX_OK` 12/12 + `DROPIN_QUEUE_OK`，exit 0 无残留；dev 安装/卸载 exit 0 | 节 345，`build/route_b/v333_next/` |
| v334 重打包（v0.165 双小护挡球 DLL） | 包内 `wg3d.dll` `dc1218ea…79f60d`、`whale3d.exe` `ccb1277e…f928c6`、`whale_girl.wgm` `0ef77d6a…e52975` 一致；工作树与安装副本日志 `Spring colliders: 22 spheres (expanded humanoid fallback)`、119,661 tris、`outlinePx=0.00`；`BLINK_FIX_OK` 12/12 + `DROPIN_QUEUE_OK`，exit 0 无残留；dev 安装/卸载 exit 0 | 节 346，`build/route_b/v334_next/` |
| v335 重打包（v0.166 右小护挡球微调 DLL） | 包内 `wg3d.dll` `cc3ee4d3…e868ce`、`whale3d.exe` `ccb1277e…f928c6`、`whale_girl.wgm` `0ef77d6a…e52975` 一致；工作树与安装副本日志 `Spring colliders: 22 spheres (expanded humanoid fallback)`、119,661 tris、`outlinePx=0.00`；`BLINK_FIX_OK` 12/12 + `DROPIN_QUEUE_OK`，exit 0 无残留（恢复窗口单击改为最多 3 次尝试后通过）；dev 安装/卸载 exit 0 | 节 347，`build/route_b/v335_next/` |
| v338 重打包（v0.169 左前护挡球微调 DLL） | 包内 `wg3d.dll` `f5248b46…c912791`、`whale3d.exe` `ccb1277e…f928c6`、`whale_girl.wgm` `0ef77d6a…e52975` 一致；工作树与安装副本日志 `Spring colliders: 24 spheres (expanded humanoid fallback)`、119,661 tris、`outlinePx=0.00`；`BLINK_FIX_OK 12/12` + `DROPIN_QUEUE_OK`，exit 0 无残留；dev 安装/卸载 exit 0 | 节 350，`build/route_b/v338_next/` |
| v337 重打包（v0.168 左前护挡球 DLL） | 包内 `wg3d.dll` `54c477a1…3b9d5`、`whale3d.exe` `ccb1277e…f928c6`、`whale_girl.wgm` `0ef77d6a…e52975` 一致；工作树与安装副本日志 `Spring colliders: 24 spheres (expanded humanoid fallback)`、119,661 tris、`outlinePx=0.00`；`BLINK_FIX_OK 12/12` + `DROPIN_QUEUE_OK`，exit 0 无残留；dev 安装/卸载 exit 0 | 节 349，`build/route_b/v337_next/` |
| v336 重打包（v0.167 右前上护挡球 DLL） | 包内 `wg3d.dll` `dbb68f67…f6f01e80`、`whale3d.exe` `ccb1277e…f928c6`、`whale_girl.wgm` `0ef77d6a…e52975` 一致；工作树与安装副本日志 `Spring colliders: 23 spheres (expanded humanoid fallback)`、119,661 tris、`outlinePx=0.00`；`BLINK_FIX_OK` 12/12 + `DROPIN_QUEUE_OK`，exit 0 无残留；dev 安装/卸载 exit 0 | 节 348，`build/route_b/v336_next/` |

## 4. 已知限制（如实说明）

- 安装包未签名（SignPath 申请被拒），首次运行可能触发 SmartScreen；请先按上表校验 SHA256。
- 前侧长发束与女仆装前胸/肩线为模型自带贴合（v338 左前护挡球微调 v0.169 后静止仍 0 对交叉，五姿态总交叉 5658→5643（−15，headY-30 −9）；v337 左前护挡球 v0.168 后静止仍 0 对交叉，五姿态总交叉 5697→5658（−39，headY-30 −39）；v336 右前上护挡球 v0.167 后静止仍 0 对交叉，转头总交叉 5955→5697（−258，headY+20 −103、headY+30 −155）；v335 右侧小护挡球 v0.166 后静止 0 对交叉；v334 上/前双小护挡球 v0.165 为 14 对，v333 右叶护挡球 v0.164 为 105 对，v331 左上卷发护挡球收紧 v0.162 为 151 对，v330 上卷发护挡球 v0.161 为 216 对，v329 右护挡球微调 v0.160 为 294 对，v328 叶片卷发护挡球 v0.159 为 334 对，v327 右肩后球 v0.158 微调为 451 对，v325 r0.092 为 490 对旧口径、同脚本复算 488 对，v323 r0.085 为 707 对，v320 静态 885 对，约占头发 1.6% 顶点），属造型层叠，不计划用局部推点硬清零；极端甩窗时会有有限滑动换对（峰值约 +10%），尾×衣片始终零新增。
- 身体大角度急摆已有离线 LBS 上界扫描（台账节 254）；引擎内实时大角度急摆仍无逐帧碰撞体定量，且 self 采样路径跳过 `applyNodeRotationOverrides()`（`usesOzz=0`），需私有仓修引擎后再补测。
- 拇指 6 根骨仍零权重（拇指为 61v 凸起、无独立指管）；运行侧手势已接入摸头（右臂 + 四指 IK），其他手势/双手互动尚未接入。
- 许可口径：公开 `main` 分支为 MIT 历史归档，3D 引擎源码在私有仓、后续版本为 PolyForm Noncommercial；B 类署名/演示素材核准前不入公开仓。


