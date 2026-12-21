# win-shell 摸头/点击补丁集成与回滚 Runbook（v291）

> 本文只是待授权后的执行清单，编写期间未对 `F:\whale3d\WhaleGirl3DEngine` 做任何写入。

## 0. 基线与产物校验值

- 私有基线 `hosts\win-shell\main.cpp` SHA256：`94A02BEAE793644CA25F0C803B550705A8720E90F6416AF511FC2C5E095825B4`
- 应用最新合集后 SHA256：`88CA5F9A4330910C1BA36020070A444E438D681C9F4740768C9156B1B02B7396`
- 最新合集：`docs\patches\whale3d-shell-v248-v270-cumulative.patch`（12,696 B，`543a1385…7d4d2`）
- 逐条顺序：`v248 → v251 → v254 → v255 → v262 → v263 → v270`

## 1. 预检（只读）

```powershell
pwsh -File F:\WhaleGirlPet\docs\patches\verify_patch_chain.ps1
# 期望最后一行：VERIFY OK
```

确认私有仓 `hosts/win-shell/main.cpp` 无未提交改动；若已有其他改动，先停下确认。

## 2. 应用（需明确授权后才做）

在私有仓先备份 `main.cpp`（放仓外），再应用合集：

```powershell
Copy-Item F:\whale3d\WhaleGirl3DEngine\hosts\win-shell\main.cpp $env:TEMP\main.cpp.before-v270.bak -Force
git -C F:\whale3d\WhaleGirl3DEngine apply --check F:\WhaleGirlPet\docs\patches\whale3d-shell-v248-v270-cumulative.patch
git -C F:\whale3d\WhaleGirl3DEngine apply F:\WhaleGirlPet\docs\patches\whale3d-shell-v248-v270-cumulative.patch
(Get-FileHash F:\whale3d\WhaleGirl3DEngine\hosts\win-shell\main.cpp -Algorithm SHA256).Hash
# 期望：88CA5F9A4330910C1BA36020070A444E438D681C9F4740768C9156B1B02B7396
```

## 3. 重编真实壳

```powershell
& F:\whale3d\WhaleGirl3DEngine\hosts\win-shell\build.ps1 `
  -EngineStage F:\whale3d\WhaleGirl3DEngine\build\dist\stage-0.133.0 `
  -SdlRoot F:\WhaleGirlPet\.toolchains\SDL3\SDL3-3.4.20\x86_64-w64-mingw32 `
  -DevkitRoot F:\WhaleGirlPet\.toolchains\w64devkit\w64devkit
```

期望 build exit 0，产物 `hosts\win-shell\build\whale3d.exe`（v290 干净副本同参构建为 3,610,895 B / `E86551B0…4C7B`，仅作大小参照，路径不同 hash 可不同）。

## 4. 真实可见窗口 E2E（需操作者与可见桌面）

以 `WHALE3D_WAVE_TRACE=1` 从 `F:\WhaleGirlPet\3d` 启动产品壳加载 `assets/models/whale_girl_b1_maid_v218_relaxedhands.wgm`，420×620 客户区点击（x=210）。chibi v47 两行须以 chibi 为主模型启动（`whale3d.exe assets/models/whale_girl_chibi_v47.wgm ...`）；若使用 `--form2` 切 chibi，第二形态按 0.72 倍缩放且站位不同，不适用下表的 chibi 坐标。UDP 发 `form` 时须同时带 `emotion` 字段（`{"emotion":"neutral","form":"chibi"}`）。

| 模型/位置 | 期望日志 |
|---|---|
| adult `(210,60)` 头饰顶 | `pick: joint=Head(proximity) kind=head` → `Wave: triggered by head pat` → `Wave: chain RightArm ready target=(-0.201,1.701,0.081)` → `Wave: finger chains 4/4 ready` → `trace: ... pos=1 (-0.201,1.701,0.081)` |
| adult `(210,84)` 脸/发 | 关节 head 命中同上；约 1.5 s 后 `wave_left` 转负，最终回落到 `pos=1 (-0.354,1.030,-0.028)` 附近 |
| adult `(210,150)` 衣领 | `J_Sec_L_CollarRibbon_01 kind=body`，无 `triggered` |
| chibi `(210,100)` 头/脸 | `Head(proximity) kind=head` → `UpperArm.R ready` → `finger frame unavailable`（每轮一条），不崩溃 |
| chibi `(210,220)` 胸 | `Chest kind=body`，不触发 |

通过标准：上面 5 项全部符合；连续点击 10 次（每 1.6 s）日志 `triggered` 10 次且无 `no usable`、无崩溃；点击后右臂抬至头饰左缘、四指收拢，离开 1.5 s 后回落。真实墙钟 1.6 s 连点可能因固定步进/帧抖动与上一轮 1.5 s pat 窗口重叠，此时 `RightArm ready` 少于 10 属预期（以 `triggered` 计数为准）。

**v293 实测（2026-12-20）**：真实私有仓已应用合集并重编真实壳，上表 5 项与 10 连点均通过；证据 `build/route_b/v292_real_e2e/`、报告 `report.md`。

**v293-fresh 复跑（2026-12-20，全新进程）**：`build/route_b/v292_real/visible_e2e.py` 完整复跑输出 `VISIBLE_E2E_ALL_OK`：adult 12 次触发（`y=60` + `y=84` + 10 连点 × 1.6 s）为 `triggered=12 / RightArm ready=12 / finger chains 4/4=12 / no usable=0`；chibi 11 次触发（`y=100` + 10 连点）为 `UpperArm.R ready=11 / finger frame unavailable=11 / no usable=0`。汇总 `build/route_b/v292_real/v292_e2e_summary.json`；首轮 8/10 的 pat 窗口重叠未复现，判定为该次运行墙钟/注入抖动，非产品缺陷。

## 5. 回滚（如在临时副本模拟，已验证）

在已应用最新合集的副本上执行反向 apply：

```powershell
git -C <repo> apply -R F:\WhaleGirlPet\docs\patches\whale3d-shell-v248-v270-cumulative.patch
```

v291 在 `build/route_b/v291_rollback` 验证：`apply -R` exit 0，恢复后的 `main.cpp` SHA256 与私有基线 `94A02BEA…25B4` 完全一致（`restored_exact=True`）。真实私有仓回滚时优先使用仓外备份覆盖，并核对上述基线 hash。

## 6. 发布侧（授权后）

- 未签名安装包需附 SHA256 与手动校验说明；
- 公开仓 MIT / 私有仓 PolyForm Noncommercial 口径不变；
- B 类署名/演示素材核准前不入公开仓。
