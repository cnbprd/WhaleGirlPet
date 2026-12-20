# win-shell 手势/QA 补丁集（v248–v270）

适用对象：私有仓 `F:\whale3d\WhaleGirl3DEngine` 的 `hosts/win-shell/main.cpp`（基线 `main.cpp` 未改动状态）。v293 已获 owner 授权应用到私有仓并重编真实壳（私有仓 commit `d2e71d3`，`origin/main` 同步）；v294 已把新壳重打进 `v3.4.3-test` 刷新包。本目录保留补丁原文与验证证据供审计/回滚。

## 补丁清单

| 顺序 | 文件 | 大小 / SHA256 | 作用 |
|---|---|---|---|
| 1 | `v248-shell-wave-endbone.patch` | 633 B / `2c1d99fb…bacc6` | `kRigs` 右臂端骨 `RightHand` → `J_Bip_R_Hand`，修复 pat/wave 链 `setTwoBoneIK` 返回 0 |
| 2 | `v251-shell-pat-fingers.patch` | 6,901 B / `e8dbafa6…2c985` | pat 时给右手 Index/Middle/Ring/Little 4 指装两骨 IK、按当前手架算方向，结束先淡出再释放 |
| 3 | `v254-shell-wave-trace-names.patch` | 1,028 B / `ca82d881…ae3a1` | `WHALE3D_WAVE_TRACE` 采样 `projectJoint/jointPosition` 骨名改为 `J_Bip_R_Hand` |
| 4 | `v255-shell-ik-probe-bip-chains.patch` | 957 B / `37826a77…170c3f` | `WHALE3D_IK_PROBE` 候选表追加 5 条 VRM humanoid 链（armBip/armLBip/shoulderBip/legRBip/legLBip） |
| 5 | `v262-shell-wave-weight-once.patch` | 1,785 B / `d8af00f4cb33c9751490b1136b3bb0840a7ab742fe893581a55a64c57869e6d0` | 修复 pat 每帧重置 `setTwoBoneIKWeight("wave",1.0,0.25)` 导致权重渐进爬升/手位不到目标：加 `waveWeightStarted`，每次安装只启动一次淡入 |
| 合集（旧） | `whale3d-shell-v248-v255-cumulative.patch` | 8,919 B / `f0c22ed0…731d9e` | v248→v251→v254→v255，4 条合并 |
| 合集（历史） | `whale3d-shell-v248-v262-cumulative.patch` | 9,277 B / `09ccd52a21f71e74def5001d075e21f8ccf14ed07ded46ba4bc97695d86e310f` | v248→v251→v254→v255→v262，5 条合并 |
| 6 | `v263-shell-pat-target-near-head.patch` | 1,181 B / `226c9d47fa80136a97ea66f54312671e0f93a1ccd0eb5afb75e6fa703de18269` | 把 pat 目标从“头侧远端”调到“头饰左侧”：outX 0.62→0.43（clamp 0.14–0.30）、y +0.14→+0.19、z +0.08→+0.09 |
| 合集（旧） | `whale3d-shell-v248-v263-cumulative.patch` | 10,297 B / `fd8af19d937d3d6a2bc0535303d70d2059b6cb524afa9d91a8baae4838af5e3b` | v248→v251→v254→v255→v262→v263，6 条合并 |
| 7 | `v270-shell-head-click-fallback.patch` | 2,730 B / `ade08f181a223f1c4a18ab8ab11af84fbb73a9cd6bc17a192f5d92deedaf5cc7` | 点击未命中关节球时，若 NDC 落在 Head 投影椭圆（rx 0.30；向上 ry 0.26 / 向下 ry 0.10 非对称）内，按 `Head(proximity)` 判 head 并触发摸头；修复头饰顶部 y=50–70 点不到，同时避免 chibi 胸/围裙区误触发 |
| 合集（最新） | `whale3d-shell-v248-v270-cumulative.patch` | 12,696 B / `543a13851844ef350966041ead1ae50cb2bbe2a0f0d0715784cfb66f28b7d4d2` | 上述 7 条合并，1 file changed / 119 insertions / 12 deletions |

## 应用方式（二选一）

逐条（顺序固定）：
```powershell
git -C F:\whale3d\WhaleGirl3DEngine apply F:\WhaleGirlPet\docs\patches\v248-shell-wave-endbone.patch
git -C F:\whale3d\WhaleGirl3DEngine apply F:\WhaleGirlPet\docs\patches\v251-shell-pat-fingers.patch
git -C F:\whale3d\WhaleGirl3DEngine apply F:\WhaleGirlPet\docs\patches\v254-shell-wave-trace-names.patch
git -C F:\whale3d\WhaleGirl3DEngine apply F:\WhaleGirlPet\docs\patches\v255-shell-ik-probe-bip-chains.patch
git -C F:\whale3d\WhaleGirl3DEngine apply F:\WhaleGirlPet\docs\patches\v262-shell-wave-weight-once.patch
git -C F:\whale3d\WhaleGirl3DEngine apply F:\WhaleGirlPet\docs\patches\v263-shell-pat-target-near-head.patch
git -C F:\whale3d\WhaleGirl3DEngine apply F:\WhaleGirlPet\docs\patches\v270-shell-head-click-fallback.patch
```
或一次应用最新合集：
```powershell
git -C F:\whale3d\WhaleGirl3DEngine apply F:\WhaleGirlPet\docs\patches\whale3d-shell-v248-v270-cumulative.patch
```

## 验证口径

