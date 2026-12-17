# Toon + Idle Base 表现层原型（2026-12-03）

本文记录 v15b 资产上的第一轮“去塑料感”候选验证。所有改动只落在候选目录
`build/perf/`，没有替换 `3d/whale3d.exe`，也没有改安装器；v15b 24 h 浸泡不受影响。

## 1. 先校正两个事实

### 114 个 morph 不是“没启用”

`whale_girl.wgm` 加载日志为：

```
Model loaded: ... (67928 triangles, 65 joints, 114 morph targets, 0 animations)
```

WGM 运行时按 `faceAtlasMode = (morphTargetCount == 0)` 决定脸部路径；当前
`morphTargetCount=114`，所以走的是 **morph 路径**，不是四帧图集路径。

实测：设置 `WHALE3D_BLINK_HOLD=1`，同一帧下双眼闭合；不设置时睁开。
`docs/toon-accept/toon_blink_face.png` 是闭眼帧。四帧图集只作为
`morphTargetCount==0` 的 cooked 回退保留。

### 表情 morph 的覆盖面

VRM 解析结果：

- `mesh 0 body`：52 个 ARKit target，含 `EyeBlinkLeft/Right`、`EyeLookIn/Out/Up/Down`、
  `JawOpen`、`MouthSmileLeft/Right` 等；
- `EyeScleraL/R` 是**独立蒙皮网格**，每个只有 `EyeBlinkLeft/Right` 一个 target；
- 没有独立眼球骨骼（`EyeScleraL/R` 是 mesh node，不是 joint）。

所以“眨眼/表情”已经有可用的 morph 基础；“眼球 Saccade”仍缺眼球骨或瞳孔
位移 target，不能靠现有 52 个 ARKit target 直接做。

## 2. Toon 色阶 + 描边

### 色阶

候选 `build/perf/assets/shaders/model.frag` 把 half-Lambert 的连续过渡改成三档：

- `smoothstep(0.30, 0.34, wrap)`：暗面 → 中间调；
- `smoothstep(0.64, 0.68, wrap)`：中间调 → 亮面；
- 最终对比度取 `band = shadowStep * 0.64 + lightStep * 0.36`；
- 半球环境光为 `mix(vec3(0.26,0.25,0.26), vec3(0.31,0.34,0.39), up) * 0.82`；
- 保留低强度半球环境光，阴影侧加轻微冷色，亮面加轻微暖色；
- rim 从原来的宽 `pow(...,2.5)` 收到 `smoothstep(0.55,0.95,rim)*0.28`。

第一版三档是 `0.55 + 0.45`，在 420 px 桌面上暗面偏重，眼睛区域会读成一条黑带；
最终改成 `0.64 + 0.36` 并抬高环境光，保留色阶但不再把脸压成“面罩”。

### 描边

新增 inverted-hull pass：

- `assets/shaders/model.vert` 增加 `uOutline`、`uOutlineWidth`；在蒙皮后沿模型空间
  法线外扩 `0.0045`；
- 新增 `assets/shaders/outline.frag`，输出近黑偏冷色；
- `3d/engine/src/pass.h` / `model.cpp` 增加 `uOutline` uniform 和
  `pass.name == "outline"` 时 `glCullFace(GL_FRONT)` 的背面外壳绘制；
- 候选 `build/perf/assets/passes.json` 只注册 `outline`，生产
  `assets/passes.json` 未改。

红色诊断图 `toon_red.png` 证明 pass 确实画出了外壳；最终深色描边在黑色
headless 背景上不可见，但在浅色桌面上会显示为轮廓线。

## 3. Idle Base Pose

候选在 `applyPoseOffsetsSelfSkel()` 里叠加静态放松偏移：

```
LeftArm  roll -0.26
RightArm roll +0.26
LeftForeArm  yaw -0.18
RightForeArm yaw +0.18
Hips roll +0.025
```

这些值每帧在 clip 采样之后叠加，不会累积；`WHALE3D_IDLE_BASE=0` 可回 A-pose。
对比图 `idle_base_compare.png`：手臂从接近水平的 A-pose 降到身体两侧，肘部略弯；
未出现手臂穿裙或穿躯干。

## 4. 实测

候选二进制：`build/perf/whale3d_idle4.exe`，1,411,584 B，SHA256
`75149794BC3F8062D2DBE21DC6EDF132976EBF8FF3C42FA28C3F23A9694F9DA6`。

### 4.1 单实例 headless

第一轮干净单实例（`build/perf/idle_base6.json`）：120 帧，103.75 FPS，
p50 1.84 ms，p95 13.41 ms，p99 19.91 ms，RSS 85.9 MB，private 119.5 MB，
`gl_error=0x0`，`clip=idle`，`face=blink`。

