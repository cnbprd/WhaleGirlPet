# 写实角色 · 绑定与进引擎（第一次真机）

日期：2026-12-09　对象：`realistic_rigged_v7.blend` / `realistic_v7.wgm`

## 一、做成了什么

1. **绑上 mixamo 骨架**：MPFB 的 `mixamo` 预制骨架直接可用，52 根骨，命名 `mixamorig:Hips / Spine / Spine1 / Neck / Head / LeftArm / LeftForeArm / LeftUpLeg…`。
   引擎 `selfFindSlot()` 会先去掉冒号前缀再全小写做后缀匹配，所以 `mixamorig:Head` → `head`、`mixamorig:LeftArm` → `leftarm`，**一条都不用改名**。
2. **穿上衣服**：`female_casualsuit01`（T 恤 + 牛仔裤）与 `shoes01` 通过 `HumanService.add_mhclo_asset()` 加载，权重自动插值。材质阶段报了 `Cannot load empty file name`，几何与 UV 正常，颜色后来用烘焙补上。
3. **导出 → 烘焙 → 引擎跑通**：GLB 9.5 MB → `whale3d-cook.exe` → `realistic_v7.wgm`，**63,560 三角面 / 52 关节 / 162 个 morph**，引擎日志 `self animator ready: 52 joints, clips=idle/walk`，模型在窗口里站住并有 idle 动作。

Blender 里的着装全身（T-pose，确认绑定形体没塌）：

![clothed](F:/WhaleGirlPet/build/realistic/body_clothed_v1.png)

## 二、引擎侧暴露的两个硬问题（这次最有价值的发现）

### 问题 1：cooked 模型被强制当成“脸图集模型”

`model.cpp:3873`：

```cpp
m.faceAtlasMode = (m.morphTargetCount == 0);
```

只要 cook 出来的 morph 数是 0，就进脸图集分支。`model.frag` 里这条分支的行为是：

- `uv.x < 0.5`：按 2048×256 的四帧脸图集采样（`uvA.x += frame*0.25`）
- `uv.x >= 0.5`：**根本不采样贴图**，只乘 `uBaseColor * vColor`（白色）

第一次导出我用了 `export_apply=True`，形态键被烘平 → morph=0 → 脸（UV 在右半张）全白、胸口（UV 在左半张）反而有肤色。证据：`engine_head_v4.png`。

### 问题 2：普通分支的 V 翻转和 Blender 的 UV 约定对不上

保留形态键后 morph=162，`faceAtlasMode` 变 false，走普通分支：

```glsl
vec2 uv = vec2(vUV.x, 1.0 - vUV.y);
```

这行是给 VRM 路线写的（B1 需要在 Blender 里预翻转）。而 Blender 的 glTF 导出器本身已经翻过一次 V，引擎再翻一次就错位：整具身体采到空白区变黑、头发贴图糊到脸上。证据：`engine_head_v7.png`。

**结论：不能用 morph 数去猜 UV 约定和图集模式，必须由 cook 写入源资产的约定标记。** 这是引擎侧要改的地方，不是模型侧能绕过去的。

## 三·补：引擎 wgm v7 —— 两个约定改成显式标志（已完成并重编）

改动（都在 `F:\WhaleGirlPet\3d\engine`）：

1. `src/model.cpp`：`kVersion` 6 → 7；写盘时在 `clipFadeDurationMs` 后多写一个字节 `uvFlip`；cook 前支持两个环境变量覆盖
   `WHALE3D_COOK_FACE_ATLAS=0/1`、`WHALE3D_COOK_UV_FLIP=0/1`。
2. 读盘时按版本分支：`version >= 7` 直接采用文件里的 `faceAtlas` / `uvFlip`；`version < 7` 沿用老逻辑（`faceAtlas = morph==0`、`uvFlip = true`），**旧 wgm 全部照旧能读**。
3. `src/pass.h`、`src/model_impl.h`：新增 `uvFlip` 字段与 uniform 位置。
4. `assets/shaders/model.frag` 与内置 fallback：`vec2 uv = vec2(vUV.x, uUvFlip != 0 ? (1.0 - vUV.y) : vUV.y);`。
5. 重编：`ninja wg3d_core` → `g++ @build/wg3d-dll/link.rsp` → 覆盖 `F:\WhaleGirlPet\3d\wg3d.dll`；cook 用 `cook_main.cpp + libwg3d.a` 重链。

