# 眼神/手势接线核对台账（setLookAt / setTwoBoneIK）

日期：2026-12-14　分支：`feat/v3.3-observe`　vendor：`wg3d 0.76.0 / int 7600 / C ABI 1`（manifest commit `10d9f28`）
关联：`docs/branch-divergence-main-20261214.md` §5 遗留末条。

> 更新（同日）：vendor 已同步至 **0.78.0 / 7800**（manifest commit `5840227`），见 `docs/3d-vendor-sync-20261214.md`；§5 第 4 条版本漂移已闭合（私有仓 `examples/scene/main.cpp` 断言对齐 7800）。本文其余结论（solver 有、运行时壳无调用点）不受 vendor 升版影响。

## 1. 结论速览

vendor 0.76 在**引擎 solver 层**提供了头部注视（LookAt）与双臂/双腿双骨 IK，C++ 符号已导出并有离屏单元回归；但**桌宠端到端"输入 → 眼神跟随 / 挥手 IK"的壳层接线，在公开仓源码摘除后处于无主状态**：私有引擎仓可见的运行时壳（OHOS H5 demo）只接了程序化 `applyGazeLean` 摆动，没有调用 `setLookAt`，也没有调用 `setTwoBoneIK`。

| 层级 | 状态 | 证据 |
| --- | --- | --- |
| 引擎 solver（LookAt / IK） | 可用，C++ 方法导出 | 导出符号清单 `Model::setLookAt / clearLookAt / setLookAtForward / setTwoBoneIK(×2) / clearTwoBoneIK / setTwoBoneIKWeight / applyGazeLean / setMotionInput` |
| 引擎离屏回归 | 眼神 + 腿链 IK 有覆盖；手臂挥手链**未量角度** | 私有仓 `tests/test_look_at.cpp`、`tests/test_two_bone_ik.cpp` |
| C ABI（`wg3d_c_*`） | **未封装** LookAt / IK；仅场景描述 / JSON / 版本 / 错误 | 符号清单 C 名只有 `wg3d_scene_desc_* / wg3d_scene_json_* / wg3d_c_api_version_* / wg3d_c_last_error / wg3d_c_clear_error` |
| 私有仓运行时壳 | 仅 OHOS `sdl_main.cpp`；接 `applyGazeLean` 正弦摆动 + dynamics 拖拽 + orbit 相机；**无 LookAt、无手臂 IK** | 私有仓 `ohos/entry/src/main/cpp/sdl_main.cpp` |
| 公开仓 Python 宿主 | UDP 只发 emotion/intensity/source/curve/form/card/card_ttl_ms/speaking/level/performance/viseme；**无 gaze 字段**，不直连 Model 方法 | `app/emotion_bridge.py::payload_for` |
| 原 Windows 桌宠壳 | 已摘除，本地备份；未迁入引擎仓、未在引擎仓重建 | 备份 `build/legacy-source-backup-20261214/3d/main.cpp` |

**风险定性**：当前不是"接口缺失"，而是"接口有、运行时没人调用"。眼神跟随与挥手肢体交互要恢复，必须在私有引擎仓壳层（或新宿主）把原 `main.cpp` 的接线重建出来；在此之前，发布产物里这两类交互默认不生效。

## 2. 公开仓侧排查（WhaleGirlPet）

- 全仓检索 `setLookAt / clearLookAt / setTwoBoneIK / setTwoBoneIKWeight / clearTwoBoneIK / springState`：除 vendor 头声明与 `docs/` 台账文字外，`app/`、`tools/`、`3d/tools/` 无任何运行时调用。
- `app/emotion_bridge.py::payload_for` 下发字段：`emotion, intensity, source, curve{attack_ms,release_ms}, form, card, card_ttl_ms, speaking, level, performance{breath_rate,breath_depth,sway_amp,head_tilt,spring_stiffness,spring_drag}, viseme, viseme_weight`。协议里没有 `gaze`，也没有 IK/目标坐标字段。
- 运行时模型：`app/pet3d_host.py` 启动独立 `whale3d.exe` 进程；Python 不 ctypes 加载 `wg3d.dll`。进程内是否调手势，取决于该 exe 对应的壳层。

## 3. 私有引擎仓排查（cnbprd/WhaleGirl3DEngine，private）

### 3.1 导出面（`tools/api-symbols.win-x86_64-mingw.txt`）

C++ 实例方法已导出（`Model::`）：

