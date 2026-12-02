# wg3d prebuilt engine SDK

This directory is the **public, source-free** boundary for the WhaleGirl 3D engine.
The engine implementation lives in the private `cnbprd/WhaleGirl3DEngine` repository.
Do not add `src/*.cpp`, `src/*.h`, or a `3d/engine` submodule back to this repository.

## Contents

- `include/` — public C++ SDK headers used by `3d/main.cpp` and the app layer.
- `lib/libwg3d.a` — prebuilt static library, built from the private engine source.
- `engine-manifest.json` — engine commit, build toolchain, byte size and SHA-256.

## Build

`3d/build.ps1` links this library directly:

```powershell
pwsh -File .\3d\build.ps1 `
  -DevkitRoot .\.toolchains\w64devkit\w64devkit `
  -SdlBase .\.toolchains\SDL3 `
  -OutFile .\build\whale3d.exe
```

Requirements:

- w64devkit 2.11.0 (`g++`, `ar`, `windres`).
- SDL3 3.4.20 MinGW x86_64 development package.
- The same compiler major/minor used to build `libwg3d.a`; the static archive is not
  an ABI-stable binary interface across arbitrary C++ compilers.

No `git submodule update` is required. A public clone must build with the committed
`libwg3d.a` and `include/` only.

## Policy

- The engine source is private. The public repo gets declarations and a compiled archive,
  not `model.cpp`, `loader_gltf.cpp`, the skeleton sampler, spring solver, or shader pass code.
- History is preserved. This repository does **not** rewrite old commits with
  `git filter-repo`. Existing forks, clones and caches may still contain source that was
  public before the engine repository was made private; that cannot be revoked.
- A DLL boundary is a later step. The current static archive is chosen because the public
  API is a C++ class/STL surface; a DLL needs a C ABI wrapper and a stable ownership model
  before it is safe to ship. See `docs/engine-boundary.md`.
