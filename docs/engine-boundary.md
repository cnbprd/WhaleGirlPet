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
  - `lib/libwg3d.a`：从私有引擎源码重编的静态库；
  - `engine-manifest.json`：私有 commit、工具链、字节数和 SHA-256；
  - `README.md`：公开构建说明与策略。
- `3d/build.ps1` 不再编译 `engine/src/model.cpp`、`render_device.cpp`、
  `platform.cpp`，改为链接 `vendor/wg3d/lib/libwg3d.a`；
- `3d/scene_json.h` 收归应用层（JSON 场景描述是应用数据层，不是引擎实现）；
- 新增 `tools/check_engine_boundary.py`：CI 在构建前检查公开树里没有
  `3d/engine`、没有 `.gitmodules` 引擎引用、没有 `vendor` 下的 `.cpp`、
  公共头没有 `../../src/` 别名、静态库哈希与 manifest 一致。

当前私有引擎提交：

```
0b48f5d3495d0566a6f3fd77b68874271cb2a188
feat(v3.3): toon outline pass, idle base pose, morph/eye calibration
```

当前预编译库：

```
vendor/wg3d/lib/libwg3d.a
1,336,280 bytes
SHA256 AA4DCC7653D8DFE939283A3A38847FA2CAB309A8FAAB4476AEC196FC00528B67
```

## 3. 为什么先静态库，不直接 DLL

当前公开 API 是 C++ 类 + STL：
`Model` 的 `std::string` / `std::vector` / `PoseFrame`，`RenderDevice` 的 GL 类型，
以及 `Scene` 的 header-only 结构。直接做成 DLL 会把这些 ABI 固定死；
换一个编译器或 STL 版本就可能出现“链接过了、运行崩”的问题。

所以这一步先做 **预编译静态库 + 公共头**，它已经满足“公开仓不放引擎实现源码”。
下一步如果要做 DLL，先加一层 C ABI：

- `wg3d_create_model` / `wg3d_destroy_model`
- `wg3d_load_cooked` / `wg3d_update` / `wg3d_draw`
- `wg3d_set_emotion` / `wg3d_set_form`
- 句柄用 `uint64_t`，不跨 DLL 传 STL 对象

这层 C ABI 是 v3.4/v3.5 的独立工作，不和当前 v3.3.0 冒烟混在一起。

## 4. 仍然公开的内容

`assets/shaders/model.frag`、`model.vert` 仍在公开树里。它们是运行时要加载的
GLSL 文本，不是这次 C++ 引擎源码边界的一部分。如果要把 shader 也当核心 IP，
下一步应做“预编译/加密 shader 包 + 运行时解包”，而不是只删文本文件；
那是单独的构建链改造，当前没做。

公共头里的 `core/math.h`、`scene.h` 等仍有 inline 泛型工具代码。它们不包含
模型加载器、骨架采样器、弹簧求解器、morph 仲裁或 pass 实现；如果要求连这些
泛型头也完全闭源，需要把 math/scene 也改成导出符号 + C ABI，成本更高。

## 5. 公开构建

```powershell
pwsh -File .\3d\build.ps1 `
  -DevkitRoot .\.toolchains\w64devkit\w64devkit `
  -SdlBase .\.toolchains\SDL3 `
  -OutFile .\build\whale3d.exe
```

不需要 `git submodule update`。公开克隆只需要：

- `vendor/wg3d/include/`
- `vendor/wg3d/lib/libwg3d.a`
- w64devkit 2.11.0
- SDL3 3.4.20 MinGW x86_64

已验证：用上述命令构建出 `build/perf/whale3d_vendor2.exe`（1,544,704 B），
headless 30 帧能加载 `whale_girl.wgm`（67,928 triangles，65 joints，114 morph
targets），`clip=idle`，`gl_error=0x0`，无崩溃。

## 6. 以后每次改引擎的流程

1. 在私有 `WhaleGirl3DEngine` 提交；
2. 用同一 w64devkit 重编 `libwg3d.a`；
3. 只把 `libwg3d.a` + 需要的公共头 + 更新后的 `engine-manifest.json` 带到公开仓；
4. `python tools/check_engine_boundary.py` 必须 `ok: true`；
5. 公开仓 commit 只包含应用层、库、头、manifest、文档；
6. 永不把 `3d/engine/src`、`.gitmodules` 引擎条目或 `WhaleGirl3DEngine` 的源码
   重新加回公开仓。

历史保留，不跑 `git filter-repo`。
