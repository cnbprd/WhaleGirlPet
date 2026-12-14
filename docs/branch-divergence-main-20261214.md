# 分支分叉与合并冲突评审（2026-12-14）

> 只读预检：基于 `git merge-tree --write-tree --name-only origin/main HEAD`，未触碰工作区、未执行 merge/rebase。
> 基线：merge-base `a0c65bd`；当前 `feat/v3.3-observe` HEAD `395a09d`，`origin/main` `57e64db`。
> 分叉计数：observe **领先 351**、**落后 16**。

## 1. 分叉根因（架构方向不同）

- main 提交 `e4eebea` *chore: remove legacy 3D engine source from default branch*：把整套 legacy C++ 外壳/引擎源码从默认分支摘除（`model.cpp` 2357 行、`main.cpp` 727 行、`model_pre_inplace.cpp` 1657 行等），默认分支只保留 vendor 预编译 DLL/头 + Python 侧 `app/`。
- observe 分支仍带这套仓内 C++ 源码继续迭代，最近 `dcc146a` 刚在 `3d/main.cpp` 上接入 Q 版挥手/注视手势。
- 即：main 走「默认分支不存引擎源码、用 vendor 二进制」，observe 走「仓内带外壳源码继续改」。这是方向分叉，不是普通行级冲突。

## 2. A 类：modify/delete 冲突（10 个）——先拍板方向

main 删除、observe 修改。合并时必须先决定**保留 observe 源码**还是**跟随 main 摘除**：

| 文件 | observe 状态 |
|---|---|
| `.github/workflows/3d-build.yml` | observe 有改动，main 删 |
| `3d/build.ps1` | 同上 |
| `3d/emotion_bus.cpp` / `.h` | 同上 |
| `3d/main.cpp` | observe 本轮手势接线所在 |
| `3d/shell_ui.cpp` / `.h` | 同上 |
| `3d/sprite.cpp` | 同上 |
| `3d/tools/emotion_bus_probe.cpp` | 同上 |
| `3d/whale3d.rc` | 同上 |

**两条路径**：
1. **保留 observe 仓内源码**：merge 时对这些文件取 observe 版（`git checkout --ours` 思路，rebase 视角相反），不跟随 main 删除；需确认这套源码仍要长期在仓内维护。
2. **跟随 main 摘除**：observe 上 `dcc146a` 的手势接线需迁移到独立引擎仓或废弃，再按 main 方向删除这些文件。

> 未拍板前不要执行 merge/rebase，否则 A 类会把「删/留」决策变成大量手工取舍。

## 3. B 类：add/add 与 content 冲突（两边都改过）

文本类（可逐文件人工合并）：

| 文件 | 备注 |
|---|---|
| `ASSET-NOTICE.md` | observe 加了第 5 条署名；main 拆出资产声明，两边都改 |
| `LICENSE` | 两边各改 |
| `LICENSE-SCOPE.md` | 两边各改 |
| `README.md` | 两边各改 |
| `assets/passes.json` | 两边各改 |
| `assets/shaders/model.frag` / `model.vert` / `outline.frag` | 两边各改 |
| `docs/index.html` | 两边各改 |
| `docs/visibility-plan.md` | 两边各改 |
| `3d/README.md` | content 冲突 |

二进制（不可自动合并，需选边或重新导出）：

- `docs/demo/whale3d-demo.gif`
- `docs/demo/whale3d-demo.png`

## 4. 建议合并顺序

1. 先定 A 类方向（留源码 / 跟随摘除）。
2. B 类文本逐个 diff 人工合并，署名与许可条目以 `CREDITS.md` + `ASSET-NOTICE.md` 为准对齐。
3. 二进制演示图选定一版，另一版若需保留走 Release 附件。
4. 合并后复跑：引擎门禁 `check_engine_boundary` / `check_engine_api`、app 侧核心回归、四个发布 wgm 离屏加载。

## 5. 待拍板

- ~~A 类源码留还是摘~~ **已定（2026-12-14）：跟随 main 摘除仓内 legacy 引擎/外壳源码**，见 §7 执行记录。
- B 类许可/署名两边版本以谁为准。
- 演示 gif/png 选哪一版。

## 7. 源码摘除执行记录（2026-12-14）

**决策**：公开仓不留 legacy C++ 源码，引擎实现走私有引擎仓 + `vendor/wg3d/` 预编译 DLL/头。对齐 main 提交 `e4eebea` 口径。

