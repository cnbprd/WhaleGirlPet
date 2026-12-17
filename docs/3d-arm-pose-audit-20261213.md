# 3D 大肥鱼 · 手臂收臂诊断与编译链路核对（2026-12-13）

> 承接 `3d-v64-dome-fix-20261213.md` 遗留第 1 条「手臂横张」。本轮先在当前 cooked 基线（v17 g3 贴片模型）上做姿态与骨槽诊断，并核对本地引擎源码能否重编出可验收的 QA 可执行文件。

## 1. 基线对照（headless 截帧）

QA 可执行：`build/body/engine_adult/whale3d_static.exe`（静态链接引擎，不依赖同目录 `wg3d.dll`）。模型：`build/body/engine_adult/assets/models/whale_girl.wgm`（v17 g3，2.21 MB）。

| 帧 | 命令环境 | 姿态 |
|---|---|---|
| `arm_base_full.png/.ppm` | 默认（`WHALE3D_IDLE_POSE` 未设 = 1.0） | 双臂收至腹前，上臂轻度外撇，前臂身前靠拢 |
| `arm_nopose.png/.ppm` | `WHALE3D_IDLE_POSE=0` | 关闭引擎内部主力收臂偏置，回到 A-pose，双臂斜下约 45° 外展 |

复现：

```powershell
$ea = 'F:\WhaleGirlPet\build\body\engine_adult'
Set-Location $ea
# 基线（内部收臂开启）
.\whale3d_static.exe --headless --fixed-dt=0.016667 --frames=40 --shot=arm_base_full.ppm
# 对照（关闭 idlePose 收臂偏置）
$env:WHALE3D_IDLE_POSE='0'
.\whale3d_static.exe --headless --fixed-dt=0.016667 --frames=40 --shot=arm_nopose.ppm
Remove-Item Env:\WHALE3D_IDLE_POSE
# ppm -> png
& 'F:\WhaleGirlPet\.venv\Scripts\python.exe' "$ea\ppm_to_png.py" "$ea\arm_base_full.ppm" "$ea\arm_base_full.png"
```

## 2. 骨槽与旋转轴诊断（结论先行）

### 2.1 骨名匹配：正常

cooked 源 `build/body/adult_v16_refine_g3.glb` 手臂链为 Mixamo 命名：

```
mixamorig:LeftShoulder / LeftArm / LeftForeArm / LeftHand
mixamorig:RightShoulder / RightArm / RightForeArm / RightHand
```

引擎 `selfFindSlot`（`3d/engine/src/model.cpp:1294`）去 `mixamorig:` 前缀并小写后匹配：`LeftArm→leftarm`、`LeftForeArm→leftforearm`，槽位解析正常，**不是骨名丢失**。

> 注意：SDK 对外的 `setNodeRotation(name,...)` 走 `nodeIndex()`（`model.cpp:2579`），是**精确全名匹配**，不去前缀、不小写；app 侧调用必须传 `mixamorig:LeftArm` 这类全名。

### 2.2 内收轴：现有代码轴选对了，不是轴错

解析 glb 层级累积 rest 四元数，把上臂骨局部基轴投影到 rest 世界系（X 右、Y 上、Z 前）：

| 骨 | 局部 X 世界向 | 局部 Y（骨长轴） | 局部 Z 世界向 |
|---|---|---|---|
| LeftArm | (-0.72,-0.65,+0.10) | (+0.65,-0.72,-0.02) | (+0.09,+0.05,**+0.99**) |
| RightArm | (-0.72,+0.65,-0.09) | (-0.65,-0.73,-0.02) | (-0.08,+0.04,**+1.00**) |

两侧上臂**局部 Z ≈ 世界前后向**；绕局部 Z 旋转即冠状面内摆（内收/外展），正是收臂需要的轴。引擎 idlePose 收臂用的正是 roll=Z（`model.cpp:1687-1690`），方向正确。

### 2.3 现状瓶颈：幅度，不是转轴