- 一键校验（只读）：`pwsh -File F:\WhaleGirlPet\docs\patches\verify_patch_chain.ps1`（可加 `-BaseRepo <私有仓路径>`）；自动核对补丁/合集 SHA256、临时目录合集与逐条应用结果一致、私有仓 `main.cpp` 未改动及 `git apply --check`。v287 实测输出 `VERIFY OK`。
- 回滚校验（v291）：在临时副本 `git apply -R` 最新合集返回 0，`main.cpp` 恢复为私有基线 SHA256 `94A02BEAE793644CA25F0C803B550705A8720E90F6416AF511FC2C5E095825B4`（`restored_exact=True`）。

- 最新合集（v248–v270）对私有基线 `main.cpp` 只读 `git apply --check` 返回 0（`applycheck_v270c` 实测 `apply=0`；对私有仓直接 `git -C F:\whale3d\WhaleGirl3DEngine apply --check` 返回 0，且 `hosts/win-shell/main.cpp` 工作树状态为空）；旧合集 `v248–v263` 对已含 v270 的结果再应用返回 1，说明合集已包含 v270。`applycheck_seq270c` 按顺序逐条应用 7 个补丁全部 `rc=0`，结果文件 SHA256 `88CA5F9A4330910C1BA36020070A444E438D681C9F4740768C9156B1B02B7396` 与合集 v270 应用结果完全一致。
- 编译与实跑在公开仓 `build/route_b/shellsrc_v270` / `shellsrc_*` 临时副本完成（stage-0.133.0 只读 SDK + 公开 w64devkit）；实跑使用隐藏窗口 harness（额外 `hidden=true` + 合成点击等钩子，**不属于补丁**）。真实桌面窗口交互 E2E 已于 v293 完成（见下文「真实可见窗口 E2E 实测」）。
- 干净重建（v290）：完整复制私有 `hosts/win-shell` 到 `build/route_b/v290_clean`，应用最新合集后结果 `main.cpp` SHA256 与上项一致；用副本 `build.ps1` + w64devkit + stage-0.133.0 在 `build/route_b/v290_build` 全新 CMake/Ninja 编译成功（exit 0，10 个 target 含 RC 与链接），`--headless --duration=1.0` 加载 adult v218 exit 0（`gl_error=0x0`、`center_alpha=255`）。日志 `build/route_b/v290_clean_build.log` / `v290_clean_headless.log`。
- 台账节 261/264/267/268/269/275/276/277/278/279/282/283 有每步原始日志摘要；v294 起公开 Pre-release `v3.4.3-test` 的刷新包已包含这些补丁（`whale3d.exe` `E86551B0…4C7B` + `wg3d.dll` v0.152.0，见台账节 309）。

## 已验证证据（临时副本）

- **编译**：v248→v251→v254→v255 顺序源码 `shellbuild_v255` 构建 0；再加 v262 后 `shellbuild_v262` 构建 0。
- **pat 实跑（v262 前）**：虚拟窗口 harness 2.2 s：`Wave: chain RightArm ready`、`Wave: finger chains 4/4 ready`、`fixed-step ticks=65`，exit 0。
- **v262 权重修复前后 trace（2.2 s，帧 20/58）**：
  - 修复前：`wave_left=0.23 hand=1 (-0.427,0.602) pos=1 (-0.300,1.507,0.036) elbow=(-0.313,1.295,0.006)`（未到目标 y=1.649，低约 142 mm）。
  - 修复后：`wave_left=0.23 hand=1 (-0.407,0.744) pos=1 (-0.284,1.649,0.055) elbow=(-0.330,1.446,0.006)`（手位与目标完全一致）；释放后 `pos=1 (-0.354,1.026,-0.019)`。
  - 像素差（RGB 和>12）：前后 pat 帧 4,386 px；修复后 pat vs 释放 21,015 px；bbox (62,12)-(335,386)。
