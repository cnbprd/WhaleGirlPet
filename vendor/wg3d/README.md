# wg3d prebuilt engine SDK

This directory is the **public, source-free** boundary for the WhaleGirl 3D engine.
The engine implementation lives in the private `cnbprd/WhaleGirl3DEngine` repository.
Do not add `src/*.cpp`, `src/*.h`, or a `3d/engine` submodule back to this repository.

## Contents

- `include/` — public C++ SDK headers used by `3d/main.cpp` and the app layer.
  This includes `dynamics.h`, the source-free `DynamicsBody` / `DynamicsChain`
  contract used by the desktop-pet squash/inertia consumer.
- `bin/wg3d.dll` — prebuilt engine runtime, built from the private engine source.
- `lib/libwg3d.dll.a` — import library for `wg3d.dll`; it contains no engine code.
- `engine-manifest.json` — engine commit, build toolchain, byte size and SHA-256.

## Build

`3d/build.ps1` links the import library and deploys the DLL:

```powershell
pwsh -File .\3d\build.ps1 `
  -DevkitRoot .\.toolchains\w64devkit\w64devkit `
  -SdlBase .\.toolchains\SDL3 `
  -OutFile .\build\whale3d.exe
```

Requirements:

- w64devkit 2.11.0 (`g++`, `ar`, `windres`).
- SDL3 3.4.20 MinGW x86_64 development package.
- The same compiler major/minor used to build `wg3d.dll`. The DLL exports the C++
  class surface and is **not** a stable C ABI across arbitrary compilers; a C ABI
  wrapper is a later step.

No `git submodule update` is required. A public clone must build with the committed
`wg3d.dll`, `libwg3d.dll.a` and `include/` only. `wg3d.dll` must sit next to
`whale3d.exe` at runtime.

## License

`wg3d.dll`, `libwg3d.dll.a`, and the public headers are used under a separate
project-specific permission from the WhaleGirl3DEngine copyright holder. They are
**not** licensed under WhaleGirlPet's root PolyForm Noncommercial license; that
license covers WhaleGirlPet's own code only. See
[`THIRD_PARTY_WHALEGIRL3DENGINE.md`](../../THIRD_PARTY_WHALEGIRL3DENGINE.md).

The engine source itself is proprietary and is not licensed to you. Third-party
components inside the DLL remain under their own licenses; see
`3d/THIRD_PARTY_NOTICES.txt`. Receiving the DLL does not grant any right to
reverse engineer, decompile, or extract the engine source.

## Policy

- The engine source is private. The public repo gets declarations, an import library
  and a compiled DLL, not `model.cpp`, `loader_gltf.cpp`, the skeleton sampler, spring
  solver, or shader pass code.
- History is preserved. This repository does **not** rewrite old commits with
  `git filter-repo`. Existing forks, clones and caches may still contain source that was
  public before the engine repository was made private; that cannot be revoked.
- A C ABI DLL surface is still a later step. The current DLL exports the C++ classes and
  must be built with the same toolchain as the app; see `docs/engine-boundary.md`.
