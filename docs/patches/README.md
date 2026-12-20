# win-shell 手势/QA 补丁集（v248–v263）

适用对象：私有仓 `F:\whale3d\WhaleGirl3DEngine` 的 `hosts/win-shell/main.cpp`（基线 `main.cpp` 未改动状态）。本目录所有补丁均**尚未应用**到私有仓，公开仓仅提供补丁与验证证据。

## 补丁清单

| 顺序 | 文件 | 大小 / SHA256 | 作用 |
|---|---|---|---|
| 1 | `v248-shell-wave-endbone.patch` | 633 B / `2c1d99fb…bacc6` | `kRigs` 右臂端骨 `RightHand` → `J_Bip_R_Hand`，修复 pat/wave 链 `setTwoBoneIK` 返回 0 |
| 2 | `v251-shell-pat-fingers.patch` | 6,901 B / `e8dbafa6…2c985` | pat 时给右手 Index/Middle/Ring/Little 4 指装两骨 IK、按当前手架算方向，结束先淡出再释放 |
| 3 | `v254-shell-wave-trace-names.patch` | 1,028 B / `ca82d881…ae3a1` | `WHALE3D_WAVE_TRACE` 采样 `projectJoint/jointPosition` 骨名改为 `J_Bip_R_Hand` |
| 4 | `v255-shell-ik-probe-bip-chains.patch` | 957 B / `37826a77…170c3f` | `WHALE3D_IK_PROBE` 候选表追加 5 条 VRM humanoid 链（armBip/armLBip/shoulderBip/legRBip/legLBip） |
| 5 | `v262-shell-wave-weight-once.patch` | 1,785 B / `d8af00f4cb33c9751490b1136b3bb0840a7ab742fe893581a55a64c57869e6d0` | 修复 pat 每帧重置 `setTwoBoneIKWeight("wave",1.0,0.25)` 导致权重渐进爬升/手位不到目标：加 `waveWeightStarted`，每次安装只启动一次淡入 |
| 合集（旧） | `whale3d-shell-v248-v255-cumulative.patch` | 8,919 B / `f0c22ed0…731d9e` | v248→v251→v254→v255，4 条合并 |
| 6 | `v263-shell-pat-target-near-head.patch` | 1,181 B / `226c9d47fa80136a97ea66f54312671e0f93a1ccd0eb5afb75e6fa703de18269` | 把 pat 目标从“头侧远端”调到“头饰左侧”：outX 0.62→0.43（clamp 0.14–0.30）、y +0.14→+0.19、z +0.08→+0.09 |
| 合集（最新） | `whale3d-shell-v248-v263-cumulative.patch` | 10,297 B / `fd8af19d937d3d6a2bc0535303d70d2059b6cb524afa9d91a8baae4838af5e3b` | 上述 6 条合并，1 file changed / 100 insertions / 8 deletions |

## 应用方式（二选一）

逐条（顺序固定）：
```powershell
git -C F:\whale3d\WhaleGirl3DEngine apply F:\WhaleGirlPet\docs\patches\v248-shell-wave-endbone.patch
git -C F:\whale3d\WhaleGirl3DEngine apply F:\WhaleGirlPet\docs\patches\v251-shell-pat-fingers.patch
git -C F:\whale3d\WhaleGirl3DEngine apply F:\WhaleGirlPet\docs\patches\v254-shell-wave-trace-names.patch
git -C F:\whale3d\WhaleGirl3DEngine apply F:\WhaleGirlPet\docs\patches\v255-shell-ik-probe-bip-chains.patch
git -C F:\whale3d\WhaleGirl3DEngine apply F:\WhaleGirlPet\docs\patches\v262-shell-wave-weight-once.patch
git -C F:\whale3d\WhaleGirl3DEngine apply F:\WhaleGirlPet\docs\patches\v263-shell-pat-target-near-head.patch
```
或一次应用最新合集：
```powershell
git -C F:\whale3d\WhaleGirl3DEngine apply F:\WhaleGirlPet\docs\patches\whale3d-shell-v248-v263-cumulative.patch
```

## 验证口径

- 最新合集（v248–v263）对私有基线 `main.cpp` 只读 `git apply --check` 返回 0；逐条顺序应用与合集应用结果一致（换行标准化后 SHA256 `5BDA6FF7F756DDC300B244AFDE6C17514016831CF13515B09885B0EC37A6A095`）。
- 编译与实跑在公开仓 `build/route_b/shellsrc_v*` 临时副本完成（stage-0.133.0 只读 SDK + 公开 w64devkit）；实跑使用隐藏窗口 harness（额外 `hidden=true` + `WHALE3D_WAVE_AUTO` 等钩子，**不属于补丁**），真实桌面窗口交互 E2E 尚未做。
- 台账节 261/264/267/268/269/275/276/277/278/279 有每步原始日志摘要；未签名的正式安装包与公开 Release 资产未包含这些补丁。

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

以上 harness 环境变量（`WHALE3D_FORCE_GAZE` / `WHALE3D_PAT_REPEAT` / `WHALE3D_SHOT_PREFIX` / hidden / auto-wave）只存在于 `build/route_b/shellsrc_*` 临时源码，不属于本目录任何补丁。

## 待授权后才能做（真实私有仓）

1. 应用最新合集/逐条补丁到 `F:\whale3d\WhaleGirl3DEngine`，重编 `hosts\win-shell`。
2. 在真实可见桌面窗口做鼠标摸头 E2E：鼠标移到头顶 → 观察右臂抬至头侧 + 右手四指收拢 → 离开 1.5 s 后回落；同时看 `WHALE3D_WAVE_TRACE=1` 的 `trace:` 日志（手位应到目标 y≈1.70）。
3. 长时桌面窗口 soak、重新打未签名安装包并附 SHA256/手动校验说明。