- `idleBase`（`WHALE3D_IDLE_BASE`，默认开）：上臂 roll ∓0.26，前臂 yaw ±0.18。
- `idlePose`（`WHALE3D_IDLE_POSE`，默认 1.0，clamp 0~1）：上臂 roll ∓0.66，前臂 roll ±0.10。
- A-pose 外展约 45°，内部上臂内收约 0.66 rad（≈38°），剩余轻度外撇；`idlePose` 系数被 clamp 在 1.0，要更强内收只能改代码常数或在外层叠加。

v64 文档描述的「严重横张」属于另一条 MPFB 成人裁剪模型（16862 顶点、删腿那条），**不在当前 v17 g3 基线**上；本基线手臂已基本自然，剩余为微调幅度与前臂角度。

## 3. 编译链路核对

工具链齐备（`.toolchains/`）：w64devkit g++ 16.2.0（含 cmake/ninja/ar/objdump）、SDL3 3.4.20。

- 引擎核心库可原样编出：`3d/engine/build.ps1 -Target Windows` → `3d/engine/build/libwg3d.a`（1,629,100 B）、`whale3d-cook.exe`、`test_wgm_only.exe`，`Build OK`。
- 链接命令参考：`3d/engine/build/wg3d-dll/link.rsp`（7 个 core obj + SDL3/系统库）；app 侧源清单见 `3d/build.ps1:57-67`。

### 3.1 卡点：本地引擎源码落后 vendor dll，静态链缺符号

| 项 | 版本 / 符号 |
|---|---|
| 本地 `3d/engine` HEAD | `fa22e51`（perf(model): upload only dirty morph primitives） |
| vendor manifest 对应提交 | `322cfb7`（feat(pick): real joint picking） |
| 本地缺失符号 | `Model::pickJoint(float,float,JointHit&) const`、`Model::projectJoint(const char*,float&,float*,float*) const` |

静态链 app（main.cpp 等 + `libwg3d.a`）报：

```
undefined reference to `Model::pickJoint(...) const`
undefined reference to `Model::projectJoint(...) const`
```

`pickJoint/projectJoint` 是 `322cfb7` 引入的，本地 `fa22e51` 源码与 `libwg3d.a` 都没有；vendor `wg3d.dll` / `libwg3d.dll.a` 里有完整实现。

- 动态链 vendor dll：符号完整，但引擎内部常数锁在 dll 内，**改本地 `model.cpp` 不生效**。
- 静态链本地旧 lib：能编出库，但 app 链接缺上述两个新符号；且本地源码版本与 dll 头/对象布局不完全一致。
- 对齐版本需从私有仓 `cnbprd/WhaleGirl3DEngine` 取 `322cfb7`；当前 `git fetch origin 322cfb7` 返回 `couldn't find remote ref`，SSH 授权 / 该 ref 是否仍在默认分支待核实。

## 4. 两条可选落地路径

### 路径 A：对齐引擎源码后改常数（根治）

1. 核实 SSH 对私有仓 `WhaleGirl3DEngine` 的访问，把 `3d/engine` 对齐到 vendor manifest 的 `322cfb7`（或与 `wg3d.dll` 一致的提交）。
2. 重编 `libwg3d.a` → 按需重编 `wg3d.dll` + 导入库（`--whole-archive --export-all-symbols`，见 `docs/engine-boundary.md` §8）。
3. 在 `model.cpp` 姿态层调上臂内收幅度 / 前臂角，静态链 QA exe 截帧对照。

### 路径 B：app 侧 `setNodeRotation` 叠加（不重编引擎，本轮可落地）

SDK 已导出 `setNodeRotation / clearNodeRotation / clearNodeRotations`（两份 dll 均核实导出）。偏移为局部右乘 `out = base * off`（`model.cpp:1214`），每帧在采样与内部偏置之后作用、不累积。

- 在 `3d/main.cpp` 主循环姿态层，对 `mixamorig:LeftArm/RightArm/LeftForeArm/RightForeArm` 每帧 set 一档收臂偏移，动态链 vendor dll 重编 app exe 即可。
- 代价：与引擎内部 `idleBase/idlePose` 两层偏置叠加，幅度需联调；属第三层偏移，不如路径 A 单一干净。

## 5. 路径 A 落地记录（2026-12-14 凌晨）

### 5.1 源码对齐

