# 鲸鱼娘 3D 引擎（stage 10: VRM body + spring bones + emotion bus）

**Engine name: 鲸鱼娘.** The executable keeps the historical filename `whale3d.exe` so existing packaging, shortcuts and scripts do not break; the visible window title, overlay title and documentation use 鲸鱼娘.

This is the ninth 3D footing. It keeps the deliberately small SDL3/OpenGL shell and adds the first **body layer**:

- SDL3 creates a borderless, always-on-top, per-pixel transparent window.
- OpenGL 3.3 core draws a 2,076-triangle skinned low-poly whale girl with idle and walk clips.
- The primary character file is now `assets/models/whale_girl.vrm` (3,117,976 B), a minimal **VRM 1.0** container generated from the existing GLB by `tools/make_whale_girl_vrm.py`: 22 humanoid bones and four spring chains (`hairBack`, `pigL`, `pigR`, `skirt`), with `Skirt1..4` added under Hips for the underskirt.
- Animation sampling is internal to the precompiled engine DLL; the old ozz archives are neither linked nor needed. No glTF importer, game engine, blend tree or IK layer is pulled in.
- VRM `VRMC_springBone` is parsed at load time and solved every frame as a damped angular spring. Window drag displacement feeds the solver as inertial input; the visual result is independent of the base idle clip. `WHALE3D_SPRING=0` disables the layer for A/B measurement.
- The face is a 4-frame atlas (open / blink / smile / open-mouth) sampled by a shader UV offset. Auto blink is driven by the shell; `E` toggles smile and `B` triggers a blink.
- **v3.2 step 1:** a localhost UDP emotion bus (`127.0.0.1:47832`) accepts `{"emotion":"happy","intensity":0.8,"source":"llm"}` and maps it to the atlas frames 0/1/2. It is data-only; ASR/LLM/TTS stay outside the render process. See `docs/3d-emotion-bus.md`.
- **v3.2 step 1b/4:** emotion changes cross-fade over 0.16 s, and `intensity` is the actual neutral↔smile blend amplitude. `curve.attack_ms` / `release_ms` default to 180 / 420 ms; 0.8 means 80% smile, not a binary face swap.
- **v3.2 step 5:** optional `gaze` / `lean` pose layer rotates `head/neck` and `spine/chest` locally after animation sampling. It is a small-angle approximation, not eye-bone tracking; absent fields reset to zero. Targets enter and release through the same 180 / 420 ms linear envelopes, and `PoseTrace` confirms the intermediate frames.
- **v3.2 sprite:** the 2D card atlas is now a screen-space decoration layer inside the 3D loop. A UDP frame `card` + `card_ttl_ms` selects one manifest id (`expression/happy`, `action/wave`, …); the layer reads `assets/2d_bridge/manifest.json`, uploads `atlas.png` once, and draws one alpha-blended quad at the lower-right. It is drawn after the model-only hit-mask read, so the card is visible but click-through; unknown ids are rejected. See `docs/sprite-layer.md`.
- **v3.3 mouth:** optional `speaking:true` in the same UDP frame drives face frame 0 → dedicated mouth-open frame 3 (frame 0's open eyes + a scaled mouth patch), so the eyes do not move with the mouth. `level:0..1` is the main driver: the TTS RMS envelope is smoothed with attack/release and sets the opening; a small 5.5 Hz flutter only prevents a frozen mouth. The runtime prefers the sibling `_whale_girl_atlas.png` over the GLB's embedded atlas because the GLB snapshot still has a blank fourth frame; body shading uses vertex colors, not that atlas strip. `WHALE3D_SPEAK_MOUTH=0` disables it. This is still an atlas-frame placeholder, not BlendShape or phoneme lip-sync.
- **v3.3 route A negative faces:** an optional sidecar `assets/models/_whale_girl_face_neg.png` carries four 512×256 cells: sad closed, angry closed, sad open, angry open. `sad` / `angry` / `tired` / `sleepy` / `bored` emotion packets blend the matching cell over the base face; the open cell is mixed by the same TTS speaking envelope, so a negative reply still moves its mouth. If the sidecar is absent, the renderer logs `Negative faces: optional sidecar missing` and keeps the original atlas. This is still UV-atlas blending, not a facial rig, BlendShape or phoneme viseme set.
- **v3.3 cook:** packaged builds carry `content.json` next to the exe. The content-manifest check (`content_manifest.cpp`, private engine repo) verifies its 3 asset hashes at startup (BCrypt SHA256), rejects a mismatch, and falls back to legacy paths when the manifest is absent. It does not replace the VRM/manifest loaders. See `docs/stage3-closeout.md`. The card-count guard only requires a positive count that matches the id list — the old hard-coded `17` failed every package once the atlas reached 18 cards, behind green cook and stage-verify results.
- **v3.3 CI (historical):** `.github/workflows/3d-build.yml` previously built the app layer against the prebuilt engine DLL (`vendor/wg3d/bin/wg3d.dll` + `vendor/wg3d/lib/libwg3d.dll.a`). That source-build workflow, like the shell source, has moved to the private engine repo; the public tree no longer ships it. The boundary gate `tools/check_engine_boundary.py` remains here and rejects engine source that leaks back into the public tree. Recorded first green run before the boundary change: `46304852558` on `19a4ab2`, artifact `whale3d-whale-girl-v3.3.0-ci.zip`, 4,954,241 B, SHA256 `73EFAA32EBEF26E699293ACB9861FC194A66D4E77758F848726662FCAEC3C07A`.
- **v3.3 hair cap:** the shipped humanforge wig is front-facing only, so the back of the skull relies on `HairCapMesh`. The old generator cast rays from a single point inside the head and hit 358 of 3168 bins, which left the occiput bare in the 180° view. It now bins body vertices (`CAP_SAMPLE=verts`, 1258 hits), cuts the nape on a curved line (`CAP_BACK_Z`, `CAP_FRONT_Z`), and spends its thickness only behind the ear axis (`cap_offset_at`). The 180° frame is covered from crown to nape; the front keeps the thin fringe. See §10 of `docs/1c-route-b-rebuild-spec.md`.

- **v3.3 bodice:** the shipped humanforge bodice was a rigid shell that sat 11 mm *inside* the bust, so its armpit edge read as a pointed fin in side view and no clamp, shrinkwrap or face-delete could fix it (nine post-process attempts, all documented). `ClothBodice` is now rebuilt from scratch by `build/build_bodice_loft.py`: the torso silhouette is measured slice by slice (half width, front, back) between z 0.995 and 1.330, smoothed along z, and lofted as a 96×18 elliptical band with a narrow sweetheart dip, a 6 mm skin offset, front-only bust inflation and a 2 mm inward `Solidify`. The fin is gone, the band is 3,456 verts / 3,456 faces, and the pair of skin wedges left at the shoulder corners is the armpit hollow, not a hole. See §十四 of `docs/1c-route-b-rebuild-spec.md`.

- **v3.3 hosted mode:** the renderer can be a child of the Qt app instead of a peer. `app/pet3d_host.py` starts it with `WHALE3D_HOSTED=1`, binds it to a `KILL_ON_JOB_CLOSE` Job Object, polls every 2 s, restarts with backoff up to 3 times and reaps it on quit; the shell UI (`shell_ui.cpp`, private engine repo) then skips the tray icon and the `TaskbarCreated` re-add, keeping only the window subclass and hit-test. Direct launches are unchanged and still own their tray. Opt-in for now: `WHALE3D_PET=hosted`.
- The shell has a **native Win32 tray icon, native popup menu and native modal settings page**. No Qt, no PySide6, no UI toolkit.
- Model switching is a same-process, same-GL-context **model cache**: the first load of a path builds an `Impl`, and switching to a cached path only changes the active pointer. No window hide, no helper, no blank frame.
- The window is borderless, always on top, non-focus-stealing, and draggable with the left mouse button. Right-click opens the tray menu instead of quitting immediately. Only pixels whose alpha is above 16 belong to the Win32 window region, so transparent corners and gaps pass clicks through to the window below.

## Build

> **Public tree boundary:** this checkout does **not** carry the shell/engine C++ source, the build script, or a C++ toolchain. The `whale3d.exe` executable is produced by the private engine repository and shipped together with this tree's assets and Python tools. A public clone cannot compile `whale3d.exe` from this checkout; build the executable there.

What this public tree carries for the 3D layer:

- `vendor/wg3d/` — precompiled `wg3d.dll`, its C API headers (`include/`), import library (`lib/libwg3d.dll.a`) and `engine-manifest.json` (API version, source commit, SHA256/bytes).
- `3d/assets/` — cooked `.wgm` models, texture sidecars, atlas and UI assets.
- `3d/tools/` — Python/PS1 acceptance and cook probes run against a shipped exe; probes that need in-tree C++ source print `SKIP` in a public checkout.
- `app/pet3d_host.py` — Qt host that locates and launches the shipped `whale3d.exe`.

The SDL3/OpenGL shell and the engine implementation (`model/glTF` loader, skeleton sampler, springs, pass code) live in the private engine repo. The runtime loads skeleton, clips and sampling from the engine DLL; the legacy ozz archives are neither tracked nor needed.

## Run

```powershell
F:\WhaleGirlPet\3d\whale3d.exe
```

`SDL3.dll` must sit next to `whale3d.exe`; the model is resolved relative to the exe (`assets/models/whale_girl.wgm`), and the tray icon from `assets/ui/pet.ico`. The runtime is **cooked-only** since engine step 26.1: it loads the `.wgm` container; `.vrm`/`.glb` are private cook inputs, not runtime fallbacks (passing one on the command line fails with `Cooked load failed`). The public package ships a cooked container; the `whale3d-cook.exe` tool is a private engine build artifact, not part of the public SDK. An explicit model path can be passed as the first argument.

Optional runtime switches:

```powershell
$env:WHALE3D_ANIMATOR = 'self'  # default and only shipped path; 'ozz' is rejected by the current DLL
$env:WHALE3D_CLIP = 'idle'      # default; 'walk' plays the 2-second technical clip
$env:WHALE3D_FACE = 'auto'      # auto blink; or open / blink / smile / sad / angry for a fixed frame
$env:WHALE3D_SPRING = '0'       # disable VRM spring bones for A/B; default on
$env:WHALE3D_IDLE_BREATH = '0'  # disable the small procedural idle breath layer
$env:WHALE3D_SPEAK_MOUTH = '0'  # disable the coarse TTS mouth flap
$env:WHALE3D_EMOTION_TRACE = '1' # log current/target intensity every ~10 ms (acceptance only)
$env:WHALE3D_CARD = 'expression/happy' # dev test: force one card without UDP
$env:WHALE3D_CARD_TTL = '6000'    # dev test: forced card lifetime in ms
```

While the window has focus, `W` cycles `idle → walk`, `O` toggles `ozz ↔ self`, `E` toggles the smile frame and `B` triggers a blink. The log line reports `fps`, `triangles`, `update_us`, `animator`, `clip` and `face` once per second.

## Emotion bus (v3.2 step 1 + 1b + 4 + 5)

The 3D process listens on `udp://127.0.0.1:47832` (override with `WHALE3D_EMOTION_PORT`) for a small JSON frame:

```json
{"emotion":"happy","intensity":0.8,"source":"llm","curve":{"attack_ms":180,"release_ms":420},"gaze":{"x":0.8,"y":-0.1,"weight":1.0},"lean":{"x":0.8,"y":0.0,"weight":0.8}}
```

Inject one manually while the pet is running:

```powershell
.venv\Scripts\python.exe 3d\tools\send_emotion.py happy 0.8 --attack-ms 180 --release-ms 420
.venv\Scripts\python.exe 3d\tools\send_emotion.py neutral 0 --gaze-x 0.8 --gaze-y -0.1 --gaze-weight 1
.venv\Scripts\python.exe 3d\tools\send_emotion.py neutral 0 --lean-x 0.8 --lean-weight 0.8
```

The log then shows `Emotion: happy intensity=0.80 attack=180ms release=420ms source=manual face=smile`. Positive emotions blend neutral→smile by `intensity`; `sad` / `angry` (and the low-energy `tired` / `sleepy` / `bored`) blend the optional negative sidecar over the base face, and neutral releases both overlays back to zero. The shader cross-fades the two atlas frames over 0.16 s, while `curve` controls the amplitude envelope. `gaze` and `lean` are optional nested objects: x/y are clamped to [-1,1], weight to [0,1]; an object with no `weight` defaults to 1.0, while a missing object resets that layer to zero. At startup the log prints `Pose bones: head=5 neck=4 spine=2 chest=3`. Both the default ozz sampler and the in-house `self` sampler apply the pose offsets. This is a local-rotation approximation: it turns the head/neck rather than the eyes alone. Targets are smoothed with 180 ms attack / 420 ms release; `WHALE3D_POSE_TRACE=1` prints the current values. ASR now has single-shot and explicit VAD continuous-turn input in `app/asr_service.py` (off by default, faster-whisper with SAPI fallback); streaming word-by-word recognition and true lip-sync remain later work. See `docs/3d-emotion-bus.md`.

## Tray, menu and settings

The tray icon is registered with `Shell_NotifyIconW` on the SDL window's Win32 `HWND`, obtained through `SDL_GetWindowProperties`. The window procedure is subclassed with `SetWindowLongPtrW` so the app receives tray callbacks without a second window class.

On Windows 11 the per-app visibility flag lives at `HKCU\Control Panel\NotifyIconSettings\<hash>\IsPromoted`. `ShellUi::promoteTrayIcon` enumerates that key, matches `ExecutablePath` against the running exe, and writes `IsPromoted=1` as a DWORD. Explorer applies it on its next start (restart Explorer or sign in); the current machine was restarted once and the crop of `(1611,0)-(1643,48)` now shows the blue-haired whale girl, not the overflow chevron.

- **Left-click the tray icon** toggles the pet window.
- **Right-click the tray icon** opens a native popup menu: `隐藏窗口 / 显示窗口`, `动画：切到 Walk / Idle`, an expression submenu (`自动表情 / Open / Blink / Smile`), `设置…`, `退出`.
- **Right-click the pet** opens the same native menu.
- **Settings** is a native modal Win32 window titled `鲸鱼娘 · 设置`. It uses only `COMBOBOX`, `BUTTON` and `STATIC` controls:
  - 模型: `鲸鱼娘 v1 (VRM)` (`whale_girl.vrm`) or `方块占位` (`placeholder.glb`)
  - 动画: `idle` / `walk`
  - 表情: `auto` / `open` / `blink` / `smile`
  - 采样器: `ozz` / `self`
  - 状态行 shows the current combination and triangle/joint counts
  - `应用` / `关闭`
- The settings client area is 420×360; the outer window is about 426×389. The button row is at y=300, leaving room below for native DPI/font growth.

Two Win32 details are handled explicitly:

1. With `NOTIFYICON_VERSION_4`, the low word of the tray callback `lParam` carries the message; comparing the full `lParam` to `WM_LBUTTONUP` never matches. The code uses `LOWORD(lParam)`.
2. `TrackPopupMenu` uses `TPM_RETURNCMD | TPM_NONOTIFY`, so the selected command comes back as the return value, not as `WM_COMMAND`. The code calls `handleCommand(command)` on that return value.

`SetForegroundWindow` fails for a `SDL_WINDOW_NOT_FOCUSABLE` window, which leaves the menu stuck open after clicking outside. The shell temporarily clears `WS_EX_NOACTIVATE`, calls `SetWindowPos(...SWP_FRAMECHANGED)`, and wraps `SetForegroundWindow` in `AttachThreadInput(foregroundThread, currentThread, TRUE)`, then restores the exstyle. A `SDL_SetWindowFocusable` approach was tried and rejected because it crashed in `SDL_QuitFilesystem`.

## Alpha hit region and click-through

The window still paints a 420×620 transparent frame, but it no longer accepts clicks over the whole rectangle. Each frame the shell (`main.cpp`, private engine repo) reads back the RGBA alpha of the rendered back buffer into a 420×620 mask (`hitMask`, about 1.04 MB), using `glReadBuffer(GL_BACK)` + `glReadPixels`. `ShellUi::setHitTest` receives the mask and converts client coordinates to mask coordinates; alpha > 16 counts as the character.

Two layers use that mask:

1. `WM_NCHITTEST` returns `HTCLIENT` over character pixels and `HTTRANSPARENT` elsewhere. This is a subclassed Win32 check, independent of SDL's hit test.
2. Because `HTTRANSPARENT` is guaranteed only for windows owned by the same thread, `ShellUi::updateWindowRegion` also builds a horizontal-run `GDI` region with `ExtCreateRegion` from the alpha mask and calls `SetWindowRgn` every 6 frames. Transparent pixels are outside the Win32 window region, so the OS routes clicks to the window below across process boundaries.

Measured:

- `SendMessageW(WM_NCHITTEST)` at character center returns `1` (`HTCLIENT`).
- At the top-left corner, bottom edge and the gap between legs it returns `-1` (`HTTRANSPARENT`).
- `WindowFromPoint` at a transparent corner no longer returns the pet HWND; in a clean topmost-underlay run it returned the test underlay's child `BUTTON`, while the character center still returned the pet `SDL_app` HWND. In an earlier package run with an existing Notepad over the test area it returned that Notepad's `RichEditD2DPT`, also a different process.
- OS-level cursor test (`SetCursorPos` + `mouse_event`, not `PostMessage`): a click at the transparent corner produced `BN_CLICKED id=1 count=1` on the underlay button; a drag starting at the character center moved the pet `(1200,300)-(1620,920)` → `(1235,325)-(1655,945)` and the underlay click count stayed 1. This closes the real-mouse sanity check; it is synthetic OS input rather than a physical hand.
- A drag that starts on the character still moves the window (`(1420,430)-(1840,1050)` → `(1460,450)-(1880,1070)`).
- Screenshot: `docs/_3d_hit_region.png`; log: `3d/region_accept.err.log`; real-mouse log: `3d/real_mouse_accept.log`.
- FPS with mask readback and region updates: 26.8 first sample, then 28.8–29.0.
- Private bytes with mask: 97,366,016 at 5 s, 96,624,640 at 10 s; RSS 70.7 MB. The in-place cache raises the steady baseline to about 98.0–98.2 MB, still below 100 MB.

## Model switching and memory

The first in-process `Model::load` path cleared all CPU state before parsing, but every switch deleted and recreated the shader program plus VBO/EBO/VAO/texture objects. The driver kept those allocations around: whale → placeholder → whale raised private bytes from 95,662,080 to **100,499,456**, then **102,600,704** at idle. That version is now historical.

The current path is a real in-place **model cache**: `Model` owns a vector of `Impl`s. The first load of a path builds one `Impl`; switching to a path already in the cache only changes the active `Impl*`. The same window, same Win32 `HWND` and same OpenGL context stay alive. There is no `SDL_HideWindow`, no `--relaunch` helper and no blank frame. Only a new path pays a load cost (measured 4 ms for placeholder; a cache hit is 0 ms).

`ShellUi::restartWithModel` and `--relaunch` are kept as an optional A/B/fallback path, selected only with `WHALE3D_SWITCH=relaunch`. The helper waits for the old process to exit, then starts the new pet; it is not used by the default Apply button. Its measured numbers remain: helper 2,064,384 B private, old+helper peak 97.3–97.5 MB, new pet ready 1.55–1.61 s.

The old process exit crash was not caused by the tray. It was a double free in the shell (`main.cpp`, private engine repo): `SDL_GetBasePath()` returns an internal pointer owned by `SDL_QuitFilesystem`, and the old code called `SDL_free` on it. GDB showed `SDL_Quit_REAL → SDL_QuitFilesystem → msvcrt!free` and `0xC0000374` (`STATUS_HEAP_CORRUPTION`). Removing that `SDL_free` made direct exit, tray-menu exit and settings-close-then-exit all return 0. The old expression package contained the same bug; it was inherited from the 2D→3D base, not introduced by the tray.

## VRM body and spring bones

`whale_girl.vrm` is a minimal VRM 1.0 container, not a full VRM avatar: it declares `VRMC_vrm` (22 humanoid bones) and `VRMC_springBone` (four chains: `hairBack`, `pigL`, `pigR`, `skirt`), and keeps the original mesh, skin, atlas and idle clip. The engine (`model.cpp`, private engine repo) parses both VRM 1.0 `extensions.VRMC_springBone.springs[].joints` and VRM 0.x `extensions.VRM.springBone.boneGroups[].bones`; if neither exists, it falls back to the named chains in the GLB.

Per frame the solver integrates a damped angular spring with semi-implicit Euler:

```text
accel = -k * (angle - target) - drag * velocity
velocity += accel * dt
angle += velocity * dt
```

The target is driven by the window's per-frame displacement (`setMotionInput(dx, dy)`) plus a small breathing sine. The root bone is rotated, then the tip is reconstructed from `newRoot * inverse(oldRoot) * oldTip`, so the chain swings as a unit rather than each bone rotating independently. VRM `stiffness` / `dragForce` are mapped to `k = 50 + stiffness * 100` and `drag = 9 + dragForce * 20`.

`3d/spring_accept.py` runs two otherwise identical processes with the base clip frozen (`WHALE3D_FREEZE=1`), one with `WHALE3D_SPRING=0` and one with it enabled. The three captured pairs are saved as `docs/_3d_spring_off_*.png` and `docs/_3d_spring_on_*.png`; the per-frame mean RGB deltas were `0.797`, `0.765`, `1.523`, and the frame-2 region sums were `14.3` over the hair/head crop and `96.7` over the tail crop. The tail visibly lifts in the on frame; the hair/head region also differs. This is screen-level evidence, not a formal spring-physics benchmark.

## Measured on this machine (2026-11-26/27)

Hardware: NVIDIA GTX 1060 6GB, driver 582.78, OpenGL 3.3.0.

| Item | Measurement |
| :--- | :--- |
| `whale3d.exe` (v3.3.0-observe, current local build) | 1,426,944 bytes (1.36 MiB), GUI subsystem 2, `3.3.0.0` version resource, FileDescription `WhaleGirl desktop pet`; same feature set as the v3.2 sprite build plus the v3.3 decouple work (core/math, scene, headless frame loop) |
| exe SHA256 (v3.3.0-observe) | `BEE30ED1FAD7843A0D8DDD9CB0CA87D1A0DE2F2141DF0F7D865F380055D11025` |
| `whale3d.exe` (v3.2.0-dev + sprite) | 1,377,792 bytes (1.31 MiB), with VRM + spring bones + tray + settings + in-place cache + alpha region + emotion bus + face cross-fade + intensity envelope + smoothed gaze/lean pose + screen-space 2D card sprite + 3.2.0.0 version resource |
| exe SHA256 (v3.2.0-dev + sprite) | `3B2BE72FE1823FF2BBDA2884A218EE538F19871A2641BC06FBFF056910E3635C` |
| exe SHA256 (previous v3.2.0-dev) | `AF46843D36A802049ED9ABEE90598E2875D604936B4759359A626741CB4D9D6A` |
| exe SHA256 (v3.2 step 5) | `A2FE019740E65D182AA2B3E79B9EB364259544AFB7ED02783472E2F28DA43792` |
| `whale3d.exe` (v3.1.2 GUI) | 1,323,520 bytes (1.26 MiB), with VRM + spring bones + tray + settings + in-place model cache + alpha region + emotion bus + face cross-fade + version resource; PE subsystem 2 |
| exe SHA256 (v3.1.2) | `F67F2E00EB1C12CF63A44CEB8A1ADBBD7C61166A6BD4E0D8102A315123E00E84` |
| `SDL3.dll` | 5,385,103 bytes |
| `whale_girl.vrm` (v3.3 humanforge, current) | 3,117,976 bytes; SHA256 `E488B91916F18152398EE111A6289AF76107A48A888D3835E41561F1A1BC5BA7`; 65 joints, 114 morph targets; rebuilt hair cap (180° covered), lid band + iris (blink closes), sclera tint + wider iris (iris 1.42 / pupil 1.18), rebuilt bodice (lofted ellipse band, no armpit fin), VRMC_springBone rewritten to the 1.0 schema so the 4 chains load (3 hair + skirt), the strand mesh rebound onto `HairBack1-3` / `PigL1-3` / `PigR1-3` (lower strands follow the chain, crown stays on Head), and a 4-bone central `Skirt1..4` chain under Hips with the 320 lower `ClothSkirt` verts rebound by height |
| `whale_girl.vrm` (previous v3.3 step, bodice fin + hair cap) | 3,037,744 bytes; SHA256 `EF3B1923B8775C35367201CB965F0B01066E5F39A759A70B6A8EEB82A53BC6FA` |
| `whale_girl.vrm` (previous baseline, still in `build/route_b_rebuild/whale_girl_prod_backup.vrm`) | 2,439,756 bytes; SHA256 `9D23817FEA7EBAE9A6BC3D87E44B028B1471B63614A67BD03D78517A14C6907C` |
| `whale_girl.vrm` (v3.2 stage, historical) | 351,708 bytes; SHA256 `BFD19124F1435E1CD2936F451AB4DEEFF0CABD5CA9A99B72E57E037D2BDECB87` |
| `whale_girl.wgm` (cooked runtime model, current) | 7,249,597 bytes; SHA256 `A6CFF46C4F28EE99A4AEFD5FF6BA27CDCAA7B49B279D4C4C1C53832245F4CDDD`; 55,126 triangles / 65 joints / 114 morph targets; cooked from the VRM above with `whale3d-cook.exe`. **This is the file the runtime loads** |
| `whale_girl.glb` (v1 low-poly, legacy) | 350,332 bytes; 28 joints, 0 morph targets — a cook input from the v1 era, not loadable by the cooked-only runtime |
| Runtime payload (v3.2 step 6 dev exe + DLL + VRM) | 7,069,035 bytes (6.74 MiB) |
| Spring chains | 4 (`hair_side.L/R`, `hair_back`, `tail`); 19 VRM humanoid bones |
| Spring solver | 7.63–10.80 µs/frame idle; 4 spring chains on 28 joints |
| Tray promotion | `HKCU\Control Panel\NotifyIconSettings\674768749172540869\IsPromoted=1`; exact-rect crop shows the blue-haired icon |
| Pet window | 420×620, transparent, borderless, always-on-top, non-focusable |
| Settings client area | 420×360 (outer about 426×389) |
| FPS | 28.3–29.0 with VRM + spring + alpha readback; 5.0–6.2 on the first frame after an in-place switch, then recovered |
| Triangles | 52,566 (v3.3 humanforge + cap + lids) / 2,076 (v3.2 baseline) / 216 (placeholder) |
| Animator update, ozz | 4.34–17.26 µs/frame across switch runs; steady 8–9 µs |
| Private bytes, in-place cache | 97,837,056 steady at first sample; 98,078,720 after placeholder and after whale back; unchanged over 4 switches |
| First in-place load | 8 ms for `placeholder.glb`; cache hit 0 ms; `.vrm` back 0 ms |
| In-place identity | same PID 15860, no child process, same window; exit 0 |
| CPU | 31.1–35.8% of one core in a 10 s window (spring on vs off; render/hit-mask readback dominates) |
| RSS | about 70.1 MB |
| Exit code | 0 for direct exit, tray-menu exit and settings-close-then-exit |

The v3.1.2 GUI exe is 1,323,520 bytes (1,024 B above the 1,322,496-byte v3.2 step 1b dev build). The extra bytes are the `whale3d.rc` version resource and the GUI-subsystem rebuild; the v3.1.0 release exe was 1,315,840 bytes. The 100 MB limit holds: private bytes stay at 97.8–98.1 MB across the initial load and four in-place switches, with no growth after the second sample.

## Runnable package

**Current (2026-11-30, CI run `46372393107` on `a859c60`):** `whale3d-whale-girl-v3.3.0-ci.zip` is **6,552,221 B** with SHA256 `777465A9DA79674EAAFE2225AACE93EFC66AECA105F2DFB3BB7E739E3979801F`. It carries exe 1,379,840 B, `SDL3.dll`, `README.md`, notices, `assets/models/whale_girl.wgm` (7,249,597 B, the skirt-chain cook), the VRM/GLB cook inputs, `_whale_girl_atlas.png` (38,726 B), `placeholder.glb`, `pet.ico`, `content.json` and `assets/2d_bridge`. Extracted into a clean folder and launched there: `Content manifest: verified package hashes`, `Spring chain skirt: Skirt1 Skirt2 Skirt3 Skirt4`, `Springs mapped: 4/4 chains (noRoot=0, noSelf=0)`, `Cooked model loaded ... (55126 triangles, 85 joints, 19 meshes)`, `Model loaded ... (65 joints, 114 morph targets)`, 28.8–29.7 FPS. Before `7219e39` the artifact exited 1 on launch because the cooked model was neither tracked nor packaged; the packaged smoke used `--no-render` and could not see it. The three paragraphs below are historical package records.

`F:\WhaleGirlPet\3d\whale3d-whale-girl-v3.2-sprite.zip` is **3,187,948 B** with SHA256 `BF310AB7D82342463FAEA2CEB7408F64024FB7C9A51B7654F0F440666F5928BE`. It contains the current `whale3d.exe` (1,377,792 B, 3.2.0.0 version resource, GUI subsystem, VRM+spring/tray/settings/in-place-cache/alpha-region/emotion-bus/face-cross-fade/smoothed pose/sprite), `SDL3.dll`, `README.md`, `THIRD_PARTY_NOTICES.txt`, `assets/models/whale_girl.vrm` (351,708 B), `assets/models/whale_girl.glb` (350,332 B, fallback), `assets/models/_whale_girl_atlas.png` (32,232 B), `assets/models/placeholder.glb` (38,288 B), `assets/ui/pet.ico` (9,001 B), and `assets/2d_bridge/atlas.png` + `manifest.json`. It was extracted to a clean folder and launched there: `Sprite layer: ready (...\assets/2d_bridge)`, `Model springs: 4 chains, vrm=1`, `Hit mask ready: 420x620 center_alpha=255`; the forced `expression/happy` card and the UDP `action/wave` card were both visible, FPS 27.9–29.7, exit 0. **Note (2026-11-29):** this ZIP still carries the old 32,232 B three-face atlas. The source tree now uses `assets/models/_whale_girl_atlas.png` at **38,726 B** with the dedicated fourth mouth frame; the new exe detects a blank fourth frame and disables the mouth overlay rather than showing a white face. Rebuild the portable ZIP/installer with the 38,726 B atlas before calling the v3.3 mouth build distributable. The older `whale3d-whale-girl-v3.2-dev.zip` (2,814,755 B, SHA256 `FDEFE4EAB2A17805664E4AE8DAE16CA3ADE28252D1A53650A067F564D9717B0C`) remains as the pre-sprite package; it does not contain `assets/2d_bridge`.

`F:\WhaleGirlPet\3d\whale3d-whale-girl-v3.3-mouth-dev.zip` is **3,227,609 B** with SHA256 `FC8E4938A2C000313B73C9133E4546C0F084C6C6D002450576F648295F520B1F`. It is a local v3.3 mouth dev package built from the current source: exe **1,467,904 B**, the 38,726 B four-frame atlas, VRM/GLB fallback, SDL3, UI icon and `assets/2d_bridge`. It was extracted into a clean folder and launched there; logs showed `Atlas override: ...\assets/models/_whale_girl_atlas.png`, `Model loaded: ...\whale_girl.vrm`, `Sprite layer: ready`, and real TTS produced `speaking=1 level=0.40 mouth=0.34` → `speaking=0 mouth=0.05 → 0.00`. It does not contain the negative-face sidecar; do not use it as the 1C route A package.

`F:\WhaleGirlPet\3d\whale3d-whale-girl-v3.3-negface-dev.zip` is the current local v3.3 route A package; the authoritative ZIP size and SHA256 are in `whale3d-whale-girl-v3.3-negface-dev.zip.sha256`. It contains exe **1,469,952 B** with a **3.3.0.0 version resource**, the 38,726 B four-frame base atlas, the 94,672 B negative-face atlas (`sad`/`angry` closed + open cells), VRM/GLB fallback, SDL3, UI icon, `assets/2d_bridge`, README and notices. Clean extraction to `build/package_negface_test` and launch there logged `Negative faces: loaded ...\_whale_girl_face_neg.png (2048x256)`, `Model loaded: ...\whale_girl.vrm`, and `Animator: ... face: sad`; the captured frame is `build/package_negface_test/shot_sad2.png`. It is not a release, but there is now a local 3.3.0-negface-dev installer in `dist\3d`.

The older `whale3d-whale-girl-v3.zip` remains **2,809,199 B** with SHA256 `A98008C569A4A5686FA136EA091C0D1EAB4B338058B6D97D23433EE6EB8273C3`; its exe is 1,323,520 B and does not include the step 6 pose smoothing or 3.2.0.0 resource. Do not treat it as the current build.

**The v3.3 negface dev ZIP is the current local portable test package; v3.1.2 remains the latest stable release.** The v3.2 source is in `main` and this build has a separate pre-release asset set. The v3.1.0 assets were repaired and re-uploaded on 2026-11-27 (GUI subsystem, 3.1.0.0 version resource, installer directory page).

The v3.0.28 package remains as `whale3d-whale-girl-v1.zip` (2,727,089 B, exe `1,302,528 B`, SHA256 `9EB9CCAAA1B42D5CFA440E77FFB4E331A0746F6EF35A07D0843B47CE712BE461`); the expression-only package is preserved as `whale3d-whale-girl-v1-expression.zip` (2,695,131 B, exe `1,260,544 B`, SHA256 `534FA2B87C83D2ACFDB5B380B3954F9E07D2815168EE5B20845D11A76C161435`). Do not mix their numbers with this build.

Windows installers are built from the release ZIPs by `installer/whale3d.iss`. `WhaleGirlPet-Setup-3.2.0-sprite.exe` is **4,791,434 B** with SHA256 `510D182B7358E6A1601B085244D70F23724A236C6857D4FEF28AA4AD803E6C96`; it was compiled from the sprite ZIP, installed silently into a temp directory (exit 0), contained `assets\2d_bridge`, launched with `Sprite layer: ready`, showed the forced `expression/happy` card at 27.8–29.5 FPS, and uninstalled with exit 0. It is the current sprite test installer; the adjacent `.sha256` is present. `WhaleGirlPet-Setup-3.2.0-dev.exe` (4,424,684 B, SHA256 `7E859016691F0816AAD5A605C4035C37E9CF9D05653EF30C183F575874A8E5FF`) remains the pre-sprite installer and does not contain `assets/2d_bridge`. The installer asks for the install directory, defaults to `F:\WhaleGirlPetApp` when the F drive exists (and to the old 2D directory when 3.0.27 is detected), and migrates that install without running its broken uninstaller; only when there is no F drive does it fall back to `%LOCALAPPDATA%\WhaleGirlPet3D`. It installs without elevation, adds Start Menu shortcuts plus an optional desktop shortcut, and registers an uninstaller. The installer is unsigned; verify the adjacent `.sha256` before running if SmartScreen warns. `WhaleGirlPet-Setup-3.1.2.exe` remains the stable installer.

## Known limitations

1. The model is deliberately stylized/chibi: a curved face decal on a low-poly head, approximated side/back hair, a single-piece fluke and no contact shadow. It is v1, not final art.
2. Facial expression is only open / blink / smile on a UV-offset atlas; `intensity` now scales the neutral↔smile blend, but there is still no eye tracking, lip sync, morph target or facial rig. The new `gaze` pose layer turns head/neck bones, so it is not a true independent eye look.
3. The GLB itself has only one animation. `walk` is generated procedurally at startup; there is no animation blending, IK, root motion or animation event track yet.
4. Click-through now passed an OS-level cursor test: `SetCursorPos` + `mouse_event` at the transparent corner produced `BN_CLICKED id=1 count=1` on the underlay button; a center drag moved the pet and left the underlay click count unchanged. The earlier synthetic failure was the ctypes WndProc harness truncating LPARAM, not the window-region routing. A physical-hand click is still a user sanity check, not an automated one.
5. The default model switch is now a true in-place **model cache** in the same process and GL context: switch by active `Impl*`, no window hide, no helper, no blank frame. First placeholder load measured 8 ms and cache hits 0 ms; private bytes were 97,837,056 at the first sample and 98,078,720 after four switches, same PID 15860 and no child process. The optional `--relaunch` helper remains for A/B/fallback (`WHALE3D_SWITCH=relaunch`): 2,064,384 B helper, old+helper peak 97.3–97.5 MB, new pet ready 1.55–1.61 s.
6. Windows 11 tray promotion is implemented by matching `ExecutablePath` under `HKCU\Control Panel\NotifyIconSettings` and writing `IsPromoted=1`. Explorer applies it on its next start; this machine was restarted once, and the exact `(1611,0)-(1643,48)` crop shows the blue-haired whale girl icon. A fresh install still needs one Explorer restart/sign-in before the flag takes effect.
7. No behavior state machine, audio, cloud/AI integration or PySide6 replacement yet. The existing `ai_profiles`, `_chat_cloud` and cloud API routes stay in the Python service and are not packaged into this core zip.
8. The VRM support is a deliberately minimal subset: `VRMC_vrm` humanoid mapping and `VRMC_springBone` two-bone chains only. MToon materials, expressions, look-at, spring colliders and full per-joint spring bones are not integrated. The runtime does not import arbitrary VRM avatars yet; the `.vrm` is generated from the project's own GLB.
9. The spring layer is wired into the default `ozz` path. Selecting the `self` sampler in the settings page bypasses `applySpringBones`; this is a known gap, not a claim that both samplers are equivalent. The new gaze/lean offsets do run on both samplers.
10. The pose layer is smoothed with 180 / 420 ms envelopes. The earlier whole-window neutral→reset residual (0.641) is now explained by the independent hair/tail SpringBone sine phase, not by a stale pose: with `WHALE3D_SPRING=0` the same reset run measures exactly 0.000, while `PoseTrace` shows all six current values at zero. Pose-layer screenshots therefore run with springs off; the 10-minute soak runs the default spring path separately. This is still a bounded soak, not a 24-hour claim.

## Not in this step

- ozz blend trees, IK, root motion and `.ozz` asset baking
- VRM MToon materials, expressions / BlendShape, look-at, spring colliders and per-joint full spring chains
- arbitrary third-party VRM avatars; the loader currently handles the project's minimal humanoid + two-bone spring subset
- eye tracking, lip sync or a facial rig beyond the four atlas frames (frame 3 is only a mouth-open placeholder)
- behavior/AI integration
- installer / package split
- automatic Explorer restart or first-run promotion notification (the registry flag is written, but Explorer must restart once)

## v3.3 humanforge body (2026-11-30)

`assets/models/whale_girl.vrm` is now the humanforge-derived body (CC0, `humanforge@0.8.1`), not the v3.2 atlas build:

| Item | Measurement |
| :--- | :--- |
| VRM | 2,945,864 bytes, SHA256 `B9574FE9BB114FA98EC166496829753AE9A6A9F8CA2B7DEA7D38AAD58B56635D` |
| Mesh | 49,770 triangles, 61 joints, 114 morph targets, 0 animations |
| ARKit contract | `pass=true`, 114 targets, 61 skin joints (`docs/route-b-face-contract-hf.json`) |
| Engine at rest | 29.8 fps, 420x620 window, `WHALE3D_CAM_HEAD=1` for head-locked captures |
| Hair | solid proxy cards + shell cap (`hair-long01`), arms-length bob cut at z=1.00 with a 5 cm taper |
| Face matrix | `docs/route-b-face-matrix-hair.png` (open/joy/sad/angry x -30/0/+30) |

Build chain (portable Blender required for the bpy steps):

```
build_v13.py -> CAP_ONLY=1 build_haircap.py -> build_hair_proxy.py
  -> build_hf_arkit_export.py -> _glb_patch_hairstyle.py -> export_vrm.py
```

`_glb_patch_hairstyle.py` must run on a freshly exported GLB, exactly once, before `export_vrm.py`; running it twice inflates the file by about 12 KB. A missing `hair proxy skinned HairProxy 3314 verts` line in the export log means the hair was dropped.

Known gaps at this commit:

- The four presets now move the face, but the range is still narrow: at 0 degrees `joy` changes ~270 px, `sad` ~250, `angry` ~230 out of 420x620. Root cause was two-fold and both halves are fixed: `Model::setFace` only knew `smile`, so `WHALE3D_FACE=joy` logged `Face 'joy' not available; keeping auto` and the earlier matrix measured an unposed face; and the MakeHuman expression morphs arrived smeared across half the cheek (MouthSmileLeft touched 509 verts at a 1.95 mm median), so a 0.6 weight moved two pixels. `build_hf_arkit_export.py` now windows each delta to its muscle footprint (`EXPR_LOCALIZE`, per-target centre/radius/gain) and `_glb_patch_hairstyle.py` tints the Lips material, which was sampling the plain skin map.
- Shadow acne shows as small dark specks on the cheeks and around the mouth at head-locked zoom; they are not geometry and not the 8x8 flat textures.
- The hair uses the dress material (`mats['Hair']`), so a single back-facing card at mid-back reads as a torn notch in the garment silhouette.
- The apron still has 2-3 pinhole-sized skin specks; the hip bulge is down to one ~4 px dot.
