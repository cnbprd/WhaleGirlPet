# 引擎源码边界（main / v3.2 回填）

## 1. 这次处理的是哪个分支

这份文档约束 **公开默认分支 `main`**。此前 `feat/v3.3-observe` 已经用
`vendor/wg3d/` 的 DLL + 导入库把引擎实现移出公开树，但 `main` 仍是
v3.2 的树：`3d/model.cpp`（88 KB）和 `3d/model_self_backup.cpp` 等文件仍在
公开索引里。默认分支才是访客第一眼看到的代码，因此这里单独回填边界。

## 2. 这次改了什么

- 新增 `vendor/wg3d-main/lib/libwg3d_main.a`：从公开 `main` 的
  `3d/model.cpp` 预编译的静态库；
- `3d/build.ps1` 不再编译 `model.cpp`，改为链接上述静态库；
- 从公开索引移除：
  - `3d/model.cpp`
  - `3d/model_self_backup.cpp/.h`
  - `3d/model_pre_inplace.cpp/.h`
  - `3d/model_pre_tray_backup.cpp/.h`
  - `3d/build_self_backup.ps1`
- 新增 `tools/check_engine_boundary.py`：CI 在构建前检查公开树里没有
  `3d/engine`、没有 `.gitmodules` 引擎引用、没有上述实现源码、没有
  `vendor/wg3d-main` 下的 `.cpp`，并校验静态库哈希与 manifest 一致；
- 新增 `vendor/wg3d-main/engine-manifest.json` 和 `README.md`，记录
  编译来源、工具链、字节数和 SHA-256。

## 3. 为什么用静态库而不是 DLL

v3.2 的 `main.cpp` 直接使用 `Model::load()` 加载 `.vrm/.glb`，而 v3.3+
的私有 DLL 运行时已经切到 cooked `.wgm`。把 v3.2 直接改成 DLL 会同时改变
资源格式和加载路径，风险大于收益。静态库保持 v3.2 的 API、资源格式和
link 方式不变，只把“实现源码是否出现在公开树”这一点切开。

这是**源码边界**，不是 ABI 边界：静态库仍用同一套 w64devkit 2.11.0 /
`-DWHALE3D_USE_OZZ` 构建，公开构建仍链接 `3d/third_party/ozz-build` 下的
ozz 归档。

## 4. 已经公开的部分不能收回

`3d/model.cpp` 及备份文件在旧 commit 里已经公开。删除当前树中的文件，
不会让旧 commit、fork、clone 或 CI 缓存里的源码变成秘密；本仓库不运行
`git filter-repo`，也不把“删文件”说成“恢复秘密性”。

这次动作只做三件事：

1. 当前 `main` 树不再新增/继续携带引擎实现源码；
2. 以后新提交的引擎实现只进私有 `WhaleGirl3DEngine`；
3. 公开构建仍可复现，但只拿到预编译归档和公共头。

## 5. 许可证边界

旧 commit 仍按当时的 MIT 许可存在，不能撤回。新版本若要改许可证，应在
单独的提交里处理，并同时写清：

- 桌宠应用层代码的许可；
- `vendor/wg3d-main/lib/libwg3d_main.a` 作为预编译引擎产物的许可；
- 第三方组件（SDL3、ozz、nlohmann/json、stb_image）各自的许可义务。

在许可证文件真正提交前，不要对外宣称“已经闭源”或“已经改为非商业许可”。

## 6. 构建与验证

本次在独立工作树 `close/main-engine-boundary` 上验证：

```powershell
pwsh -File .\3d\build.ps1 `
  -DevkitRoot .\.toolchains\w64devkit `
  -SdlBase .\.toolchains\SDL3 `
  -OutFile .\build\boundary\whale3d_main_boundary.exe
```

结果：构建退出码 0，`whale3d_main_boundary.exe` 1,461,248 B。静态库
746,678 B，SHA-256
`6525D69B3AA27694128560A48839F3AE4CC74A11AE31EA481408C596198F976F`。
运行时冒烟受本机已有 `WhaleGirlPet3D` 单实例互斥体阻挡，未能启动第二只
桌宠；构建链接已验证，运行时要等关闭现有实例后再做一次实机冒烟。

## 7. 以后每次改 main 引擎的流程

1. 在私有 `WhaleGirl3DEngine` 提交；
2. 用同一 w64devkit 重编 `libwg3d_main.a`；
3. 只把归档、更新后的 `engine-manifest.json` 和必要的公共头带到公开仓；
4. `python tools/check_engine_boundary.py` 必须 `ok: true`；
5. 公开 commit 只包含应用层、归档、manifest、文档；
6. 永不把 `3d/model.cpp`、`3d/engine/src`、`.gitmodules` 引擎条目或
   `WhaleGirl3DEngine` 源码重新加回公开仓。
