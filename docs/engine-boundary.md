# 引擎源码边界（2026-12-03）

## 1. 先承认已经发生的事

`WhaleGirl3DEngine` 曾经是公开仓库。现在 GitHub 上的
`cnbprd/WhaleGirl3DEngine` 已是 **private**；但此前公开过的 commit、别人 clone
到本地的副本、CI 缓存、包缓存不会因为改 private 或删历史而消失。

因此这份边界的目标不是“假装没公开”，而是：

1. 不再新增公开的引擎实现源码；
2. 公开主仓不再通过 submodule 指向私有引擎；
3. 公开主仓仍可构建，但只链接预编译产物；
4. 保留历史，不用 `git filter-repo` 抹记录。

GitHub API 查询时 `WhaleGirl3DEngine` 和 `WhaleGirlPet` 当前都没有公开 fork；
这不代表互联网上没有旧 clone 或缓存。

## 2. 这次改了什么

- 从公开主仓索引移除 `3d/engine` gitlink；
- 删除 `.gitmodules` 里的 `3d/engine` 条目；
- 新增 `vendor/wg3d/`：
  - `include/`：应用层编译需要的公共头；
  - `bin/wg3d.dll`：从私有引擎源码重编的运行时 DLL；
  - `lib/libwg3d.dll.a`：DLL 的导入库，不含引擎实现；
  - `engine-manifest.json`：私有 commit、工具链、DLL/导入库字节数和 SHA-256；
  - `README.md`：公开构建说明与策略。
- `3d/build.ps1` 不再编译 `engine/src/model.cpp`、`render_device.cpp`、
  `platform.cpp`，改为链接 `vendor/wg3d/lib/libwg3d.dll.a` 并把
  `vendor/wg3d/bin/wg3d.dll` 部署到 exe 旁边；
- `3d/scene_json.h` 收归应用层（JSON 场景描述是应用数据层，不是引擎实现）；
- 新增 `tools/check_engine_boundary.py`：CI 在构建前检查公开树里没有
  `3d/engine`、没有 `.gitmodules` 引擎引用、没有 `vendor` 下的 `.cpp`、
  公共头没有 `../../src/` 别名、DLL/导入库哈希与 manifest 一致。

当前私有引擎构建提交（DLL 来自这个提交）：

```
fe29b02d656d978a45c6a4117234268d7f333274
merge: integrate v3.4 morph API with P0-C second batch
```

v3.4 Morph API 的私有提交链在同一分支 `feat/v3.4-morph-api`：`1e4f9a4`（API）→
`b654327`（预设增强）→ `b8317ec`（断言对齐）；`main` 另含 `d258b90`（P0-C
第二批）。`fe29b02` 把两条线合并，DLL 同时包含 v3.4 Morph API 与 P0-C
shutdown/context 修复。

当前预编译 DLL：

```
vendor/wg3d/bin/wg3d.dll
3,463,302 bytes
SHA256 6D2B156EA376D9BAED5091A0E88990AFA553D4355152907A6913FD036ED1A3E7

vendor/wg3d/lib/libwg3d.dll.a
364,908 bytes
SHA256 24739B19254919B16D9927D85D9CD54EA0C8FF8F84DB0C606AB43C61E163FBBD
```

### 2.1 本分支的旧备份源码清理

`feat/v3.3-observe` 之前还 tracked 着 7 份旧引擎备份：

- `3d/model_self_backup.cpp/.h`
- `3d/model_pre_inplace.cpp/.h`
- `3d/model_pre_tray_backup.cpp/.h`
- `3d/build_self_backup.ps1`

它们不在 `3d/engine` 下，旧版 `tools/check_engine_boundary.py` 也不会拦截。
本次从当前树删除，并把精确路径加入检查器的 `BANNED_ENGINE_PATHS`。这些文件
在旧 commit 里已经公开，删除当前副本不会让它们重新变成秘密；目的只是停止
继续随分支分发。

### 2.2 2026-12-03 引擎 DLL 升级到 `b654327`（Morph API）

公开仓库原来的 `wg3d.dll` 来自 `02f8600`，不包含私有引擎之后的 P0-C
（shutdown context-safe / 统一 scene teardown）修复，也不包含 v3.4 Morph API。
2026-12-03 从私有 `feat/v3.4-morph-api` 的 `b654327` 重编：

- 私有 `build.ps1 -Target Windows` 产出 `libwg3d.a`；
- 用同一 w64devkit + SDL3 手工链接共享库，参数与旧 DLL 一致
  （`--export-all-symbols`、静态 libgcc/libstdc++）；
- 新 DLL 3,468,422 B，SHA-256 `B47B...D7D0`；导入库 364,908 B，
  SHA-256 `29FE...A2333`；
- 导出表 0x185（389 个符号），旧 DLL 为 0x17a（378 个）。

公开 `feat` 应用层已用新 DLL 重建，公开头 + 导入库的 Morph API 测试全 PASS；
`engine-manifest.json` 和本文件的 commit/字节/SHA-256 已同步。旧 DLL 仍可从
历史 commit 取得，替换当前二进制不会让旧 DLL 里的代码变成秘密。

