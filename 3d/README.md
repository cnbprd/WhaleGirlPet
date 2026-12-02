# 3D 运行层（默认分支）

> 这个分支的 3D 引擎实现已经移入私有仓库，公开树不再包含 `model.cpp`、`model.h`、ozz 源码或 3D 构建脚本。默认分支只保留运行说明、资源和历史文档。

## 运行

从 [Releases](https://github.com/cnbprd/WhaleGirlPet/releases/latest) 下载安装包或便携包，运行其中的 `whale3d.exe`。`wg3d.dll` 与 `SDL3.dll` 必须和 exe 放在同一目录；安装器会处理。

## 源码

- 3D 引擎源码：私有仓库，不公开，不随本分支分发。
- 3D 应用层（`main.cpp`、托盘/UI、情绪总线、sprite 层）与预编译 DLL 的构建方式：见 `feat/v3.3-observe` 分支的 `vendor/wg3d/` 与 `3d/build.ps1`。
- 历史 MIT 版本：`v3.2.0-sprite` 及更早的 tag 仍保留当时的源码，可按 MIT 使用；这些旧副本的许可不会被新版本收回。

## 资源与许可

- `assets/` 立绘、表情、音效仅限个人非商业使用，角色权利归原权利方，见根目录 `ASSET-NOTICE.md`。
- 第三方组件许可见 `THIRD_PARTY_NOTICES.txt`。
- 代码许可分界见根目录 `LICENSE-SCOPE.md`：新版本为 PolyForm Noncommercial，旧版本为 MIT。

## 说明

这个分支不再提供 3D 源码构建。想复现旧版，请 checkout `v3.2.0-sprite`；想跟进新版本，请看 `feat/v3.3-observe` 或后续 Release。