- LookAt：`setLookAt(joint, tx,ty,tz, weight, maxAngleDeg)`、`setLookAtForward(x,y,z)`、`clearLookAt()`。
- IK：`setTwoBoneIK`（关节三元组重载 + 命名 chainId 重载）、`clearTwoBoneIK()`（全部 / 单链）、`setTwoBoneIKWeight(chainId, weight, fadeSeconds)`。
- 配套：`applyGazeLean(...)`、`setMotionInput(x,y)`、`jointPosition / jointAxis / projectJoint / pickJoint`。

**C ABI 未封装上述手势**：`wg3d_c_*` 仅场景描述与 JSON 往返、版本与错误。外部（Python / 新宿主）若不经 C++ 链接 implib，无法经 ctypes 直接调用 LookAt/IK。

### 3.2 引擎回归（离屏、直接注入目标）

- `tests/test_look_at.cpp`：`loadCookedAsset` → clone 实例 → `setLookAt("mixamorig:Head", 目标, weight, 锥角)` → `update` → `jointAxis` 量前后角度；覆盖全权重 / 半权重 / 窄锥角 / 未知关节拒绝 / 零向量 forward 拒绝 / `clearLookAt` 回位（delta<0.05°）/ 零权重清除。
- `tests/test_two_bone_ik.cpp`：腿链 `LeftUpLeg/LeftLeg/LeftFoot`；覆盖单链收敛、保段长、非父链拒绝、双足命名链（`left_foot/right_foot`）、单链清除不影响另一链、权重淡入淡出（`setTwoBoneIKWeight`）、未知链拒绝、零权重移除链。
- **缺口**：IK 回归只量腿链；**手臂挥手链**（成人 `RightArm/RightForeArm/RightHand`，Q 版 `UpperArm.R/ForeArm.R/Hand.R`）没有量角度回归。

### 3.3 运行时壳（唯一 main 循环）

- `ohos/entry/src/main/cpp/sdl_main.cpp`：OHOS H5 入口。每帧对每个 renderer 调 `applyGazeLean(0.45·sin(…), 0.12·sin(…), 0.9, 0.50·sin(…), 0.25·sin(…), 0.5)` 做程序化视线/躯干摆动；输入事件只做 orbit 相机、body 拖拽 dynamics、tap 切 clip / 换 proxy、context reset。**未出现 `setLookAt` 与 `setTwoBoneIK`。**
- `src/app.cpp`：窗口 / GL 上下文 / 事件泵封装，不含角色手势。
- `examples/scene/main.cpp`、`examples/c-scene/main.c`、`tools/scene_main.cpp`：headless 场景/JSON 冒烟，不含手势。
- 旁注：`examples/scene/main.cpp` 契约断言仍写 `WG3D_API_VERSION == 6700`，vendor 已是 7600，存在轻微版本漂移，建议私有仓跟进（不属本轮公开仓主线）。

### 3.4 全分支复核（2026-12-14 补）

私有仓可见分支共 3 个，逐分支枚举文件树并通读候选壳主程序：

| 分支 | SHA | 壳/主程序 | 手势调用 |
| --- | --- | --- | --- |
| `main` | `10d9f28` | OHOS `sdl_main.cpp`；`tools/scene_main.cpp`；`tools/cook_main.cpp`；`src/app.cpp` | 仅 `applyGazeLean`；无 `setLookAt` / `setTwoBoneIK` |
| `feat/platform-2026-12-11` | `669682b` | OHOS `sdl_main.cpp`（含 `DynamicsBody` 身体拖拽弹簧）；`tools/fish_dynamics_demo.cpp`（尾鳍/胸鳍弹簧 + `setNodeRotation` 直摆 pivot） | 无 `setLookAt` / `setTwoBoneIK`；dynamics 是整体/鳍肢弹簧，非手臂双骨 IK |
| `feat/v3.4-morph-api` | `b8317ec3` | OHOS `sdl_main.cpp`；`tools/scene_main.cpp`；`tools/cook_main.cpp` | 仅 `applyGazeLean`；无 `setLookAt` / `setTwoBoneIK` |

- 三分支 `tools/` 下的 C++ 主程序只有 cook、headless 场景解析、dynamics 演示三类，未见托盘/hosted/UDP 总线的 Windows 桌宠壳。
- 说明：GitHub code search 对该私有仓未建索引，跨仓检索返回 0 命中不能单独作为依据；本节结论来自逐分支文件树枚举 + 候选壳源码通读。
- 仍未覆盖：私有仓若存在未推送的本地分支或本地未提交副本，远端不可见，本轮无法核对。