### 2.3 2026-12-03 合并 v3.4 Morph API 与 P0-C 第二批

`b654327` 是 v3.4 分支，不含 `main` 上的 P0-C 第二批；`d258b90` 是 P0-C
第二批，不含 v3.4 Morph API。两边不能互相覆盖，所以在私有仓合并为
`fe29b02`，再从这个合并提交重编 DLL：

- `RenderDevice` 拷贝改为 binding-only：clone 共享 context/entry point，
  但 readback PBO 名字从零开始，不再复制源对象的异步读回环。
- `test_swap_semantics` 新增 cooked `.wgm` 的 no-context shutdown：销毁
  context 后 `submit()` + `shutdown()`，`loaded=false`，无 GL 崩溃。
- `test_wgm_only` 在 context reset 前后断言 pass 数不增长：
  `before=2 after=2 calls=24`（桌面 `assets/passes.json` 的 `model_dup`）。
- 合并后的 DLL 3,463,302 B，SHA-256 `6D2B...A3E7`；导入库 364,908 B，
  SHA-256 `2473...FBBD`；导出表 0x185（389 个符号）。

这不是把两条分支的二进制简单覆盖：v3.4 的 Morph API 和 P0-C 的
shutdown/copy 修复都在同一个 `libwg3d.a` 里。

### 2.4 2026-12-03 动态引擎 SDK（D0–D4）

私有引擎在 `0b07128` 加入了 CPU 次级动力学层 `DynamicsBody`（浮力、阻尼、
squash/stretch、固定步长、窗口边界、点击冲量、拖拽目标跟随）。公开仓只刷新
预编译 SDK 和应用层消费端，不引入任何 solver 源码：

- `source_commit`：`0b07128eba95be8fa6849518027a4b69dccaa27d`
- `wg3d.dll`：3,541,849 B，SHA-256
  `2E1FD255D4D2E62AD2FBEC0BEFDE58153F4237E15A3E226A8BCAEB8B21ADC4B9`
- `libwg3d.dll.a`：391,120 B，SHA-256
  `343913065EAA6A7CD787D5B3D55AD5B1F2AC71F1F432BB88CF48CD266CB39E22`
- `public_headers` 新增 `include/dynamics.h`；`include/model.h` 仍保持
  只声明应用层实际调用的接口。
- `3d/main.cpp` 新增 `DynamicsBody`：左键点击 `applyImpulse`，窗口拖动差
  先进入 `DragTarget`（`x = clamp(x*0.90 - motionX*0.004, ±0.34)`，
  `y = clamp(y*0.90 + motionY*0.004, ±0.27)`）再作为 `setTarget`，每帧把
  `state().x/y/scaleX/scaleY` 乘到 `whale` 场景节点；`WHALE3D_DYNAMICS=0`
  可关闭。bounds 是 `±0.22/±0.18`，目标故意大于 bounds，持续拖动时目标能
  压到边界弹簧，窗停后 0.90 泄漏把目标拉回中心。
- 当前 `whale_girl.wgm` 的 65 关节里没有独立尾骨（`HairBack1-3`、
  `Skirt1-4` 都在，tail 不在），所以这次只接身体核心；尾鳍/胸鳍链没有
  伪造映射，留给有尾骨的资产或后续 self-skeleton 旋转扩展。
- 验收：`3d/tools/test_dynamics_consumer.py --frames 60` PASS；同一构建下
  baseline 与 impulse 同尺寸 420×620，差异 3,176 像素，
  `squash 1.0000 -> 0.9927`；第三路 `WHALE3D_TEST_BOUNDS=1` 把目标设到
  `(-0.34, 0.26)`，180 帧后 body 停在 `(-0.2200, 0.1684)`，x 正好是
  `minX=-0.22`，y 受浮力平衡影响距 `maxY=0.18` 约 0.012；与 baseline
  差异 34,332 像素。第四路 `WHALE3D_TEST_DRAG=1` 模拟 6 px/帧左移，
  180 帧后 target `x=0.240`、body `x=0.2043`，目标越界、身体贴到
  `maxX=0.22` 内侧。`test_headless_smoke.py --frames 60` PASS。

## 3. 默认分支已经从源头清理

2026-12-03 的 `e4eebea` 在公开默认分支 `main` 上删除了：

- `3d/model.cpp`、`model.h` 和所有 `model_*_backup` / `main_*_backup`；
- `3d/third_party/ozz-animation-master`（含 `ozz-build`）和 `json.hpp`；
- `3d/main.cpp`、`shell_ui.*`、`emotion_bus.*`、`sprite.*`、`whale3d.rc`；
- `3d/build*.ps1` 与 `.github/workflows/3d-build.yml`。

`main` 现在只保留 `3d/assets/`、`3d/tools/`、运行说明和第三方声明；README 的“方式二”改成从 Release 下载预编译包，不再教用户编译 `model.cpp`。旧源码仍可通过 `v3.2.0-sprite` 及更早 tag 取得（MIT），但默认分支 tip 不再新增引擎源码暴露面。