- **IK probe**：`WHALE3D_IK_PROBE=1` 下 5 条新候选全部 `chain=1 rootPos=1`；旧 8 条仍 0（保留对照）。
- **LookAt**：`WHALE3D_FORCE_GAZE=1` 时 `setLookAt("Head")` 返回 `active=1`、`jointAxis=1`，引擎有 Head 别名，无需改骨名。
- **v263 目标调近（2.2 s harness）**：`Wave: chain RightArm ready target=(-0.200,1.699,0.065)`；帧 20 trace `pos=1 (-0.200,1.699,0.065) elbow=(-0.298,1.517,0.007)`、`hand=1 (-0.288,0.795)`；释放后 `pos=1 (-0.354,1.026,-0.019)`；`shellbuild_v263` 构建 0。
- **v263 重复 pat 20 s 长跑**：10 轮 `RightArm ready` + `finger chains 4/4 ready`；`no usable` 0、`finger frame unavailable` 0；目标首轮 `(-0.200,1.699,0.065)`、末轮 `(-0.200,1.697,0.050)`；第 2 轮手位 `(-0.201,1.698,0.054)`，释放 `(-0.354,1.030,-0.028)`；`ticks=599 elapsed=19.9667`，最低 `fps=29.9`，exit 0。
- **v262 重复 pat 20 s 长跑**：10 轮全部 `RightArm ready` + `finger chains 4/4 ready`；`no usable` 0、`finger frame unavailable` 0；第 1/2 轮 trace 手位 `(-0.284,1.649,0.055)`、`(-0.285,1.648,0.044)`；`ticks=599 elapsed=19.9667`，exit 0。
- **v263 3/4 视角复核（v265）**：`WHALE3D_CAM_YAW=±35` 抓帧：`yaw=-35` 可见手落在头饰/头发左上方；`yaw=+35` 手被头挡在远侧；未见穿脸（`build/route_b/v265_pat_views.png`）。
- **点击命中触发摸头（v266）**：隐藏 harness 用 `SDL_PushEvent` 在 `(210,84)` 合成左键点击，日志 `pick: joint=J_Sec_Hair1_01 kind=head` → `Wave: triggered by head pat` → `RightArm ready target=(-0.201,1.701,0.081)` → `finger chains 4/4 ready`，帧 58 trace 手位到达目标 `(-0.201,1.701,0.081)`；同 harness 点 `(210,150)` 命中 `CollarRibbon` 判 body、不触发（符合预期）。
- **头部点击命中图（v269，x=210）**：y=50/60/70 no pick（v270 前的缺口）；y=75/84 `J_Sec_Hair1_01`、y=95/105 `J_Sec_Hair2_01`、y=115/125 `J_Bip_C_Head`、y=135 `J_Sec_Hair3_03_end` 全部 kind=head 并触发；y=150 `CollarRibbon` kind=body 不触发。
- **v270 头部附近兜底热区**：`v270-shell-head-click-fallback.patch` 纯源码 `shellsrc_v270` / `shellbuild_v270` 构建 0。隐藏 harness 测 16 点：Head 投影 NDC `(-0.017,0.599)`；y=20/30/40 不命中；y=50/60/70 命中 `Head(proximity)` 并触发摸头；y=75–135 仍走原关节命中；y=150/170/190/210 判 body，y=300 不命中。y=60 连续 10 次合成点击 16.5 s：`Head(proximity)` 10、`triggered` 10、`RightArm ready` 10、`finger chains 4/4 ready` 10，`no usable` 0；末段 trace 手位到达 `(-0.201,1.701,0.081)` / `(-0.201,1.697,0.050)`；抓帧 `build/route_b/v270_click60_f58.png` 可见右臂抬起摸头。
- **v270 横向边界（v271）**：`y=60` 兜底有效带 `x=170–240`（`x≤160` / `x≥250` 不触发）；`y=135` 两侧为原关节球的发丝（head）/肩饰（body）交替。
- **v270 非对称修正（v282）**：原对称椭圆（ry 0.26）在 chibi v47 上把 `y=205`（胸/围裙区、pickJoint 漏命中）误判为 `Head(proximity)` 并触发摸头。改为向上 ry 0.26、向下 ry 0.10 后：adult 的 y=50/60/70 兜底与 y=60 横向带 x=170–240 全部保持；chibi y=88–120 兜底、y=160 Head、y=180/200 Neck、**y=205 不再触发**、y=208+ Chest/Spine 判 body。adult y60 与 chibi y100 各 16.5 s 连点 10 次仍 10/10 触发。
- **非对称修正抓帧（v283）**：2.5 s 隐藏 harness 重抓 `adult y=60`（帧 58 右手贴头饰左缘、四指链 4/4 ready）、`chibi y=100`（帧 58 右臂抬至头侧）与 `chibi y=205`（无 `pick:`/`triggered`、帧 58 垂臂站姿，确认不再误触发）；拼图 `build/route_b/v283_contact_sheet.png`、手部 4× 裁图 `v283_adult60_hand4x.png`。
- **chibi v47 跨模型复核（v272–v274）**：点击 `(210,100)` 命中 `Head(proximity)` → `UpperArm.R ready`，`finger frame unavailable` 按既有 Q 体逻辑跳过；16.5 s 连续 10 次点击 10/10 抬臂、每轮仅一条 finger 提示、无崩溃；纵向命中图 y=88–120 为兜底、y=160 为 Head、y=180–200 为 Neck（head）、y=205 不触发、y≥208 为 Chest/Spine（body），y≤80 不触发。

- **四指 IK 定量复核（v284）**：在隐藏 harness 采样右手指关节坐标（`WHALE3D_FINGER_TRACE=1`，非补丁）：摸头保持时 Index/Middle/Ring/Little 弯曲角由静止约 160° 收至 68°/71°/77°/86°（Δ −92°/−88°/−83°/−74°），指根-指尖弦长缩至 66%–75%；释放后弯曲角与弦长恢复到静止值（≤0.6° / ≤0.1 mm）。`0.4 s` 连点 6 次 `RightArm ready`/`finger chains 4/4 ready` 各仅 1 次（链复用），停止续点并释放后四指回到静止角（Δ≤0.2°）。汇总 `build/route_b/v284_fingertrace_summary.json`。

- **抬手逐帧轨迹（v285）**：隐藏 harness 抓取 adult `(210,60)` f23–f78 二十帧：f25–f29 抬臂外展不穿脸，f33 手到头饰左缘（手指 IK 前四指张开），f50 四指收拢贴向头饰，f58 保持摸头；拼图 `build/route_b/v285_raise_montage.png`、开/合手对照 `v285_hand_wide_cmp.png`。

- **释放淡出期间重点击（v286）**：adult `(210,60)` 间隔 1.7 s 两次点击，第二次落在第一次 1.5 s 结束后的淡出窗口：`triggered`/`RightArm ready`/`finger chains 4/4 ready` 均 2 次（重新安装成功），四指先收拢、最终释放后回到 160° 静止角（Δ≤0.8°），无残留权重。日志 `build/route_b/v286_refade.log`。

- **默认 60 Hz 步进（v288）**：不带 `--fixed-dt=1/30` 复跑：adult `(210,60)` 单次到达 `(-0.201,1.701,0.081)`、`finger chains 4/4 ready`；adult 16.5 s 连点 10 次 `clicks/triggered/RightArm ready/finger chains` 均 10、`no usable` 0；chibi `(210,100)` 10 次均 `UpperArm.R ready`、`finger frame unavailable` 每轮一条。日志 `build/route_b/v288_*.log`。

- **chibi 二维命中图（v289）**：91 点网格（x=150–270 × y=70–220）：y=88–200 头/脸区均为 head（P/H）；y≥205 无 head（y=205 全无命中，y=210–220 仅 Chest body）；肩侧 x=170/250 y=180–190 判 UpperArm body。表 `build/route_b/v289_chibi_grid_map.txt`。

