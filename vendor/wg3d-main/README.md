# wg3d-main prebuilt engine library

This directory is the source-free boundary for the **v3.2 mainline** of the
WhaleGirl 3D engine.

`lib/libwg3d_main.a` is a static archive compiled from the last public
`3d/model.cpp` before that file was removed from the public tree. It exists so
the v3.2 app layer can keep building without compiling engine implementation
source in the public repository.

## What is in this directory

- `lib/libwg3d_main.a` — prebuilt engine implementation (archive).
- `engine-manifest.json` — source commit, toolchain, byte size and SHA-256.

The public API header stays at `3d/model.h`; the app already includes it.

## Build

`3d/build.ps1` links the archive instead of compiling `3d/model.cpp`:

```powershell
pwsh -File .\3d\build.ps1 `
  -DevkitRoot .\.toolchains\w64devkit `
  -SdlBase .\.toolchains\SDL3 `
  -OutFile .\build\whale3d.exe
```

The archive was built with w64devkit 2.11.0 and the same `-DWHALE3D_USE_OZZ`
configuration as the v3.2 app. The public build still links the ozz archives
under `3d/third_party/ozz-build`, because the prebuilt engine references them.

## Boundary rules

- Do not add `3d/model.cpp`, `3d/loader_gltf.cpp`, `3d/render_device.cpp`,
  `3d/platform.cpp`, or any `model_*backup*` source back to this repository.
- Do not add a `3d/engine` submodule or a `.gitmodules` entry pointing at the
  private engine repository.
- `tools/check_engine_boundary.py` enforces these rules in CI.

## History

The source of this archive was public before this boundary. Old commits, forks,
clones and caches can still contain it; removing the file now cannot make that
old source secret again. This repository does **not** run `git filter-repo` or
pretend the old source can be revoked.