这一步不是“把旧 MIT 版本收回”，而是停止继续公开发布新的引擎实现。MIT 旧副本仍然可以被商业使用，这是改许可证无法改变的法律事实。

## 4. 许可证切换

新版本（`feat/v3.3-observe` 及后续 Release）从 `9d59f6d` 起改为 PolyForm Noncommercial 1.0.0：

- 允许：学习、修改、非商业内部部署、非营利生态扩展；
- 禁止：收费 SaaS、售卖源码、收费产品/增值服务；
- 旧版本（`v3.2.0-sprite` 及更早）仍按 MIT，见 `LICENSE-MIT` / `LICENSE-SCOPE.md`。

`main` 是 MIT 历史归档分支，不套用新许可证；新版本分支才套用。不要把两边混在一起。

## 5. DLL 已落地，C ABI 还没

当前公开 API 仍是 C++ 类 + STL：
`Model` 的 `std::string` / `std::vector` / `PoseFrame`，`RenderDevice` 的 GL 类型，
以及 `Scene` 的 header-only 结构。`wg3d.dll` 直接导出这些 C++ 符号，因此：

- 公开仓已经不再包含引擎实现源码，运行时走 DLL + 导入库；
- 但 DLL 不是稳定的 C ABI，必须用同一 w64devkit 2.11.0 / 同一 C++ 运行时构建；
- 换编译器、换 STL 版本或混用静态 libstdc++ 可能出现“链接过了、运行崩”。

下一步的 C ABI 层仍然独立：

- `wg3d_create_model` / `wg3d_destroy_model`
- `wg3d_load_cooked` / `wg3d_update` / `wg3d_draw`
- `wg3d_set_emotion` / `wg3d_set_form`
- 句柄用 `uint64_t`，不跨 DLL 传 STL 对象

这层 C ABI 是 v3.4/v3.5 的独立工作，不和当前 v3.3.0 冒烟混在一起。

## 6. 仍然公开的内容

`assets/shaders/model.frag`、`model.vert` 仍在公开树里。它们是运行时要加载的
GLSL 文本，不是这次 C++ 引擎源码边界的一部分。如果要把 shader 也当核心 IP，
下一步应做“预编译/加密 shader 包 + 运行时解包”，而不是只删文本文件；
那是单独的构建链改造，当前没做。

公共头里的 `core/math.h`、`scene.h` 等仍有 inline 泛型工具代码。它们不包含
模型加载器、骨架采样器、弹簧求解器、morph 仲裁或 pass 实现；如果要求连这些
泛型头也完全闭源，需要把 math/scene 也改成导出符号 + C ABI，成本更高。

## 7. 公开构建

```powershell
pwsh -File .\3d\build.ps1 `
  -DevkitRoot .\.toolchains\w64devkit\w64devkit `
  -SdlBase .\.toolchains\SDL3 `
  -OutFile .\build\whale3d.exe
```

不需要 `git submodule update`。公开克隆只需要：

- `vendor/wg3d/include/`
- `vendor/wg3d/bin/wg3d.dll`
- `vendor/wg3d/lib/libwg3d.dll.a`
- w64devkit 2.11.0
- SDL3 3.4.20 MinGW x86_64

已验证（2026-12-03，DLL 来自 `fe29b02`）：

- 用上述命令构建出 `build/vendor-d258b90/whale3d.exe`（1,307,648 B）和
  `wg3d.dll`（3,463,302 B）。
- `3d/tools/test_headless_smoke.py --frames 60` 与 `--frames 600` 均
  `PASS`，exit 0，`center_alpha=255`，`gl_error=0x0`。
- 600 帧日志加载 `whale_girl.wgm`（55,126 triangles，65 joints，
  114 morph targets），`clip=idle`，`face=open`，进程正常退出。
- 公开头 + 导入库 + DLL 的 Morph API 测试 29 项全 PASS；手工构建
  `test_morph_api.exe` 覆盖名称枚举、大小写查找、手动权重、happy/sad/neutral
  预设与失败回滚。
- 公开树没有 `3d/engine`，构建和运行均只使用 `vendor/wg3d/` 的
  公共头、导入库和 DLL。

## 8. 以后每次改引擎的流程

1. 在私有 `WhaleGirl3DEngine` 提交；
2. 私有 `build.ps1 -Target Windows` 先产出 `libwg3d.a`；再用同一 w64devkit
   手工链接 `wg3d.dll` 和导入库 `libwg3d.dll.a`（`--whole-archive` +
   `--export-all-symbols` + 静态 libgcc/libstdc++，见 §2.2）；
3. 只把 DLL、导入库、需要的公共头、更新后的 `engine-manifest.json` 带到公开仓；
4. `python tools/check_engine_boundary.py` 必须 `ok: true`；
5. 用公开 `3d/build.ps1` 重建应用层，跑 `3d/tools/test_headless_smoke.py`；
6. 公开仓 commit 只包含应用层、DLL、导入库、头、manifest、文档；
7. 永不把 `3d/engine/src`、`.gitmodules` 引擎条目或 `WhaleGirl3DEngine` 的源码
   重新加回公开仓。

历史保留，不跑 `git filter-repo`。