以上 harness 环境变量（`WHALE3D_FORCE_GAZE` / `WHALE3D_PAT_REPEAT` / `WHALE3D_SHOT_PREFIX` / hidden / auto-wave）只存在于 `build/route_b/shellsrc_*` 临时源码，不属于本目录任何补丁。

## 真实可见窗口 E2E 快速坐标（420×620 客户区，x=210）

| 模型 | 点击位置 | 预期（`WHALE3D_WAVE_TRACE=1` 日志） |
|---|---|---|
| adult v218 | `(210, 60)` 头饰顶部（兜底） | `pick: joint=Head(proximity) kind=head` → `Wave: triggered by head pat` → `RightArm ready target≈(-0.201,1.70,0.08)` → `finger chains 4/4 ready` |
| adult v218 | `(210, 84)` 头发/脸 | `kind=head` → 同上；约 0.25 s 后 `trace: pos=1 (-0.201,1.701,0.081)`，1.5 s 后 `wave_left` 转负并回到 `pos=1 (-0.354,1.030,-0.028)` |
| adult v218 | `(210, 150)` 衣领 | `pick: joint=J_Sec_L_CollarRibbon_01 kind=body`，不触发 |
| chibi v47（主模型启动） | `(210, 100)` 头/脸 | `Head(proximity) kind=head` → `UpperArm.R ready` → `finger frame unavailable`（每轮一次），不崩溃 |
| chibi v47（主模型启动） | `(210, 220)` 胸部 | `Chest kind=body`，不触发 |

提示：真实窗口的坐标是客户区像素；若桌面缩放或窗口大小变化，以窗口客户区 420×620 为基准按比例换算。chibi v47 两行须以 chibi 为主模型启动：`whale3d.exe assets/models/whale_girl_chibi_v47.wgm ...`；若用 adult 主模型 + `--form2` 切 chibi，第二形态按 0.72 倍缩放且站位不同，坐标需另行换算。UDP 切换 `form` 时包内必须同时带 `emotion` 字段（如 `{"emotion":"neutral","form":"chibi"}`），只有 `form` 的包会被 `parseFrame()` 丢弃且无日志。

## 真实可见窗口 E2E 实测（v293，2026-12-20，已授权）

owner 明确授权后已在真实私有仓应用合集、重编真实壳（`whale3d.exe` 3,610,895 B / `E86551B0…4C7B`），并用 OS 鼠标输入在 420×620 可见窗口复验上表 5 项与 adult `(210,60)` 1.6 s × 10 连点：`pick/triggered/Dynamics release` 均 10、`no usable=0`、exit 0；各用例日志/截图/JSON 在 `build/route_b/v292_real_e2e/`，完整报告见该目录 `report.md`。其中真实墙钟 1.6 s 连点有 2 次落在上一轮尚未结束的 pat 窗口内，`RightArm ready=8/10`（触发口径仍 10/10，不崩溃）。

**全新进程复跑（v293-fresh，2026-12-20）**：`build/route_b/v292_real/visible_e2e.py` 输出 `VISIBLE_E2E_ALL_OK`；adult 12 次触发全部 `RightArm ready=12 / finger chains 4/4=12 / no usable=0`，chibi 11 次触发全部 `UpperArm.R ready=11 / finger frame unavailable=11 / no usable=0`。首轮 8/10 的 pat 窗口重叠未复现，判定为当次墙钟/鼠标注入抖动而非产品缺陷；汇总 `build/route_b/v292_real/v292_e2e_summary.json`。

## 真实可见窗口长时 soak（v295/v297）

- **adult v218（v295）**：真实可见窗口 600 s，每 20 s 真实鼠标点击 `(210,60)` 共 30 次；`pick/proximity/triggered/RightArm ready/finger chains 4/4/release` 均 30，`no usable=0`；fps 中位 27.8（末 29.0），稳态 RSS 174.5–175.2 MB（174.7→175.1），句柄 379→367，响应/可见 40/40，`WM_CLOSE` exit 0。证据 `build/route_b/v295_visible_soak/`。
- **chibi v47（v297）**：干净 300 s 可见窗口，每 20 s 点击 `(210,100)` 共 15 次；逐次日志片段核对 15/15 成功，合计 `pick/triggered/UpperArm.R ready/finger frame unavailable/release` 均 15，`no usable=0`；fps 中位 30.0（末 30.0），稳态 RSS 111.6→111.4 MB，句柄 386→374，响应/可见 20/20，exit 0。证据 `build/route_b/v297_chibi_soak_clean/`。
- **噪声记录（v296）**：首轮 600 s chibi soak 期间有外部鼠标在角色身上点了 24 次不同关节（Hips/Head/Neck/Chest/Spine/Tail/Thigh/Shin 等），日志 `pick=54 / triggered=33 / release=110`，我们的 30 次固定点头仍由逐次/后段核对，`no usable=0`、exit 0、无崩溃；因总计数断言不适用，追加 v297 干净复跑。

## 真实可见窗口漫步 / 拖拽 E2E（v298）

产品壳 `3d\whale3d.exe` 以 `WHALE3D_WANDER=1`、默认速度 88 px/s 启动，真实鼠标验证：① 窗口从 x=1420 向右走到边缘（采样最高 x=1496，屏幕 1920 − 窗宽 420 = 1500）后自动折返向左，`wander: gait` 正常 0→1 与回落；② 在身体 `(210,170)` 按下拖动 `(-140,-90)`，窗口精确跟随 `(-140,-90)`，按住 1.2 s 窗口漂移 `(0,0)`（漫步被拖拽暂停，gait 衰减、`cadence reset`）；③ 松开后 1.5 s 内恢复漫步（`resume_dx=-144`）；④ 拖拽的 body 命中 `RightArm kind=body` 不触发摸头；⑤ 漫步中快速点击面部 `(210,115)` 仍触发摸头（`triggered/RightArm ready/finger chains 4/4=1`，`no usable=0`），`WM_CLOSE` exit 0。证据 `build/route_b/v298_wander_drag/wander_drag_summary.json` 与 `w298_*.png`。