**验证**：两个 wgm 的尾部字节确实不同——`v8_noflip` 末字节 `0`，`v8_flip` 末字节 `1`，说明标志真的写进去了。B1 老包（v6 格式）在改后的 DLL 上重截，女仆装、蓝发、面部都正常，说明兼容分支没破。

**踩到的坑**：运行时读的是 `F:\WhaleGirlPet\assets\shaders\model.frag`（cwd 相对路径优先），不是 `3d\engine\assets\shaders`。那份 11 月 30 日的旧副本没有 `uUvFlip`，导致前两次 A/B 截图完全一样。已备份为 `model.frag.bak20261209` 并换成新版。

## 三·补二：贴图仍然错位，且已排除 V 翻转

- 关掉脸图集、`uvFlip=1` 与 `uvFlip=0` 各截一张，两种都错，只是错法不同 → 不是翻转方向的问题。
- 把 13 个材质全部指向同一张人体贴图再进引擎，脸依旧是红黑条纹 → 不是材质/贴图索引错位。
- 去掉了形态键（`export_apply=True`，morph=0）后，脸色终于对上了皮肤，但嘴周与胸口仍有黑色块 → **保留形态键导出会把 UV 弄坏**（引擎读 morph 属性时把 UV 通道读串了），这是目前最可能的根因。

所以下一步不是继续试参数，而是查 `loader_gltf.cpp` 里 morph target 的 accessor 解析：带 `targets` 的 primitive，TEXCOORD_0 的读取偏移对不对。



## 四、还没做的

- 引擎侧 `wgm` 格式加两个标志位：`faceAtlas`（是否脸图集）、`uvFlip`（是否需要 1-v）。改完要重编 `whale3d.exe`。
- 眼睛在 Blender 里是黑的：眼球材质烘焙后丢了虹膜，需要单独处理（眼球贴图不能按人体 UV 烘）。
- 写实皮肤进引擎仍是 Toon 光照，没有 PBR/SSS，表情也没有映射（162 个 morph 是 MPFB 的 28 组基础形，不是 ARKit 52）。
- 女仆装、耳鳍、鲸尾都还没往这套骨架上挂。

## 三·补三：morph 是真凶，但不是一个 UV 翻转问题

对比 `realistic_v11.wgm`（导出时 `export_apply=True`，morph=0）与带 morph 的 v8：

- 带 morph 的两版（`uvFlip=0/1`）里，**头骨几何本身被拉长**，不是单纯贴图错位——说明 28 个 MPFB 宏滑块被当成 ARKit 语义槽塞进去了，delta 对不上，权重一给就变形。
- 去掉 morph 后（v11，43,600 tris / 52 joints / 0 morph），头部贴图和皮肤终于对上；全身图里 T 恤正面、牛仔裤正面也对，但手臂、小腿、袖口仍是黑块——这些部位采到了各自贴图的空白区。

结论分两条：
1. **表情路径必须重做**：MPFB 的 28 个宏形（身高、体重、肌肉…）不是表情，不能当 morph 导。要么在 Blender 里烘一套 ARKit 52 组，要么引擎侧按名字白名单只收表情类 shape key。
2. **剩余黑块是 UV/图集问题**，下一步用一个四色象限贴图做最小复现，先分清是“UV 读错”还是“贴图区域本身是黑的”。



## 五、文件

- 引擎 wgm v7：`3d\engine\src\model.cpp`、`pass.h`、`model_impl.h`、`assets\shaders\model.frag`
- 部署 DLL：`F:\WhaleGirlPet\3d\wg3d.dll`（21:43 重链）
- 运行时 shader：`F:\WhaleGirlPet\assets\shaders\model.frag`（旧版备份 `.bak20261209`）
- 两种约定对照包：`realistic_v8_noflip.wgm`（末字节 0）、`realistic_v8_flip.wgm`（末字节 1）
- 无 morph 版本：`realistic_v11.wgm`（43,600 tris / 52 joints / 0 morph）
- B1 回归：`b1_regression_20261209.png`（v20 老包，正常）

- 绑定工程：`F:\WhaleGirlPet\build\realistic\realistic_rigged_v7.blend`
- 引擎包：`F:\WhaleGirlPet\build\realistic\realistic_v7.wgm` + `realistic_v7.tex*.msz`
- Blender 着装全身：`F:\WhaleGirlPet\build\realistic\body_clothed_v1.png`
- 引擎截图（问题证据）：`engine_head_v4.png`（全白脸）、`engine_head_v7.png`（UV 错位）
- 脚本：`rig_and_export.py`、`bake_and_export.py`、`flatten_materials.py`、`flip_uv_export.py`、`render_clothed.py`
