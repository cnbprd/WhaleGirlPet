# wg3d vendor 回同步台账（0.76 → 0.78，2026-12-14）

基线：公开仓 `feat/v3.3-observe`；私有仓 `WhaleGirl3DEngine` 分支 `main`（`5840227`，已推送）。
本台账记录：push 私有仓、头文件 ABI diff、stage 展平组装、消费者实跑、公开仓 vendor 替换与门禁复跑的全部实测结果。

## 1. 私有仓推送（已完成）

- 远端在推送前又前进 1 个提交：`5705935`（0.77.0）→ `829d494`（0.78.0，host-owned clip clock：pause/speed/seek）。
- 本地 3 个提交 rebase 到 `origin/main@829d494`：**无冲突**（0.77 那次 build.ps1 冲突本轮未复现，插入锚点已分开）。
- rebase 后补 1 个提交修断言漂移（`examples/scene/main.cpp` 7700 → 7800）：`5840227`。
- 0.78.0 全量重编 + 回归：`Build OK` / EXIT=0，符号门禁 **current=468 baseline=468 new=0 missing=0**，`test_clip_transport` / `test_c_api` / `test_arm_ik` / `test_skin_palette` 全 PASS。
- push 结果：`829d494..5840227  main -> main`，`main...origin/main` 已对齐。
- push 前核查：3 个提交只触碰 `build.ps1`、`examples/scene/main.cpp`、`tests/test_arm_ik.cpp`、1 篇 docs，纯文本、无二进制、无日志。

## 2. 头文件 ABI diff（0.76 vendor vs 0.78 引擎，逐文件内容比对）

22 个头逐一 `Compare-Object`：

| 文件 | 结果 |
| --- | --- |
| 其余 20 个头 | **内容完全一致** |
| `version.h` | 仅 `MINOR 76→78`、`VERSION_STRING "0.76.0"→"0.78.0"` |
| `model.h` | 纯新增 25 行声明 + 注释，**被删行数 0** |

新增公开面（全部为追加，无签名变更、无结构体布局变化）：

- 0.77.0 蒙皮调色板：`setSkinPalette(bool)`、`skinPalette()`、`skinJointCount()`（解除 128 关节 uniform 上限，走 RGBA32F palette texture）。
- 0.78.0 clip transport：`setClipSpeed(float)`、`clipSpeed()`、`setClipTime(float)`、`clipTime()`、`clipDuration()`（宿主自持 clip 相位：暂停 / 变速 / seek）。

结论：**无隐式 ABI 破坏**，旧调用点无需改动；符号基线 422 → 468 与新增 8 个方法一致。

## 3. stage 展平组装（实跑）

stage：`build/vendor-stage-078`（build/ 已 gitignore）。

- 布局镜像策略：遍历引擎 `include/` 的 22 个 `wg3d/...` 路径，同时写到 `include/wg3d/...` 与展平 `include/...`，得到 **44 个头**。
- 与现 vendor 路径集比对：**PATH SETS IDENTICAL**（22 + 22，含 `core/` 9 个）。
- 二进制从 0.78 构建目录取：`bin/wg3d.dll`、`lib/libwg3d.dll.a`。
- manifest 由引擎 `tools/make-vendor-manifest.ps1` 从磁盘派生（版本 / 哈希 / 头清单都不手写）：

```powershell
pwsh -File tools\make-vendor-manifest.ps1 -VendorDir <stage> `
  -SourceCommit 5840227 -SourceCommitSubject "<subject>" -SourceBranch main
```

## 4. 消费者实跑（替换前验证，非只看构建目录）

| 检查 | 命令要点 | 结果 |
| --- | --- | --- |
| C++ scene 消费者 | `g++ examples/scene/main.cpp -I stage/include -L stage/lib -lwg3d` + 运行 | 编译 0、运行 0，`RESULT PASS`（含 `WG3D_API_VERSION == 7800` 断言） |
| C ABI 消费者 | `gcc -std=c11 tests/test_c_api.c` + 链 implib | `c-abi: version=0.78.0 int=7800 abi=1 failures=0` |

## 5. 公开仓 vendor 替换结果

| 项 | 0.76（旧） | 0.78（新） |
| --- | --- | --- |
| API | 0.76.0 / 7600 | **0.78.0 / 7800** |
| `bin/wg3d.dll` | 3,693,281 B / `ECF9E38D…156934` | 3,704,251 B / `7F5BC8F2ED81A27AA7E7145ED144B7F3890D8207DDCEE5397670E707831A75F8` |
| `lib/libwg3d.dll.a` | 447,888 B / `223B0D5B…FFA04D9F7` | 453,360 B / `CA890B831FBC23A1164A4B84AAC2598078DD906F8D0C226D816D75C2CBC1FB21` |
| manifest `source_commit` | `10d9f28` | `5840227` |
| C ABI | 1 | 1（未变） |
| vendor 文件数 | 48 | 48（44 头 + dll + implib + manifest + README） |

顺带修正：

- `vendor/wg3d/README.md` 版本行原停在 **0.68.0**（0.76 同步时漏更），已改为 0.78.0 并补 0.77 / 0.78 新增面说明。
- `3d/tools/chibi_form_accept_28cj_dual.py` 的 `"engine_api": "0.76.0"` 改为运行时读 manifest（`engine_api()`），避免每次同步手改版本号而再次失真。

## 6. 门禁复跑（替换后）

| 门禁 | 结果 |
| --- | --- |
| `tools/check_engine_boundary.py` | EXIT=0，`tracked_engine_paths=[]`，runtime `7F5BC8F2…`、implib `CA890B83…`、`manifest_commit=5840227` |
| `tools/check_engine_api.py` | EXIT=0，`vendor_api_version=0.78.0` / `7800` / `c_abi=1`，必需符号在位 |
| `3d/tools/asset_guard.py` | EXIT=0，34 文件 / 34 条，无第三方参考素材 |

## 7. 未决 / 风险

- **C ABI 未扩 LookAt/IK**：本轮决策维持（见 `gaze-ik-wiring-audit-20261214.md`），vendor 同步不改变这一点。
- **壳层接线仍无主**：solver + 离屏回归（含手臂链）在位，运行时壳无 `setLookAt` / `setTwoBoneIK` 调用；下一步按 A（最小闭环）→ B（接入 0.78 运行时壳）推进。
- 历史台账（`branch-divergence`、`commit-plan`、`gaze-ik-wiring-audit`）里的 0.76 数值是当日快照，未回改；以本台账 §5 为当前 vendor 事实。
- 信心分：**10/10**。头文件 diff、stage 路径集、两份消费者实跑、替换后三门禁均为命令实测。

## 8. 复现命令

```powershell
# 1) 私有仓：构建 + 回归 + 符号门禁
pwsh -File 3d\engine\build.ps1 -Target Windows `
  -DevkitRoot F:\WhaleGirlPet\.toolchains\w64devkit\w64devkit `
  -SdlBase F:\WhaleGirlPet\.toolchains\SDL3\SDL3-3.4.20\x86_64-w64-mingw32 `
  -BuildShared -CheckSymbols -RunTests `
  -ClipLayerAsset 3d\assets\models\whale_girl.wgm `
  -ArmIKAsset 3d\assets\models\whale_girl_chibi_v47.wgm `
  -ClipTransportAsset 3d\assets\models\whale_girl.wgm

# 2) 公开仓：三门禁
python tools\check_engine_boundary.py
python tools\check_engine_api.py
python 3d\tools\asset_guard.py
```