- engine 仓原 HEAD `fa22e51`，fetch `origin/main` 后对齐到 manifest 提交 **`91d9043`**（feat(api): projectJoint, the inverse of pickJoint，api **0.69.0**，detached HEAD）。`322cfb7`（pickJoint）是其前一提交，同在 main 历史上。
- 对齐前把 `fa22e51` 脏工作区（6 个 tracked 补丁 + 5 个未跟踪测试）备份到 `build/engine-wip-fa22e51-20261213/`（`tracked.patch` + `tests/` + README）。
- 重编 core：`3d/engine/build/libwg3d.a`（1,961,186 B）；`nm` 核实 `Model::pickJoint`、`Model::projectJoint` 均为已定义文本符号（T）。先前静态链缺符号的卡点解除。
- 静态链 QA：`build/body/engine_adult/whale3d_static_v2.exe`（3,949,381 B），链接脚本 `build_static_qa.ps1`；objdump 依赖里**无 `wg3d.dll`**，仅 SDL3.dll + 系统库。

### 5.2 WGM 版本兼容（v7 → v6 重烤）

- 旧 QA 模型是本地 WIP 升到 **v7** 后 cook 的（头版本 7，多 `uvFlip` 字节）；官方 `91d9043` loader 只认到 **v6**，直接加载报 `Cooked load failed`。
- 已用 v6 cook 工具从源 glb `build/body/adult_v16_refine_g3.glb` 重烤 `whale_girl.wgm`（v6，2,205,938 B，80,082 triangles / 66 joints / 0 morph）+ sidecar `whale_girl.tex0.msz`（516,280 B），替换 QA 默认模型；v7 原件备份为 `whale_girl.wgm.20261213-v7.bak` / `.tex0.msz.20261213-v7.bak`。
- headless 验收：`gl_error=0x0`，idle clip、face open，出图正常、纹理未颠倒。

### 5.3 收臂五档扫档（结论：不改姿态常数）

临时把 `WHALE3D_IDLE_POSE` 上界放宽到 1.5 扫档，`assets/models/whale_girl_v6.wgm` 同帧对比：

| idlePose | 画面表现 |
|---|---|
| **1.0（默认）** | 双臂垂落腹前、掌心相对靠拢，放松自然；上臂轻度外撇 |
| 1.10 | 双手尖在腹前中线交叠成 V |
| 1.15 | 双手腹中线上 X 形交叠 |
| 1.25 | 前臂内收、双手身前交叉，偏紧 |
| 1.5 | 前臂摆到腰侧前方，姿势僵硬 |

- 判断：**姿态角不是瓶颈**。idlePose 满档（上臂 roll 0.66 + idleBase 0.26 ≈ 0.92 rad）已把手臂从 A-pose 45° 拉到腹前；继续加大内收只会让双手在身前交叉、前臂拧僵，不改善观感。
- 基线残留的上臂外侧缝隙/方块缺口是**资产几何问题**（白色短袖外侧缺面），姿态旋转无法消除，应回资产侧修。
- 扫档后源码常数**未改**，`model.cpp` 已复原到与 `91d9043` 无 diff；放宽的 clamp 也回退到 1.0。最终验收帧 `final_accept.png` 与默认基线一致。

## 6. 遗留 / 未决

- `tests/test_public_headers.cpp` 的版本断言仍停在 minor 68 / 6800，而 `version.h` 已是 69 / 6900，该单测编译不过；**不影响 core 库与 QA exe**，属引擎私有仓测试滞后，回私有仓更新断言即可。
- 本地 WIP 补丁（uvFlip 开关、surprise/shy morph、blink 保留 forcedFace、表情别名、WGM v7 容器）未回灌官方源码，清单见 `build/engine-wip-fa22e51-20261213/README.md`；是否回灌需另议（含 v7 容器与官方 v6 的兼容决策）。
- 发布包模型 `3d/assets/models/whale_girl.wgm`（7.55 MB，12/3）与 QA 副本不是同一份；发布前需确认资产线并同步重烤。
- vendor dll / 导入库哈希与 `engine-manifest.json` 不符（历史遗留，二进制后构建、清单未重生成）。
- 上臂外侧几何缺口、四帧表情复验、下巴棱角等资产侧问题未在本轮处理。