**摘除集合（49 个文件，已 `git rm`，暂存未提交）**：
- 3d 根外壳/引擎源码副本：`main.cpp`、`main_cube.cpp`、`main_pre_tray_backup.cpp`、`pet_shell.cpp/.h`、`shell_ui.cpp/.h`、`emotion_bus.cpp/.h`、`sprite.cpp/.h`、`sprite_manifest.cpp/.h`、`content_manifest.cpp/.h`、`inspect_overlay.cpp/.h`、`anim_state_table.h`、`animation_controller.h`、`card_queue.h`、`fx.h`、`perf_stats.h`、`renderer.h`、`scene_json.h`、`whale3d.rc`。
- 工程/调试脚本：`build.ps1`、`setup-toolchain.ps1`、`inplace_switch_test.py`、`real_mouse_accept.py`、`spring_accept.py`、`bm_click_marker.txt`、`gdb_exit.txt`。
- legacy tests：`tests/` 下 7 个 `test_*.cpp` + `test_cook_assets.py` + fixtures 2 件。
- 内嵌 third_party 源码副本：`json.hpp`、`stb_image.h`、`ozz_probe.cpp`、`.gitignore`。
- C++ 探针：`3d/tools/emotion_bus_probe.cpp`。
- 依赖源码编译的 CI：`.github/workflows/3d-build.yml`（main 同名已删）。

**保留集合**：`vendor/wg3d/`（dll + C API 头 + implib + manifest，48 个跟踪）、`3d/assets/`、`3d/tools/` 下 Python/ps1/cmd 验收与构建脚本、`3d/README.md`、`THIRD_PARTY_NOTICES.txt`、`assets_manifest.json`、`engine-api-requirements.json`。

**备份**：49 文件完整副本在 `build/legacy-source-backup-20261214/`（build/ 已 gitignore，不入仓）。本地编译产物 `3d/whale3d.exe`（1,337,344 B）未跟踪、未删，本机仍可运行。

**摘除后校验（全绿）**：
- `check_engine_boundary.py` EXIT=0：`tracked_engine_paths=[]`、无 BANNED 命中、vendor dll/implib 哈希与 manifest 一致、commit `10d9f28`。
- `check_engine_api.py` EXIT=0：vendor 0.76.0 / int 7600 / C ABI 1。
- `asset_guard.py` EXIT=0：34 文件 / 34 条，无第三方参考素材。
- app 回归：`test_main_config` / `test_3d_host_env` / `test_blink` / `test_security_fixes` / `test_model_dl_url_filter` / `test_viseme` 全 EXIT=0；`main/pet3d_host/paths/model_dl/secret_store` 导入冒烟 OK。
- 残留检查：仓内 `3d/` 跟踪文件无任何 `.cpp/.h/.rc/.cc/.cxx`。

**遗留（无源码环境下失效或待合并处理）**：
- `tools/test_protocol_fuzz.py`：需编译 `emotion_bus.cpp` + `emotion_bus_probe.cpp`，源码迁出后本机无法 build；main 同样保留该脚本，后续在私有引擎仓环境跑。
- `3d/tools/lint_sprite_manifest_fixtures.py`：默认读 `3d/tests/fixtures/.../cases.json`（已摘），可用 `--cases` 指向新 fixtures；main 保留脚本。
- `3d/tools/check_gl_boundary.py`：读 `build.ps1` 取编译 TU 列表，build.ps1 摘除后无法读清单（退出码 2）；属遗留边界工具。
- `3d/README.md` 第 33/41 行仍写 `build.ps1` 构建命令与源码构成说明，且多处历史叙述引用已删 `.cpp`；该文件与 main 为 content 冲突，合并阶段以 main 版本为准对齐，本轮未改文案。
- observe 上 `dcc146a` 写入 `3d/main.cpp` 的手势接线随源码迁出；vendor 0.76 已提供 `setLookAt/setTwoBoneIK` 等 API，接线落地需在私有引擎仓侧维护。

## 6. 信心分

**8.5/10**。冲突清单与分类来自 `merge-tree` 实测，摘除清单、备份、门禁/回归结果均有命令实测依据；扣 1.5 分：README 死链与历史叙述未在本轮改写（留合并阶段），observe 手势接线在私有引擎仓的落地尚未验证，B 类文本未逐行比对。
