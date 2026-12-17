# vendor 0.78.0 → 0.79.0 回同步（2026-12-15）

基线：公开仓 `feat/v3.3-observe`；私有仓 `WhaleGirl3DEngine` `main` = `8423703`（已推送）。
上一轮 0.78 的记录见 `docs/3d-vendor-sync-20261214.md`。

## 1. 私有仓侧

push 宿主提交时被拒（`fetch first`）→ fetch 发现远端前进 1 个提交：

- `a00e08c` **0.79.0** — `perf(skin): upload a skin palette once per draw, not per batch`。

rebase 无冲突；`examples/scene/main.cpp` 断言再次漂移（7800 → 7900），补提交 `8423703`。
0.79.0 全量重编 + 回归：`Build OK` / EXIT=0，符号门禁 **current=469 baseline=469 new=0 missing=0**，
`arm two-bone IK` / `look at` / `two-bone IK` / `clip layers` / `c-abi` 全 PASS
（`c-abi: version=0.79.0 int=7900 abi=1 failures=0`）。

## 2. 头文件逐行 diff（替换前必做）

44 个头里 **40 个内容完全一致**，4 处变化全部来自同一块新增（`model.h` 与其展平副本
`wg3d/model.h` 各算一次）：

| 文件 | 变化 |
|---|---|
| `model.h`（两份布局） | **纯新增**：`int paletteUploads() const;` 及其 6 行注释，删除行数 0 |
| `version.h`（两份布局） | `MINOR 78→79`、`VERSION_STRING "0.78.0"→"0.79.0"` |

结论：**无隐式 ABI 破坏**，纯新增符号，与符号门禁 468 → 469 一致。

## 3. stage 展平组装（实跑，未凭本地 build 目录直接替换）

```
build\vendor-stage-079\
  bin\wg3d.dll         3,704,531 B
  lib\libwg3d.dll.a      454,060 B
  include\wg3d\<rel>     22 头（原样）
  include\<rel>          22 头（展平全拷贝）
  engine-manifest.json
```

与旧 vendor 路径集比对：**PATH SETS IDENTICAL**（唯一差异是 vendor 自带的
`README.md`，不属于引擎产物）。合计 46 个引擎文件 + manifest。

## 4. 替换前消费者实跑（对着 stage，不是对着 vendor）

| 消费者 | 命令 | 结果 |
|---|---|---|
| C++ scene | `g++ examples/scene/main.cpp -I stage/include -L stage/lib -lwg3d` + 运行 | 编译 0、运行 0，`RESULT PASS`（含 `WG3D_API_VERSION == 7900`） |
| C ABI | `gcc -std=c11 examples/c-scene/main.c -lwg3d` + 运行 | `c scene: sdk=0.79.0 objects=1`，EXIT=0 |

## 5. manifest 与前后哈希

manifest 由引擎 `tools/make-vendor-manifest.ps1` 从磁盘派生（禁止手改）：

```
-VendorDir build\vendor-stage-079 -SourceCommit 8423703
-SourceCommitSubject "fix(examples): align scene assert to 0.79 ..." 
-SourceTag v0.79.0 -SourceBranch main
→ api=0.79.0 (7900) c_abi=1 headers=44 dll=3704531B
```

| 项 | 0.78.0（替换前） | 0.79.0（替换后） |
|---|---|---|
| API | 0.78.0 / 7800 | **0.79.0 / 7900** |
| `bin/wg3d.dll` | 3,704,251 B `7F5BC8F2…A75F8` | **3,704,531 B `69DC3E81…F81A`** |
| `lib/libwg3d.dll.a` | 453,360 B `CA890B83…C1FB21` | **454,060 B `192C9DE5…F57B5`** |
| manifest `source_commit` | `5840227` | **`8423703`** |
| vendor 文件数 | 48 | **48** |

旧 vendor 完整备份：`build/vendor-backup-0.78-20261215\`（含 `README.md` 与 manifest）。

## 6. 门禁（替换后）

| 脚本 | 结果 |
|---|---|
| `tools/check_engine_boundary.py` | EXIT=0，`tracked_engine_paths=[]`，runtime `69DC3E81…`、implib `192C9DE5…`、`manifest_commit=8423703` |
| `tools/check_engine_api.py` | EXIT=0，`vendor_api_version=0.79.0` / `7900` / `c_abi=1`，必需符号在位 |
| `3d/tools/asset_guard.py` | EXIT=0，扫描 34 文件 / manifest 34 条，全部在白名单内，未见第三方参考素材 |

## 7. 顺带修正

- `vendor/wg3d/README.md` 版本行 0.78.0 → **0.79.0**，补 0.79 新增面
  （palette upload dedupe + `paletteUploads()` + `WHALE3D_PALETTE_DEDUPE=0` A/B 开关），
  符号基线描述 422 → 468 → 469。
- 公开仓代码无 `0.78.0` / `5840227` / `7800` 硬编码残留（`3d/tools/chibi_form_accept_28cj_dual.py`
  上一轮已改为读 manifest `api_version`）。

## 8. 复现命令

```powershell
# 1. 引擎（0.79.0）
pwsh -File 3d\engine\build.ps1 -Target Windows -DevkitRoot <w64devkit> -SdlBase <SDL3> `
  -BuildShared -CheckSymbols -RunTests -ClipLayerAsset <whale_girl.wgm> `
  -ArmIKAsset <whale_girl_chibi_v47.wgm> -ClipTransportAsset <whale_girl.wgm>

# 2. stage 组装：include\wg3d\** 同写两份（wg3d/ 与展平），加 bin/lib
# 3. manifest
pwsh -File 3d\engine\tools\make-vendor-manifest.ps1 -VendorDir build\vendor-stage-079 `
  -SourceCommit <commit> -SourceTag v0.79.0 -SourceBranch main

# 4. 三门禁
python tools\check_engine_boundary.py; python tools\check_engine_api.py; python 3d\tools\asset_guard.py
```