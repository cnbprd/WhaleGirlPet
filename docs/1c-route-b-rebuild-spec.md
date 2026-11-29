# 1C Route B：鲸鱼娘专用脸重做合同

状态：**资产合同已锁定；专用 mesh 尚未产出。**
日期：2026-11-29
决策：不再给通用 VRoid 换皮，按鲸鱼娘原画重做专用 VRM 1.0 脸和身体。

## 为什么不做换皮

VRoid 样机已经证明 morph/蒙皮/材质/UV 通路可用，但它同时暴露了换皮的天花板：
124 个 Fcl_* target、118 关节、通用脸型、厚刘海压眉。换皮只能替换发型和衣服，
不能换掉脸型、眉形和 target 语义；hero 丑脸的根因仍在。专用重做要一次把这三件事
拿回来：**鲸鱼娘自己的脸、可见的眉、52 ARKit 的稳定语义**。

## 视觉基准

- 原画：`assets/skins/default.png`（深海蓝长发、蓝绿眼、女仆头饰、鲸鱼耳鳍/尾）。
- 表情概念板：`docs/1c-route-b-rebuild-expression-sheet.png`（四格全身）。
- 面部特写：`docs/1c-route-b-rebuild-face-sheet.png`（四格脸，sad/angry/speaking 差异）。
- 这三张是**造型参考**，不是最终贴图；最终资产必须由 mesh + 材质重新实现。

必须保留：蓝黑长发、蓝绿瞳、白色女仆头饰、鲸鱼耳鳍、鲸鱼尾、深海蓝/白女仆装。
必须改变：刘海向一侧分开，内眉和眉峰可见；眼睛不能长期半闭；脸型从 VRoid 的圆脸
改成鲸鱼娘原画的窄下颌；尾巴从贴片改成可动的 3 段链。

## 资产预算

| 项 | 上限 | 说明 |
| --- | --- | --- |
| 脸部三角形 | 8,000 | 眼、眉、嘴、脸颊要有足够边环 |
| 全身三角形 | 35,000 | 与现有 3D 底座同量级 |
| 关节 | 64 | 不复制 VRoid 的 118 关节 |
| 材质 | 8 | 皮肤/眼白/虹膜/高光/眉/口腔/舌/服装 |
| 贴图 | 2048 | 单张；不要 4K |
| morph target | 52 | ARKit 原名，不再混 Fcl_* |

## 骨架合同

- 必需：root、hips、spine、chest、neck、head、jaw、eyeL、eyeR。
- 身体：肩、上臂、前臂、手、大腿、小腿、脚，左右各一套。
- 头发：左右侧发各 1 条链；尾巴 3 段链；总链数 ≤ 8。
- 面部蒙皮：head 权重 1；jaw 只影响下颌/下唇；眼骨只影响眼球，不带动眼睑。
- 眉毛：单独薄片 mesh，绑 head；位于皮肤上方 1–2 mm，避免 z-fighting。
- 眼球：左右各一个独立 mesh，eyeL/eyeR 骨驱动；眼睑由 EyeBlink/EyeSquint target 驱动。

## 52 ARKit 合同

权威文件：`docs/route-b-face-contract.json`。52 个 target 必须全部存在、名称完全一致：

- 眉 5：BrowDownLeft/Right、BrowInnerUp、BrowOuterUpLeft/Right
- 颊 3：CheekPuff、CheekSquintLeft/Right
- 眼 14：EyeBlinkLeft/Right、EyeLookDown/In/Out/Up Left/Right、EyeSquintLeft/Right、EyeWideLeft/Right
- 颌 4：JawForward、JawLeft、JawRight、JawOpen
- 嘴 23：MouthClose/Funnel/Pucker/Left/Right、MouthSmile/Frown/Dimple/Stretch Left/Right、
  MouthRollLower/Upper、MouthShrugLower/Upper、MouthPressLeft/Right、
  MouthLowerDownLeft/Right、MouthUpperUpLeft/Right
- 鼻 2：NoseSneerLeft/Right
- 舌 1：TongueOut

