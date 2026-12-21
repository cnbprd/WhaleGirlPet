# 1C Route B：从贴图表情切到真脸驱动

状态：**技术样机 morph 通路已打通；最终鲸鱼娘美术未定，不随 v3.3 公布。**
日期：2026-11-29

## 结论

路线 A 的负向表情是“2048×256 贴图条 + 开口混合”，正面能看，侧面不行。2026-11-29 的
多角度实测在 0° / ±30° 相机轨道下暴露了同一类问题：侧脸被深色发块压住，眼、嘴和脸颊
的轮廓在侧视时不再成立。继续在路线 A 上补贴图，收益已经很低。

路线 B 的技术门槛不是“换一个更漂亮的模型”，而是**模型必须带可驱动的脸**：morph target
（BlendShape）或 face/jaw/eye 骨。没有这两样，换上再好看的模型也只能继续贴图。

## 模型审计

用 `3d/tools/inspect_face_rig.py` 直接解析 GLB/VRM 的 JSON chunk，不启动 OpenGL：

| 模型 | 文件大小 | morph target | 脸/眼/颌骨 | VRM 表情组 | 路线 B 可用 |
| --- | --- | --- | --- | --- | --- |
| 当前 `whale_girl.vrm` | 351,708 B | 0 | 只有 `head` | 0 | 否 |
| `VRoid_V110_Female_v1.1.3.vrm`（技术样机） | 23,297,820 B | 1,116 | `J_Adj_L_FaceEye`、`J_Adj_R_FaceEye` 等 | 70 组 / 52 ARKit | 是 |

审计产物：

- `docs/route-b-current-audit.json`
- `docs/route-b-candidate-audit.json`

技术样机来源：`hinzka/52blendshapes-for-VRoid-face` Release `v1.1.3`。
许可页写明 Avatar / 企业 / 个人商用 / 再分发 / 修改均允许，署名不要求。
它只用于验证 loader 和表情协议，**不是最终鲸鱼娘美术**；最终资产必须保留鲸鱼娘的发型、
服装、尾巴和比例，不能把通用 VRoid 女孩直接当成品发出去。

## 已完成的“开启”动作

1. 新增只读审计工具 `3d/tools/inspect_face_rig.py`，把“有没有脸”变成可重复的硬门禁。
2. 技术样机已下载到 `build/route_b/`（构建缓存，不入库），并成功被现有 `whale3d.exe`
   加载：32,914 三角形、118 关节、0 动画；加载日志同时报出 **1,116 个 morph target**，
   当前鲸鱼娘模型同一字段是 **0**。这说明文件级兼容和脸数据都在，渲染器尚未消费它们。
3. 新增运行时计数 `Model::morphTargetCount()`，`Model loaded` 日志现在直接写
   `morph targets`；路线 B 不再靠文档猜“有没有脸”，加载即可判定。
4. 新增验收用相机轨道 `WHALE3D_CAM_YAW`，只给 QA 用，不进 UI。负向表情现在必须过
   0° / ±30° / 说话开口四类视角，不能再拿一张正面图签字。
5. 多角度基线已落盘：`build/negface_multiview/contact.png`、`faces.png`。路线 A 在
   ±30° 已经不合格，这就是切换到路线 B 的直接证据。

## Morph 数据通路实测（2026-11-29）

技术样机不再只是“能加载”：渲染器已经消费它的 morph target，并把结果拍成 0° / ±30° /
说话四类视角的证据。

- 解析 `primitives.targets` + `mesh.extras.targetNames`，只复制语义 target
  （`Fcl_ALL_Sorrow`、`Fcl_ALL_Angry`、`Fcl_ALL_Joy`、`Fcl_MTH_A`，以及
  `Fcl_BRW_*`、`Fcl_EYE_*`、`Fcl_MTH_*` 的分量 target），共 13 个语义。
- CPU 每帧从 `morphBase` 重算 `morphScratch`，按情绪/口型权重叠加后
  `glBufferSubData` 到独立 `morphVbo`；位置属性 0 改读该 VBO，其余属性仍走原
  interleaved VBO，因此 1,116 个 target 不需要全部上传，也不改索引/蒙皮。
- `uJoints` 从 64 扩到 128，样机 118 关节全部在 GTX 1060 上通过；运行时日志实测
  `GL_MAX_VERTEX_UNIFORM_COMPONENTS=4096`，128 个矩阵需要 2048 个 float，余量 2×。
  低端 GL3.3 设备仍要在加载时查这个上限，不够就降级到 UBO/骨骼纹理。
- 样机是 VRM 0.0，天然面朝 +Z，与当前 VRM 1.0 的 -Z 相反；加载时按
  `extensions.VRM.specVersion == "0.0"` 自动加 180° 根旋转，避免把后脑勺拍进验收图。
- 样机使用真实 UV + 多张材质贴图，新增 `uFaceAtlas` 分支：`morphTargetCount > 0`
  时直接按真实 UV 采样，不把样机贴图误当鲸鱼娘的 2048×256 四帧图集。

实拍结果：

- 加载：32,914 三角形、118 关节、**1,116 morph targets**、0 动画；正面会话
  `~28 fps`，CPU morph 上传 `model≈0.05 ms`。