## 真实可见窗口 chibi 漫步 / 拖拽（v299–v301）

chibi v47 同壳（`3d\whale3d.exe` + `wg3d.dll` v0.152.0）补齐：① **漫步 + 行走中摸头（v300，`CHIBI_WANDER_OK`）**：8.7 s 内窗口 x 从 1420 走到右缘 1500 后折返，采样区间 1176–1500、折返 1 次，`wander: x=` 257 条、`wander: gait` 4 条；行进中快速点击面部 `(210,100)` 触发 1/1，`UpperArm.R ready=1 / finger frame unavailable=1 / no usable=0`，摸头后继续行走 `-84 px`，exit 0。② **静止拖拽（v301，`CHIBI_DRAG_OK`）**：身体 `(210,220)` 命中 `Chest dist=3.253 kind=body`（不触发摸头），拖动 `(-140,-90)` 窗口精确跟随 `(-140,-90)`，按住 1.2 s 漂移 `(0,0)`，松开后静止 `(0,0)`，exit 0。

说明：v299 尝试在 chibi 漫步中同时做身体拖拽，因 chibi 躯干关节球命中半径窄、行进窗口 0.1 s 位移导致点选偏移（`run1`、run2 留存作 harness 时序对照），未作为产品缺陷；成人 v298 已验证「行走中拖拽 + 继续行走」，chibi 拆为 v300 行走 + v301 静止拖拽分别通过。证据 `build/route_b/v300_chibi_wander/`、`build/route_b/v301_chibi_drag_static/`、`build/route_b/v299_chibi_wander_drag/`。

## 真实可见窗口空投落地（v302）

`WHALE3D_DROPIN=1`、`WHALE3D_DROPIN_TRACE=1` 启动产品壳（成人 v218 与 chibi v47 各一轮，脚本 `build/route_b/v302_dropin/dropin_e2e.py`，输出 `DROPIN_ALL_OK`）：窗口由目标 `y=430` 先移到屏幕上方 `y=-580`（`DropIn: initial=1 gravity=2600`），沿固定步长自由落体 1010 px 回到 `y=430`，轨迹日志严格单调加速（chibi 25 条、成人 21 条 trace）；落地 `impact=2340 px/s`（成人）/`2297 px/s`（chibi），触发 `squash impulse=1.00 fx=on`；落地后窗口 rect 精确停在 `(1420,430,1840,1050)` 且不再漂移，点击头部触发摸头 1/1（成人 `RightArm ready=1 / fingers 4/4=1`，chibi `UpperArm.R ready=1 / finger frame unavailable=1`，`no usable=0`），`WM_CLOSE` exit 0。证据 `build/route_b/v302_dropin/dropin_*_summary.json`、`dropin_*_fall_*.png`、`dropin_*_landed.png`、`dropin_*_pat.png`。

## 真实可见窗口托盘菜单 E2E（v303）

产品壳成人 v218 启动后，用真实 OS **右键点击身体** `(210,150)` 打开原生托盘菜单（截图 `tray_menu_open.png`：隐藏窗口 / 动画 / 让她走走 / 空投下来 / 表情 / 设置… / 退出），用真实键盘方向键+回车逐项选择，脚本 `build/route_b/v303_tray_menu/tray_menu_e2e.py` 输出 `TRAY_MENU_OK`：① `让她走走` → 日志 `Tray menu command=1014 foreground=1`、`Wander: on`，窗口 x 1420 走到右缘 1500 后折返至 1418（`dx=-82`）；② 行进中再次右键选 `让她走走` → `Wander: off`，窗口静止 `dx=0`；③ `空投下来` → `Tray menu command=1015`、`DropIn: requested from the tray`，从 `y=-580` 落 1010 px 回 `y=430`（`impact=2253 px/s`、`squash impulse=1.00 fx=on`），x 保持在 1398，落地后点击头部摸头 1/1（`RightArm ready=1 / fingers 4/4=1 / no usable=0`）；④ `设置…` → `Tray menu command=1003`，弹出真实 Win32 设置窗 `鲸鱼娘 · 设置`（`tray_settings_open.png`，可见模型/动画/表情/采样器下拉与当前状态），`WM_CLOSE` 后设置窗消失、主窗口恢复可按；⑤ `退出` → `Tray menu command=1004 foreground=1`，进程 exit 0、无残留。证据 `build/route_b/v303_tray_menu/tray_menu_summary.json`、`tray_menu.log`、`tray_*.png`。

## 真实可见窗口 UDP 情绪链 E2E（v304）

成人 v218 正常启动（`WHALE3D_EMOTION_PORT=47842`，日志 `Emotion bus: udp://127.0.0.1:47842`），用真实 UDP 包向 `127.0.0.1:47842` 发送情绪帧并抓帧，脚本 `build/route_b/v304_emotion_udp/emotion_udp_e2e.py` 输出 `EMOTION_UDP_OK`：① `happy 0.9` → `Emotion: happy intensity=0.90 … source=v304 face=smile`，笑口可见（mouth_red 56）；② `neutral` ×3 → `Emotion: neutral intensity=0.80` 共 3 条；③ `sad 0.9` → `Emotion: sad intensity=0.90`，垂眼/闭嘴可见；④ `surprised 0.9` → `Emotion: surprised intensity=0.90 … source=v304`（**未被白名单吞掉**，`Emotion ignored` 仅 1 条且为 bogus），睁大眼睛可见（eye_white 73，对照 neutral/neutral2 为 51/55）；⑤ `surprised 0.9 + speaking=true level=0.8` → 同一帧表情被接受且 `speaking=1 level=0.80`，下一帧口型 `mouth=0.76`、抓帧大张嘴（mouth_red 61，对照 neutral2 8）；⑥ 非法 `{"emotion":"bogus"}` → `Emotion ignored: bogus (raw ...)`，无崩溃；共 8 包（7 有效 + 1 拒绝），exit 0。截图 `emo_face_zoom.png`（五人脸对比：neutral / happy / sad / surprised / surprised+speak）、`emo_contact_sheet.png`、`emo_*.png`；证据 `build/route_b/v304_emotion_udp/emotion_udp_summary.json`、`emotion_udp.log`。

