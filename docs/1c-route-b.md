# 1C Route B：从贴图表情切到真脸驱动

状态：**已开启（技术验证阶段），不随 v3.3 公布。**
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

## 路线 B 的硬验收

- **资产门禁**：`route_b_ready=true`，至少 4 个 morph target，且具备 eye/jaw/brow/mouth
  骨或 8 个以上可用表情 target；不接受“只有 head 骨”的模型。
- **表情门禁**：neutral / sad / angry / speaking 四态，正面、左 30°、右 30° 各一张；
  侧视时眼、嘴、脸颊不能被头发或发片遮住；sad 不能看起来像笑。
- **口型门禁**：说话态用开口 target/骨驱动，不用第四帧贴图；停止说话后 200 ms 内闭嘴。
- **性能门禁**：118 关节样机在无独显机器上不低于 20 fps；最终模型三角形数控制在
  35k 以内，贴图总内存不超过 60 MB。
- **发布门禁**：v3.3 不 push、不发 Release、不替换生产 exe/安装器；路线 B 只在本分支
  和构建缓存里推进。

## 下一步（按顺序）

1. 渲染器补 morph target 数据通路：解析 `primitives.targets`，至少先驱动一个
   `sorrow`/`angry` 表情，证明不是“只能加载不能动”。
2. 把 VRM `blendShapeMaster` 的 preset 映射到项目情绪名：`sorrow -> sad`、
   `angry -> angry`、`joy -> happy`、`neutral -> neutral`。
3. 用技术样机过一遍 0/±30/说话四视角，确认门禁本身可用；再决定最终鲸鱼娘资产是
   “给样机换皮”还是“按同一套 52 blendshape 规范重做”。
4. 最终资产确定前，路线 A 仍保留为 v3.3 的现状，不删代码、不删 sidecar。

## 不做什么

- 不把通用 VRoid 样机当鲸鱼娘发布。
- 不在路线 B 没通过多角度验收前替换 hero 图或 3D exe。
- 不为路线 B 改安装器版本号或 Release 资产。