项目 preset 权重写在合同 JSON 的 `project_presets`，引擎按同一张表驱动，不允许资产
和引擎各写一套。当前映射：

| 项目态 | 主 target |
| --- | --- |
| sad | BrowInnerUp 0.8、MouthFrown L/R 0.8、EyeSquint L/R 0.45 |
| angry | BrowDown L/R 0.9、EyeSquint L/R 0.7、MouthPress L/R 0.4、NoseSneer 0.2 |
| happy | MouthSmile L/R 0.8、CheekSquint L/R 0.6、EyeSquint L/R 0.4 |
| speaking | JawOpen = speakingLevel，MouthFunnel 0.15 |

## 引擎合同（已落地部分）

- `3d/model.cpp` 的 `morphSemanticForName` 现在同时识别 VRoid 的 13 个 Fcl 槽和
  52 个 ARKit 名；ARKit 槽位为 13–64。
- `uploadMorphVertices` 的权重数组从 13 扩到 65，按合同 JSON 的 preset 驱动；
  最终资产只走 ARKit 槽，VRoid 样机继续走旧槽，互不污染。
- 新增 `3d/tools/check_face_contract.py`：读 GLB/VRM，检查 52 个名称、preset 依赖、
  最大 skin 关节数；结果写 `docs/route-b-face-contract-check.json`。
- 新增 `3d/tools/make_arkit52_fixture.py`：生成一个 52-target 的极简 GLB，
  专门验证“命名合同能过 loader”，不冒充脸。
- 已实测：fixture 过合同检查 `pass=true`；`whale3d.exe` 加载 fixture 报
  `52 morph targets`，说明 ARKit 槽位和 morph VBO 路径已接上。
- 未实测：52 个 target 作用在真实脸 mesh 上的视觉、CPU 上传帧率、眼睑/嘴部遮挡。

## 导出合同

- 优先 **VRM 1.0（VRMC_vrm）**；glTF 2.0 + VRM 1.0 扩展，避免 VRM 0.x 的 180° 朝向补丁。
- 脸、眼、眉、口腔、舌、身体、头发分 mesh；不要把所有东西塞进一个 primitive。
- morph target 只挂在脸/眼睑/嘴；身体和头发不挂 52 target，避免每帧上传浪费。
- 动画：idle、walk 各一条；表情过渡由引擎做，不把表情烘进动画。
- 弹簧链：左右侧发、尾巴；不做全头物理。
- 导出前必须跑 `check_face_contract.py`，`pass=true` 才能进渲染验收。

## 验收顺序

1. **合同门禁**：52/52 target，`pass=true`；关节 ≤64；没有 Fcl_* 残留作为唯一驱动。
2. **静态门禁**：0° / 左 30° / 右 30°，neutral / sad / angry / speaking 四态；
   内眉在三个角度都可见；sad 不能像笑；说话嘴部必须张开。
3. **运动门禁**：idle 呼吸不带动眉毛；说话停止 200 ms 内 JawOpen 回到 0。
4. **性能门禁**：无独显设备 ≥20 fps；CPU morph 上传不超过 1 ms/帧。
5. **发布门禁**：v3.3 仍不 push、不发 Release；专用资产未过 1–4 前不替换生产 exe。

## 里程碑

- **M0（本轮）**：合同、52 名单、视觉参考、engine 双语义映射、fixture 验证。
- **M1（下一轮）**：Blender/VRM 插件或模型师产出 8k 面数脸 mesh + 52 shape keys；
  先只交头，不含身体。
- **M2**：头 + 眼 + 眉 + 嘴进引擎，过 0/±30 四态矩阵；不合格只改脸，不扩功能。
- **M3**：接身体、头发、尾巴、idle/walk；过 20 fps 和 200 ms 闭嘴。
- **M4**：整合进桌面宠物，更新 hero 静帧/演示图；v3.3 发布决策另开。

## 当前阻塞

本机未检测到 Blender、VRoid Studio 或等价建模工具；本轮不能伪称已经产出专用 mesh。
M1 需要先装 Blender + VRM 插件，或由模型师交付头模；这一步之前，引擎侧只做合同和
fixture 验证，不把 fixture 当资产。