最终柔和版复测（`build/perf/idle_base8.json`）：120 帧，48.13 FPS，p50 2.78 ms，
p95 42.01 ms，p99 64.86 ms，RSS 70.8 MB，private 103.8 MB，`face=blink`。
复测时 v15b 24 h 浸泡、浏览器和多次 headless 同时在跑，p95 被系统调度拉高；
这不是单实例干净基线，不能拿它宣布性能通过。

### 4.2 双形态 headless

`build/perf/dual_toon_idle2.json`：60 帧，28.53 FPS，p50 5.22 ms，p95 78.96 ms，
p99 110.05 ms，RSS 94.2 MB，private 134.9 MB，`Scene: 2 nodes`，`gl_error=0x0`。
同样受多实例争用影响；双体预加载的内存增量约 24 MB RSS。

### 4.3 可见窗口验收

- 进程：PID 292，启动 `2026-12-03 01:16:14`，`--duration=7200`，窗口 420×620。
- 启动时加 `WHALE3D_NO_SPRITE=1`，否则 `2d_bridge` 的整身 2D 覆盖层会叠在 3D 模型后面，
  看起来像“两个身体”；这不是双形态，是覆盖层。
- 生产 24 h 浸泡窗口与候选窗口在桌面上重叠；截图时必须临时隐藏或移开浸泡窗口，
  否则也会拍到两副身体。
- 干净待机录屏：`docs/toon-accept/v33_idle_10s.gif`（20 帧，500 ms/帧）。
- 干净单帧：`docs/toon-accept/toon_visible_clean2.png`。
- 可见帧率约 15.2 FPS（`model=0.19 ms`、`hitmask=0.39 ms`、`region≈3 ms`、
  `frame_last≈35 ms`）；浸泡 + 候选 + 浏览器同时运行，帧率不能作为单实例性能结论。
- 眼睛仍然偏暗：这是脸部贴图/眼球资产问题，不是这次 Toon 色阶造成的；留到 v3.4.0
  的面部与眼球工作处理。

对比：

- `docs/toon-accept/toon_compare.png`：旧 half-Lambert / toon+outline / 红色描边诊断
- `docs/toon-accept/idle_base_compare.png`：A-pose / idle base / 红色描边诊断
- `docs/toon-accept/toon_blink_face.png`：`WHALE3D_BLINK_HOLD=1` 的闭眼帧

## 5. Q 形态参考（只做造型研究，不是资产）

“大肥鱼”指 DeepSeek 娘化的 **蓝色大肥鱼 / 鲸鱼娘**，不是泛指的鲸鱼。已联网检索并生成
`docs/qform-accept/qform_reference_board.png`，保留五个识别点：深蓝渐变发、鳍耳、鲸尾、
深蓝女仆裙、白围裙 + 鲸鱼刺绣。

四张参考分别覆盖：

- 3D 圆腹短肢、头身比约 1:1.2、白围裙鲸鱼刺绣：`build/qref/3d_chubby.jpg`
- 2D 经典“我是吃白饭的蓝色大肥鱼”：`build/qref/classic_rice.jpg`
- 趴地吐泡泡待机：`build/qref/lying_bubbles.jpg`
- 抱鲸玩偶坐姿：`build/qref/sitting_plush.jpg`

这些图只用于 Q 版副形态的造型方向，不作为最终资产贴图；版权归原作者。Q 版 3D VRM/WGM
（目标 ≤30 joints）仍未制作。

## 6. 仍未解决

1. **脸部仍偏写实，眼睛发暗**：morph 能眨眼，但脸型、眼距、鼻梁是写实底模；眼睛网格
   被脸部遮挡或贴图过暗，Toon 光照不会把它变成二次元脸。成年鲸鱼娘仍是主形态，不降级；
   面部与眼球问题在 v3.4.0 解决。
2. **眼球 Saccade**：`EyeScleraL/R` 是蒙皮网格，没有 eye joint；v3.4 第一版已用
   ARKit `EyeLook*` morph 做瞳孔位移和小幅 idle saccade，见 `docs/v3.4-eye-look.md`；
   这仍不是眼球骨，位移范围受 target sculpt 限制。要真正独立转眼，仍需加眼球骨或
   独立瞳孔 mesh。
3. **头发仍只有 4 条 SpringBone 链**：`hair_side.L`、`hair_side.R`、`hair_back`、
   `tail`；其余发束是刚性的。补链是资产侧工作。
4. **描边在深色背景不可见**：这是颜色选择问题，不是 pass 失败；浅色桌面可见。
5. **未提升生产**：`3d/whale3d.exe` 仍是旧二进制；v15b 浸泡继续用旧生产基线。
6. **2 h 可见冒烟尚未跑完**：PID 292 于 01:16 启动，预计 03:16 左右结束；结束前不能
   宣布 v3.3.0 通过。