- 说话：`sad_speak` / `angry_speak` 与闭口态像素差 230 / 222 个像素（阈值 8），
  日志 `speaking=1 level=0.80 mouth=0.75`，嘴部确实由 `Fcl_MTH_A` 打开，不是图集第
  4 帧。
- 负向：sad 与 angry 正面像素差 921 个像素；sad 上眼睑下垂、angry 眼睑收窄/眉压低，
  0° / ±30° 都能读到，侧脸不再被发片压住。
- 保留：样机是通用 VRoid，刘海仍压住一部分眉毛；最终鲸鱼娘美术必须让眉形可见，
  或在 3D 上叠一层可控的 2D 眉/眼线。样机的 0 动画只验证 morph/蒙皮/材质/UV，
  不验证待机动作。

证据：

- `docs/1c-route-b-morph.png`：0/±30 四态 12 张全身/头肩 contact。
- `docs/1c-route-b-morph-faces.png`：对应的 12 张面部裁图。
- `docs/route-b-morph-qa.json`：运行时计数、像素差、通过项和已知限制。
- `build/route_b_multiview_head/`：原始 12 张截图与每次运行的日志（构建缓存）。

## 专用重做（2026-11-29 拍板）

用户已选**专用重做**，不再给 VRoid 换皮。资产合同、52 ARKit 名单、视觉参考和引擎
双语义映射已落盘：

- `docs/1c-route-b-rebuild-spec.md`：专用脸的预算、骨架、52 target、导出和验收顺序。
- `docs/route-b-face-contract.json`：52 个 ARKit 名称 + 项目 preset 权重，权威数据。
- `docs/1c-route-b-rebuild-turnaround.png`、`docs/1c-route-b-rebuild-expression-sheet.png`、
  `docs/1c-route-b-rebuild-face-sheet.png`：三视图/全身表情/面部特写概念板。
- `3d/tools/check_face_contract.py`：资产合同门禁；VRoid 样机实测 `pass=false`，
  缺全部 52 ARKit 名，证明它不能当最终资产。
- `3d/tools/make_arkit52_fixture.py`：52-target 极简 GLB；合同检查 `pass=true`，
  `whale3d.exe` 加载报 `52 morph targets`，证明 ARKit 槽位已接上 loader。
- `3d/model.cpp` 已把语义槽从 13 扩到 65：VRoid Fcl 走 0–12，ARKit 走 13–64；
  最终资产只走 ARKit 槽，样机继续走旧槽。

专用 mesh 尚未产出：本机未检测到 Blender/VRoid Studio，M1 仍需要建模工具或模型师。
在 M1 之前，不把 fixture 或概念图当资产，也不替换生产 exe。

## 路线 B 的硬验收

- **资产门禁**：`route_b_ready=true`，至少 4 个 morph target，且具备 eye/jaw/brow/mouth
  骨或 8 个以上可用表情 target；不接受“只有 head 骨”的模型。
- **表情门禁**：sad / angry / speaking 三类，正面、左 30°、右 30° 各一张；
  侧视时眼、嘴、脸颊不能被头发或发片遮住；sad 不能看起来像笑。neutral 作为加载
  默认态单独抽检，不混进负向 12 张矩阵。
- **口型门禁**：说话态用开口 target/骨驱动，不用第四帧贴图；停止说话后 200 ms 内闭嘴。
- **性能门禁**：118 关节样机在无独显机器上不低于 20 fps；最终模型三角形数控制在
  35k 以内，贴图总内存不超过 60 MB。
- **发布门禁**：v3.3 不 push、不发 Release、不替换生产 exe/安装器；路线 B 只在本分支
  和构建缓存里推进。

## 下一步（按顺序）

1. 用技术样机过完 0/±30/说话矩阵（已完成），把结论从“能加载”改成“morph 能驱动、
   UV/蒙皮/材质不串”。下一步不再扩技术面，直接进入资产选择。
2. 决定最终鲸鱼娘资产路径：
   - **A：样机换皮**——保留 VRoid 骨架和 124 target 拓扑，替换发型/服装/尾巴/比例；
     代价是要接受 VRoid 头身和脸型基底。
   - **B：按同一套 52 blendshape 规范重做**——以鲸鱼娘原画为基准建模，脸、眉、眼、
     嘴全部暴露；成本更高，但不会被 VRoid 的刘海和脸型限制。
3. 在最终资产确定前，把低端 GL3.3 的 `uJoints[128]` 容量风险处理掉：运行时查
   `MAX_VERTEX_UNIFORM_COMPONENTS`，不够就降级到 UBO/骨骼纹理，不能只在 GTX 1060
   上“能跑”。
4. 给最终模型补 idle/walk 动画和表情过渡曲线；本轮的 0 动画样机只验证渲染通路。
5. 最终资产确定前，路线 A 仍保留为 v3.3 的现状，不删代码、不删 sidecar。

## 不做什么

- 不把通用 VRoid 样机当鲸鱼娘发布。
- 不在路线 B 没通过多角度验收前替换 hero 图或 3D exe。
- 不为路线 B 改安装器版本号或 Release 资产。
