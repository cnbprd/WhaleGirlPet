# win-shell 手势/QA 补丁集（v248–v255）

适用对象：私有仓 `F:\whale3d\WhaleGirl3DEngine` 的 `hosts/win-shell/main.cpp`（基线 `main.cpp` 未改动状态）。本目录所有补丁均**尚未应用**到私有仓，公开仓仅提供补丁与验证证据。

## 补丁清单

| 顺序 | 文件 | 大小 / SHA256 | 作用 |
|---|---|---|---|
| 1 | `v248-shell-wave-endbone.patch` | 633 B / `2c1d99fb…bacc6` | `kRigs` 右臂端骨 `RightHand` → `J_Bip_R_Hand`，修复 pat/wave 链 `setTwoBoneIK` 返回 0 |
| 2 | `v251-shell-pat-fingers.patch` | 6,901 B / `e8dbafa6…2c985` | pat 时给右手 Index/Middle/Ring/Little 4 指装两骨 IK、按当前手架算方向，结束先淡出再释放 |
| 3 | `v254-shell-wave-trace-names.patch` | 1,028 B / `ca82d881…ae3a1` | `WHALE3D_WAVE_TRACE` 采样 `projectJoint/jointPosition` 骨名改为 `J_Bip_R_Hand` |
| 4 | `v255-shell-ik-probe-bip-chains.patch` | 957 B / `37826a77…170c3f` | `WHALE3D_IK_PROBE` 候选表追加 5 条 VRM humanoid 链（armBip/armLBip/shoulderBip/legRBip/legLBip） |
| 合集 | `whale3d-shell-v248-v255-cumulative.patch` | 8,919 B / `f0c22ed0134cc66d9209e038281f18b12c2e7965719980dd05394ae0a4731d9e` | 上述 4 条合并为一条，1 file changed / 90 insertions / 4 deletions |

## 应用方式（二选一）

逐条（顺序固定）：
```powershell
git -C F:\whale3d\WhaleGirl3DEngine apply F:\WhaleGirlPet\docs\patches\v248-shell-wave-endbone.patch
git -C F:\whale3d\WhaleGirl3DEngine apply F:\WhaleGirlPet\docs\patches\v251-shell-pat-fingers.patch
git -C F:\whale3d\WhaleGirl3DEngine apply F:\WhaleGirlPet\docs\patches\v254-shell-wave-trace-names.patch
git -C F:\whale3d\WhaleGirl3DEngine apply F:\WhaleGirlPet\docs\patches\v255-shell-ik-probe-bip-chains.patch
```
或一次应用合集：
```powershell
git -C F:\whale3d\WhaleGirl3DEngine apply F:\WhaleGirlPet\docs\patches\whale3d-shell-v248-v255-cumulative.patch
```

## 验证口径

- 合集与逐条顺序应用后的 `main.cpp` SHA256 完全一致：`9A9E9FB3B6E62208D55C6F1BDBC446EA1C52F8C49C8C9D03E7847CC5AA1960F1`。
- 已用私有仓只读状态对本目录每个补丁执行 `git apply --check`（合集 = 0；逐条需按顺序）。应用前建议确认私有仓 `git status --porcelain` 仍为基线 29 行。
- 编译与实跑是在公开仓 `build/route_b/shellsrc_v*` 临时副本完成（stage-0.133.0 只读 SDK + 公开 w64devkit）；实跑使用隐藏窗口 harness（额外 `hidden=true` + `WHALE3D_WAVE_AUTO` 钩子，**不属于补丁**），真实桌面窗口交互 E2E 尚未做。
- 台账节 261/264/267/268/269 有每步原始日志摘要；未签名的正式安装包与公开 Release 资产未包含这些补丁。

## 已验证证据（临时副本，私有仓只读）

- **编译**：v248→v251→v254→v255 顺序源码 + `stage-0.133.0` 只读 SDK + 公开 w64devkit，`shellbuild_v255` 构建 0。
- **pat 实跑**：虚拟窗口 harness（额外 hidden + `WHALE3D_WAVE_AUTO=1`）2.2 s：`Wave: chain RightArm ready`、`Wave: finger chains 4/4 ready`、`fixed-step ticks=65`，exit 0。
- **trace**：`WHALE3D_WAVE_TRACE=1` 输出 `hand=0→1`、`pos=1`，抬臂手位 y≈1.04→1.51，释放后回到 y≈1.03。
- **IK probe**：`WHALE3D_IK_PROBE=1` 下 5 条新候选全部 `chain=1 rootPos=1`；旧 8 条仍 0（保留对照）。
- **LookAt**：`WHALE3D_FORCE_GAZE=1` 强制 gaze 时 `setLookAt("Head")` 返回 `active=1`、`jointAxis=1`，引擎有 Head 别名，无需改骨名。
- **重复 pat 20 s 长跑**：`WHALE3D_PAT_REPEAT=1` 每 2 s 触发 1.2 s pat，10 轮全部 `RightArm ready` + `finger chains 4/4 ready`；`no usable` 0、`finger frame unavailable` 0；`fps` 28.5–30.3，`triangles=119661` 恒定。

以上 harness 环境变量（`WHALE3D_FORCE_GAZE` / `WHALE3D_PAT_REPEAT` / hidden / auto-wave）只存在于 `build/route_b/shellsrc_*` 临时源码，不属于本目录任何补丁。

## 待授权后才能做（真实私有仓）

1. 应用合集/逐条补丁到 `F:\whale3d\WhaleGirl3DEngine`，重编 `hosts\win-shell`。
2. 在真实可见桌面窗口做鼠标摸头 E2E：鼠标移到头顶 → 观察右臂抬至头侧 + 右手四指收拢 → 离开 1.5 s 后回落；同时看 `WHALE3D_WAVE_TRACE=1` 的 `trace:` 日志。
3. 长时桌面窗口 soak、重新打未签名安装包并附 SHA256/手动校验说明。