## 4. 原壳接线重建清单（取自摘除备份 `3d/main.cpp`）

下列逻辑在公开仓摘除前由 Windows 桌宠壳实现；要在私有仓壳层恢复眼神跟随与挥手，按此清单重建。

### 4.1 光标眼神（LookAt）

- 来源优先级：情绪包自带 gaze（`gazeWeight > 0.05`）优先；否则用光标相对窗口锚点算 `(gx, gy)`；都没有则 `clearLookAt()` 回位。
- 平滑：`aimAlpha`（位置）、`weightAlpha`（权重）分别指数趋近；离窗后权重按 `1 - exp(-6·dt)` 衰减到 0。
- 调用：`aimModel->setLookAt("Head", gx*0.85, 1.34 + gy*0.55, 1.60, min(1, weight*1.5), 26.0f)`。
- 回退：`Head` 关节不可用（返回 false）时，保留 2D `applyGazeLean` 视线层，不报错；日志 `LookAt: Head joint unavailable; keeping the 2-D gaze layer`。
- 无覆盖时 `aimModel->clearLookAt()`；`emoGazeOn` 时把情绪 gaze 同时喂给 `applyGazeLean`。
- 运动输入：`setMotionInput(motionX, motionY)` 供引擎位移/摆动层。

### 4.2 挥手 IK（手臂链）

- 链 id：`"wave"`。两套 rig 候选，按身体可用性依次试：
  - 成人：`RightArm / RightForeArm / RightHand`
  - Q 版（28cj，Blender dot 命名）：`UpperArm.R / ForeArm.R / Hand.R`
- 装链首帧权重 **0.001**（避免权重 0 被当作"移除链"，后续 `setTwoBoneIKWeight` 才落在已存在的链上）。
- 目标：由 `Head` 投影 + 肩段实测 reach 计算；`side` 由肩点 x 正负决定左右；`reach = 肩→肘段长 × 2`，夹到 `[0.20, 0.44]`；`tx = hx + side·outX`，`ty = hy + 0.14`，`tz = hz + 0.08`。
- 淡入：`setTwoBoneIKWeight("wave", 1.0f, 0.25s)`；结束淡出：`setTwoBoneIKWeight("wave", 0.0f, 0.50s)`，随后遗忘链（`waveChainOk=false`、`waveInstalledOn=nullptr`），下次触碰再装新链。
- 探针 `WHALE3D_IK_PROBE=1`：枚举 8 套命名三元组（成人 arm/armUpper/shoulder/armL/legR、Q 版 dot/underscore 命名），`jointPosition` + `projectJoint` 报每套链可用性。

### 4.3 待确认的骨骼名差异

- 眼神关节：备份壳用 `"Head"`；引擎回归用 `"mixamorig:Head"`。两套模型骨骼命名不同，重建时需按身体分别解析，不能写死一套。
- 手臂链：成人 Mixamo 命名与 Q 版 Blender dot 命名并存，探针已留多套候选。

## 5. 建议动作（按优先级）

1. **私有仓壳层接线**：在 Windows/宿主壳里重建 §4.1 光标 LookAt 与 §4.2 挥手 IK；情绪 gaze 优先级与回退 2D 视线层一并带上。
2. **补手臂链引擎回归**：在 `test_two_bone_ik.cpp` 旁增加手臂链（成人 + Q 版两套命名）量角度用例，对齐现有腿链回归口径。
3. **C ABI 决策**：若计划让 Python 宿主经 ctypes 驱动眼神/手势，需在 `c_api.cpp` 补 LookAt/IK 的 C 包装；否则宿主只能链 C++ implib，现状独立进程模式下由 exe 内部壳负责。
4. **版本漂移**：跟进 `examples/scene/main.cpp` 的 API 版本断言到 7600。

## 6. 未决 / 不确定项

- 私有仓可见 3 个分支（main / platform / morph-api）已逐分支枚举并通读候选壳，均无 LookAt/IK 调用；仍不可见的是本地未推送分支或本地未提交副本，远端核对覆盖不到。
- Q 版挥手幅度偏低（手到下巴）：属美术口径，待拍板，不在本接线核对范围内。
- 信心分：**9/10**。符号导出、离屏回归、三分支壳调用点均有远端文件与本地备份源码实证；扣 1 分：手臂挥手链实际触达角度未在本轮离屏量角复测，且私有仓本地未推送副本无法远端核对。
