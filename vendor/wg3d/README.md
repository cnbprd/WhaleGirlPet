# wg3d prebuilt engine SDK

This directory is the **public, source-free** boundary for the WhaleGirl 3D engine.
The engine implementation lives in the private `cnbprd/WhaleGirl3DEngine` repository.
Do not add `src/*.cpp`, `src/*.h`, or a `3d/engine` submodule back to this repository.

## Contents

Engine **0.83.0**, vendored 2026-12-16 from `main` (`d7f7fd4`, tag `v0.83.0`).

Since 0.76.0 the public surface grew seven times, all purely additive (no
removals or signature changes; the static-archive symbol baseline went
422 -> 468 -> 469 -> 472 -> 474 -> 482 -> 483):

- 0.77.0 — skinning palette: `Model::setSkinPalette`, `skinPalette`,
  `skinJointCount` lift the 128-joint uniform cap via an RGBA32F palette texture.
- 0.78.0 — clip transport: `Model::setClipSpeed`, `clipSpeed`, `setClipTime`,
  `clipTime`, `clipDuration` let a host own clip phase (pause / speed / seek).
- 0.79.0 — skin-palette upload dedupe: batches that share a skin now upload the
  palette once per draw instead of once per batch, and `Model::paletteUploads()`
  reports how many uploads the last `draw()` issued (`WHALE3D_PALETTE_DEDUPE=0`
  restores the per-batch behaviour for A/B).
- 0.79.1 — package fix, no API change: the CMake targets now export their SDL3
  include/link dependency and the platform libraries (`cabinet` for the cooked-asset
  decompression), so a consumer can link `wg3d::core` from one install prefix
  instead of adding `find_package(SDL3)` and a second prefix. Headers are identical
  to 0.79.0 apart from `version.h`.
- 0.80.0 — clip fade: `setClipFadeSeconds` / `clipFadeSeconds` / `clipFadeWeight`
  let the host override the idle⇄walk crossfade length (clamped to `[0, 2]`, `0` =
  hard cut, negative restores the asset value), and the procedural idle layer now
  rides the same weight instead of dropping out on the first frame.
- 0.81.0 — gait blend: `setClipBlend(w)` mixes idle and walk by a host weight
  (`0` idle, `1` walk, negative releases) so a walk cycle can follow stick or speed
  without a timed switch; the pose is a pure function of the weight.
- 0.82.0 — named clips: every glTF animation in the cooked asset is baked onto the
  self skeleton, so `clipNames()` lists them and `setClip(name)` / `nextClip()` play
  any of them, not just `idle`/`walk`. Container format went to v7 (v4–v6 still
  load); asset clips that collide with a procedural name gain an `#asset` suffix.
- 0.83.0 — unanimated-joint inheritance: a clip that drives only part of the rig
  keeps the idle pose on the rest instead of snapping those joints to rest
  (`WHALE3D_CLIP_INHERIT=0` restores the old behaviour). This is what makes a
  half-body gesture usable on the desktop pet.

- `include/` — public SDK headers, two layouts that describe the same contract:
  - `include/wg3d/` — the canonical namespaced headers (`wg3d/model.h`, …), plus
    `wg3d/version.h` (API version) and `wg3d/c_api.h` (C ABI v1).
  - `include/` top level and `include/core/` — flat compatibility copies of the
    same headers (byte-identical content, not forwarding shims). `3d/build.ps1`
    puts only `vendor/wg3d/include` on the include path, so `#include "model.h"`
    keeps working unchanged.
- `bin/wg3d.dll` — prebuilt engine runtime, built from the private engine source.
- `lib/libwg3d.dll.a` — import library for `wg3d.dll`; it contains no engine code.
- `engine-manifest.json` — engine commit/tag, API and C ABI version, build toolchain,
  byte size and SHA-256, header list. Regenerate with the engine's
  `tools/make-vendor-manifest.ps1`; do not copy it forward on upgrade.
- The only public header this consumer used before 0.68.0 that no longer exists is
  `core/input_source.h`. `3d/` never included it, so the removal is inert here
  (it was an input-source abstraction the engine moved to its internals).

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
- The same compiler major/minor used to build `wg3d.dll`. The DLL still exports the
  C++ class surface, which is **not** a stable ABI across arbitrary compilers. The
  stable non-C++ entry is C ABI v1 (`include/wg3d/c_api.h`), which covers only the
  headless data layer — version identity, per-thread error string, `SceneDesc`,
  and scene JSON load/save. It deliberately does not expose `App`, `Model`,
  `RenderDevice` or animation sampling (GL handles and context lifetime cannot
  cross a C pointer).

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
- C ABI v1 exists as of 0.68.0 but is scoped to the headless data layer; the GL
  side (`App`/`Model`/`RenderDevice`) still has to be built with the same toolchain
  as the app. See the engine's `API_CONTRACT.md` §3.1 and `docs/engine-boundary.md`.