## 真实可见窗口 UDP 形态切换与惊讶同义词（v305）

产品壳带 `--form2=assets/models/whale_girl_chibi_v47.wgm` 启动（日志 `Form: second body ready … (0.72x, y=0.00, 34533 triangles, 25 joints)`），`WHALE3D_EMOTION_PORT=47843`；脚本 `build/route_b/v305_emotion_form/emotion_form_e2e.py` 输出 `EMOTION_FORM_OK`：① 仅发 `{"form":"chibi"}`（无 `emotion`）→ 被 `parseFrame` 丢弃，`Form:` 计数不变、画面不变（`form_only_packet.png`）；② `{"emotion":"neutral","form":"chibi"}` → `Emotion: neutral …` + `Form: chibi`，抓帧切换为 0.72x chibi（与成人初始全帧差异 68,226 px，`form_chibi.png`）；③ chibi 上发 `surprised 0.9` → `Emotion: surprised …`，抓帧 `form_chibi_surprised.png`；④ 三个同义词 `surprise/shock/shocked`（各 0.9）均生成 `Emotion: <alias> intensity=0.90 …`，无 `Emotion ignored`；⑤ `{"emotion":"neutral","form":"adult"}` → `Form: adult`，画面切回成人（与初始差异 11,108 px，远小于形态差异），`form_adult_back.png`；⑥ `{"emotion":"neutral","form":"dragon"}` → `Form ignored: dragon (expected adult|chibi)` 且不崩溃；exit 0。证据 `build/route_b/v305_emotion_form/emotion_form_summary.json`、`form_contact_sheet.png`、`form_*.png`。

## 真实可见窗口 UDP 高级字段（v306）

成人 v218 启动，`WHALE3D_EMOTION_PORT=47844`；脚本 `build/route_b/v306_emotion_extras/emotion_extras_e2e.py` 输出 `EMOTION_EXTRAS_OK`：① 单个 UDP 包携带 `gaze={"x":0.6,"y":0.3,"weight":0.9}`、`lean={"x":0.4,"y":-0.2,"weight":0.8}`、`performance={"breath_rate":1.5,"breath_depth":1.4,"sway_amp":1.7,"head_tilt":0.5,"spring_stiffness":1.3,"spring_drag":0.8}` → 日志 `Emotion: happy intensity=0.80 … gaze=(0.60,0.30)@0.90 lean=(0.40,-0.20)@0.80 source=v306 … perf=1.50x/1.40/1.70/0.50/1.30x/0.80x`，抓帧 `extras_pose_perf.png` 可见头部倾斜与身体侧倾。② `speaking=true level=0.55` + `viseme=aa/ou/ee`（`viseme_weight=1.0`）三包依次被接受（`speaking=1 level=0.55` 共 3 行）；抓帧口部红像素分别为 50/15/60（中性基线 8、复位后 9），人脸放大图可辨 `aa` 圆张、`ou` 小圆收拢、`ee` 宽张。③ `card="expression/pat"`、`card_ttl_ms=1500` → `Sprite card: expression/pat ttl=1500ms`，抓帧 `extras_card_pat.png` 右下角出现 2D 摸头角色卡片，TTL 结束后 `extras_card_after_ttl.png` 卡片消失。全程 `Emotion ignored` 0 条，exit 0、无残留。

## 真实可见窗口托盘子菜单与隐藏/显示（v307）

成人 v218 正常启动；脚本 `build/route_b/v307_tray_submenus/tray_submenus_e2e.py` 用真实 OS 右键 + 键盘逐项选择，输出 `TRAY_SUBMENUS_OK_WITH_BLINK_GAP`，exit 0：① 表情子菜单 `Auto/Open/Blink/Smile`（1010–1013）各 1 次命中，fps 日志 `face=open/blink/smile` 均出现，`smile` 抓帧笑口 `mouth_red=67`（基线 14）；截图 `tray2_menu_face.png` 可见 Auto✓/Open/Blink/Smile。② 动画子菜单 `walk/idle`（1101/1100）各 1 次命中，`Tray clip: walk/idle` 与 fps `clip=walk/idle` 均出现；截图 `tray2_menu_clip.png` 可见 idle✓/walk。③ 菜单第 1 项「隐藏窗口」（1001）使 `IsWindowVisible` true→false、进程存活；按日志托盘图标 rect `(1611,0)-(1643,48)` 真实左键点击中心恢复可见，rect 精确回到原位。④ 菜单第 7 项退出 1004，exit 0 无残留。**发现缺口**：成人 v218（ARKit 路径）选 `Blink` 后状态日志 `face=blink` 但抓帧未闭眼（`eye_white` 49 vs 基线 49），因 `setFace("blink")` 只设 `forcedFace=1`、ARKit `EyeBlink` 权重仅由 `blinkUntil`/`WHALE3D_BLINK_HOLD` 驱动；记录在 `observations.blink_visual_closed=false`，已在 v308 修复（见下节）。证据 `build/route_b/v307_tray_submenus/tray_submenus_summary.json`、`tray2_menu_*.png`、`tray2_face_zoom5x.png`、`tray2_contact_sheet.png`。

## 真实可见窗口 ARKit Blink 修复（v308）

成人 v218（ARKit 路径）托盘/设置选 `Blink` 此前只改状态不闭眼。私有仓 `hosts\win-shell\face_mode.h` 新增 `applyFaceModeWithBlinkHold(Model*, face)`：先 `clearMorph("EyeBlinkLeft/Right")`，再 `setFace(face)`；若成功且 `face=="blink"` 则 `setMorph("EyeBlinkLeft", 1.0)` 与 `setMorph("EyeBlinkRight", 1.0)` 锁定闭眼，切其他表情释放覆盖。调用点覆盖托盘 4 个表情命令、设置页 `applySettings` 与启动参数 `WHALE3D_FACE`。私有仓提交 `40d99ca` 已推送 `origin/main`；在 `build\win-shell-0153` 重编壳（`whale3d.exe` 3,615,011 B / SHA256 `C86E9F7D…242AFECF`）并部署到 `3d\whale3d.exe`，`wg3d.dll` 仍为 0.153.0（`DF7B1004…0BDFB`）。

真实可见窗口实测（脚本 `build\route_b\v308_blink_fix\`）：① `blink_fix_e2e.py` 输出 `BLINK_FIX_OK`，12 项检查全 true、exit 0：托盘 `Smile` 笑口仍达标，`Blink` 抓帧虹膜蓝像素 `eye_cyan` 基线 27→0，随后 `Open/Auto` 回 25 睁眼，动画/隐藏显示/退出均通过；② `settings_blink_e2e.py` 输出 `SETTINGS_BLINK_OK`：真实设置窗下拉选 `Blink` 应用后 `face=blink`、`eye_cyan=0`，再选 `Open` 应用后 `face=open`、`eye_cyan=25`，exit 0；③ `WHALE3D_FACE=blink` 启动 `3d\whale3d.exe` 日志 `face: blink`、`eye_cyan=0`。视觉判据 `eye_cyan` 取更紧的虹膜条带（185,95–240,112）；旧 `eye_white` 宽框含头发高光，闭眼时仍有 ~30，run1 留存 `run1\` 属旧指标误报；放大裁图 `crop_tray2_idle.png` / `crop_tray2_face_blink.png` 可见眼睑闭合。

## 安装包重打与安装副本复验（v309）

- 以旧 `whale3d-maid-v218-dev.zip` 32 条目为基准，只替换 `whale3d.exe`（v308，3,615,011 B / `c86e9f7d…242afecf`）与 `wg3d.dll`（v0.153.0，4,047,598 B / `df7b1004…5d4b0dfb`），重打：
  - 生产包 `WhaleGirlPet-Setup-3.4.3-maid-v218.exe` 12,108,344 B / `a1942b6f31ae1e6e6ca7f3faf503d9e97e72ef9686f60fd01db67c1330852d2d`
  - dev 包 `WhaleGirlPet-Setup-3.4.3-maid-v218-dev.exe` 12,108,349 B / `2dea5ea826d08ee181214458dd6af92f9b235c76e7e721fab237b325d482b8e8`
  - 便携包 `whale3d-maid-v218-dev.zip` 11,685,225 B / `bfe1aa8496b6ef1ffc1cd7969c885b354dc85ceaecf82aa84f2ab48248aaf2d7`
- 生产包/dev 包均静默安装 exit 0、安装后 exe/dll/wgm/SDL3 哈希与包内一致、卸载 exit 0 且卸载键移除。
- 生产包安装副本真实可见窗口托盘 E2E `BLINK_FIX_OK`（12/12）：`eye_cyan` 基线 24 → Blink 0 → Open 22 → Auto 24；Smile、walk/idle、隐藏/托盘左键恢复、退出 1004 全通过，exit 0、无残留。证据 `build/route_b/v309_release_refresh/installed_e2e/` 与 `install_prod.log`/`install_dev.log`。
- GitHub `v3.4.3-test` 5 个资产已覆盖上传，API digest 与本地实算一致；发布说明、CHANGELOG、README 校验值同步。

## 后续（非阻塞）

1. ~~长时桌面窗口 soak~~ — v295（adult 600 s）与 v297（chibi 300 s）均完成，见台账节 310/311。
2. ~~重新打未签名安装包并附 SHA256/手动校验说明~~ — v294 已完成刷新包并复验（见台账节 309）。

## chibi v47 托盘子菜单 / 设置窗 Blink 可见窗口复验（v310）

对象为 `whale_girl_chibi_v47.wgm`（Atlas 脸，25 joints，`clips=2 [idle walk]`，客户区 420×620），无代码/资产改动。`build/route_b/v310_chibi_tray/chibi_tray_e2e.py` 输出 `CHIBI_TRAY_OK`（12/12 true、exit 0、无残留）：托盘子菜单表情 `Smile/Blink/Open/Auto` 与动画 `walk/idle` 均逐项命中，日志 `face=smile/blink/open`、`Tray clip: walk/idle`、fps `clip=` 同步；第 1 项隐藏窗口后进程存活、真实左键点击托盘图标恢复可见且 rect 回到原位；第 7 项退出 1004 exit 0。视觉以纯白 `eye_white`（`r,g,b>200`，框 182,85–238,112）判定：基线 32 → Blink 0（闭眼）→ Open 38（恢复），Smile 34；放大五联 `face_zoom.png` 可见 Blink 眼睑闭合、其余睁眼。`chibi_settings_blink_e2e.py` 输出 `CHIBI_SETTINGS_OK`（8/8 true）：真实设置窗选 Blink 应用后 `face=blink`、暗瞳 `eye_pupil` 14→5，改选 Open 后 `face=open`、`eye_pupil=32`，exit 0。harness 留存 `run1/`、`run2/`（旧成人判据与 `b>190` 肤色误计入）。证据 `build/route_b/v310_chibi_tray/`。

## 空投下落中再次请求排队修复与安装包刷新（v311/v312）

私有仓 `hosts/win-shell/main.cpp` `DropInState::step()`：启动下落时 `flag.exchange(false)` 消费请求，落地不再清 `flag`，使下落期间托盘再次点「空投下来」保留 pending 并在落地后下一帧重新空投；提交 `2dd7810` 已推送，重编壳 `whale3d.exe` 3,615,011 B / SHA256 `F5EB30D2E441C63B82A7FE2791C09179F6BD7B181E4C57984D446D21C949822F`。真实可见窗口 `build/route_b/v311_dropin_queue/dropin_queue_e2e.py` 输出 `DROPIN_QUEUE_OK`：第一次 `1015` 开始下落后 0.12 s（距开始 1.128 s、尚未落地）第二次 `1015`，日志顺序 `1015 → from → 1015 → landed/squash → from → landed/squash`，两次 from/landed/squash、最终 rect 回 `[1420,430,1840,1050]`、exit 0。v312 以同基准重打 zip `597c3f85…9f67`（11,685,201 B）、生产包 `417f5c6f…91fe`（12,078,290 B）、dev 包 `f66d077b…933c`（12,078,295 B）；生产包安装副本 `installed_blink_e2e.py` 输出 `BLINK_FIX_OK`（12/12）且 `installed_dropin_queue_e2e.py` 输出 `DROPIN_QUEUE_OK`，静默安装/卸载 exit 0 并清键；5 个 Release 资产已覆盖上传且 digest 一致。证据 `build/route_b/v311_dropin_queue/`、`build/route_b/v312_release_refresh/`。

## chibi v47 漫步中拖拽与行走中摸头闭环（v313）

补足 v299 测试时序遗留。当前产品壳（`whale3d.exe` `F5EB30D2…949822F` + `wg3d.dll` 0.153.0）+ `whale_girl_chibi_v47.wgm`，以 `WHALE3D_WANDER=1`、`WHALE3D_WANDER_SPEED=24` 放慢移动让真实 OS 鼠标在移动窗口上稳定命中：`build/route_b/v313_chibi_wander_drag/chibi_wander_drag_e2e.py` 输出 `CHIBI_WANDER_DRAG_OK`（10/10、exit 0、无残留）——采样 x 1421→1489（`wander_x_lines=157`），真实拖拽 `(210,220)` 命中 `Chest kind=body`、窗口位移 `(-140,-90)` 精确、按住 1.0 s 漂移 `(0,0)`、松开恢复行走 `+33 px`；行走中点击 `(210,100)` 命中 `Head(proximity)` → `UpperArm.R ready target=(0.182,1.544,0.085)` → `finger frame unavailable`，`no usable=0`、`Dynamics release=2`。证据 `build/route_b/v313_chibi_wander_drag/`（含 `run1/` 时序误报）。

## chibi v47 下落抓取取消 + 双空投排队组合回归（v314）

当前产品壳（`whale3d.exe` `F5EB30D2…949822F` + `wg3d.dll` 0.153.0）+ `whale_girl_chibi_v47.wgm`，`WHALE3D_DROPIN_GRAVITY=700`。`build/route_b/v314_chibi_drag_dropin/chibi_drag_dropin_e2e.py` 输出 `CHIBI_DRAG_DROPIN_OK`（13/13、exit 0、无残留）：真实托盘 1015 首次下落，下落 0.86 s 时真实左键抓身体 `(210,220)` 命中 `Chest kind=body` → `drop: cancelled, the pet is in hand`，抓后 `landed=0/squash=0`；松手后托盘连续两次 1015（第二次在下落中）→ 总 `from=3 / landed=2 / squash=2 / cancelled=1`，`final_rect == post_drag_rect`（`[1310,-195,1730,425]`）。证据 `build/route_b/v314_chibi_drag_dropin/`（含 `run1/`、`run2/` 判据修正）。

## Toon 描边环境开关与壳层 A/B（v315）

私有仓 `hosts/win-shell/main.cpp`（`62b8cdf`）：`applyReleaseToon()` 增加 `WHALE3D_TOON_OUTLINE_PX=<0..4>`（默认 0 关闭）并打印 `Release toon: bands=2 shadow=0.10 rim=0.20 outlinePx=... faceLift=0.95`；重编壳 `CCB1277E…F928C6` 3,615,011 B。真实可见窗口 `build/route_b/v315_toon_outline/toon_outline_ab_e2e.py` 四档 `std/toon0/toon_px1/toon_px2` 全部 exit 0：默认 `toon0` 无 outline pass、亮色 2-band 最干净；px1/px2 在肩颈/头发内侧有黑边与点状噪点，**发布默认保持无描边**。v314 回归 `CHIBI_DRAG_DROPIN_OK`；v315 重打包生产包 `2192789683cf9f2e6d36a457c06b931120e58ce5331ee6865219cf1d01370942`（12,083,608 B）、dev 包 `95b53f02…ef`（12,083,613 B）、zip `d4613d2d…4fb5`（11,686,517 B），安装副本默认启动确认 `outlinePx=0.00` 退出 0。

## v315 安装包安装副本双回归（v316）

生产包 `WhaleGirlPet-Setup-3.4.3-maid-v218.exe`（`2192789683…42`）静默安装 exit 0，安装副本 `whale3d.exe` `CCB1277E…F928C6` / `wg3d.dll` `DF7B1004…0BDFB` / `whale_girl.wgm` `0EF77D6A…D52975` 一致；安装副本 `installed_blink_e2e.py` 输出 `BLINK_FIX_OK`（12/12）、`installed_dropin_queue_e2e.py` 输出 `DROPIN_QUEUE_OK`，均 exit 0 无残留；卸载 exit 0、目录清理。证据 `build/route_b/v316_installed_v315/`。
