# 写实资产进引擎：贴图链路修正记录（2026-12-09）

## 一、这一轮解决了什么

### 1. 四色棋盘判定：UV 读取是对的

用 512² 八等分四色棋盘替换全部贴图导出 `uvcheck.glb` → `uvcheck.wgm`（43,600 tris / 52 joints / 0 morph），
引擎截图 `uvcheck_head.png` 显示色块在脸上成块、边界干净、无拉伸错位。

结论：`uvFlip=1` 下 UV 采样链路正确，**此前黑块不是 UV 读错**。

### 2. 黑块真因：贴图本身在那些 UV 岛上是黑的

把全材质统一指到 `bake_Human_body.png`（`uvcheck2.wgm`，截图 `uvcheck2_body.png`）后，
手臂、小腿、袖口依旧黑，但脸/躯干正常。对照烘焙图可以看到：
图集里只有颈圈、手、耳、唇、躯干、脚，**手臂与腿的 UV 岛整块是空的黑区**。

即：当时的烘焙没有覆盖到全部 UV 岛，不是采样路径问题。

### 3. 弃用烘焙，直接上 MakeHuman 原始贴图

不再走 Cycles 烘焙，改为直接引用资产包里的原图：

| 部位 | 贴图 |
|---|---|
| 人体 7 个材质槽 | `skins/young_asian_female/young_lightskinned_female_diffuse3.png`（4096²） |
| 头发 | `hair/long01/long01_diffuse.png` |
| 眉毛 | `eyebrows/eyebrow004/eyebrow004.png` |
| 睫毛 | `eyelashes/eyelashes01/eyelashes01.png` |
| 眼球 | `blue_eye.png`（由 `brown_eye.png` 用 HSV 改色生成冷蓝瞳） |
| 上衣 / 鞋 | 纯色 Principled（0.16,0.34,0.62）/（0.09,0.09,0.11） |

服装之所以改纯色：MPFB 载入 `female_casualsuit01` 时材质阶段报过
`ValueError('Cannot load empty file name')`，其烘焙结果大面积是黑，先以纯色替代保证观感可用。

结果：`realistic_v14.wgm`（8.95 MB glb）——头脸皮肤、五官、发丝都有内容，黑块消失。

### 4. 发帽缺失：基础网格与求值网格差 0.24 m 的坑复现

v14/v15 截图里头顶是秃的，发际线呈锯齿状。排查过程：

- 关掉头发 alpha（`hair_opaque.wgm`）后画面不变 → 不是透明裁切。
- 按高度带测包围盒：头发在 1.38–1.42 段的 x 半宽 0.077、前缘 y=-0.130，都比头（0.061 / -0.121）大，
  理论上包住了头 → 说明发帽几何本身在头顶是**开口**的。
- 第一次补发帽（`export_v16.py`）用了 `human.data` 基础网格，结果渲染出一个巨大的后脑壳
  （`engine_head_v16.png`）。原因就是老坑：基础网格未求值，比实际模型大一圈。
- 改为 `evaluated_depsgraph_get()` + `to_mesh()` 取面，只保留 `z>1.360` 或 `y>0.020 且 z>1.22` 的面，
  沿法线外推 0.010，Solidify 0.005，权重用 KDTree 最近邻从基础网格搬过来 → `realistic_v17.wgm`（44,812 tris）。

结果：`engine_head_v17.png` 头顶被发帽盖住，不再是秃顶。

## 二、当前状态（`realistic_v17.wgm`）

已解决：
- 手臂/小腿/袖口黑块
- 秃顶
- 眼球有冷蓝虹膜贴图

未解决（按优先级）：
1. **眼睛看起来是闭着的**：上眼睑几何/形态默认盖住眼球，需要开眼（MPFB 的 eyelid 参数或形态键）。
2. **发际线是硬锯齿边**：发帽边界直接 Solidify，需要柔化（边界内缩 + 渐隐，或改用沿发际线曲线生成的帽）。
3. **眉毛看不见**：贴图已指向 `eyebrow004.png`，但可能被外推的皮肤或发帽遮住，需要再外推或换更粗的眉形。
4. **服装是紧身衣观感**：纯色贴体，暂时只解决"不黑"，版型（T 恤/裙装轮廓）未做。
5. **脸部偏蜡**：引擎仍是 Toon 光照，无 SSS/法线；写实皮肤需要至少一张法线贴图 + 更中性的 shading。

## 三、复现命令

```powershell
# 导出（Blender 4.5）
& "C:\Program Files\Blender Foundation\Blender 4.5\blender.exe" -b `
  F:\WhaleGirlPet\build\realistic\realistic_rigged_v4.blend `
  --python F:\WhaleGirlPet\build\realistic\export_v15.py

# cook
$env:WHALE3D_COOK_FACE_ATLAS='0'; $env:WHALE3D_COOK_UV_FLIP='1'
& F:\WhaleGirlPet\3d\engine\build\whale3d-cook.exe realistic_v15.glb realistic_v15.wgm

# 截图
powershell -File F:\WhaleGirlPet\docs\character-finish\capture_printwindow.ps1 `
  -Model ...\realistic_v17.wgm -Out ...\engine_head_v17.png -Head 1 -Radius 1.45
```

## 四、文件清单

- 诊断：`uv_checker.png`、`uvcheck.glb/.wgm`、`uvcheck_head.png`、`uvcheck2.glb/.wgm`、`uvcheck2_body.png`
- 对照：`nohair.glb/.wgm`、`nohair_head.png`、`hair_opaque.glb/.wgm`、`hair_opaque_head.png`
- 版本：`realistic_v14/v15/v16/v17.glb`、`realistic_v14/v15/v16/v17.wgm`
- 场景：`realistic_rigged_v14/v15/v16/v17.blend`
- 截图：`engine_head_v14/v15/v16/v17.png`、`engine_body_v14/v17.png`
- 脚本：`export_v14.py`、`export_v15.py`、`export_v16.py`、`export_v17.py`、`hair_opaque.py`、`band.py`
- 贴图：`blue_eye.png`

## 五、开眼与肩部黑块（v18–v21）

### 开眼：MPFB 官方 target 可用，但要用在「基础网格」上

- 目标文件：`targets/expression/units/asian/eye-left-opened-up.target.gz` / `eye-right-…`，各 194 个顶点，
  格式为 `顶点索引 dx dy dz`（MakeHuman 基础坐标）。
- 关键事实：这些索引落在**基础网格**的 z≈1.543–1.560 区间，对应变形前的眼部高度；
  变形后（宏滑块收缩 0.24 m）眼在 z≈1.33。所以目标必须加到基础网格，不能加到求值网格。
- `realistic_v18`（加开眼 + 抬眉两个键）出现头顶两根尖刺：抬眉目标里有超出眉区的顶点，弃用。
- `realistic_v20`（只留 `zz_eye_open` + 反向 `zz_eye_slit`）无尖刺，眼裂明显张开。
- 另一条事实：`Human` 挂了三个 MASK 修改器（`Hide helpers`、`Delete.female_casualsuit01`、`Delete.shoes01`），
  基础网格 19,158 顶点、求值后只有 8,550。**任何按索引改顶点的操作都必须在基础网格上做**，
  否则索引整体错位（v19 就是这么炸的：`index 11465 out of range, size 8550`）。

### 肩部/领口黑块：衣服法线内翻

`realistic_v17` 的领口和肩头有黑色缺口。对 `Human.female_casualsuit01` 与 `Human.shoes01`
执行 `mesh.normals_make_consistent(inside=False)` 后重新导出（`realistic_v21`），黑缺口消失。

### 当前最好版本

`realistic_v21.wgm`（44,812 tris / 52 joints / 0 morph / 9,008,324 B glb）：
皮肤贴图正确、头发盖住头顶、肩部无黑块、眼裂已张开。

残留：
1. 虹膜在引擎里几乎看不见（眼球材质/贴图映射待查，可能是眼贴图 UV 或眼球朝向）。
2. 发际线是硬锯齿（发帽 Solidify 边缘）。
3. 眉毛仍不可见。
4. 服装是纯色紧身衣，无版型。
5. 脸部偏蜡，缺法线与 SSS。

## 六、眼球重建（v22–v32）

### MPFB 原眼球为什么“看不见虹膜”

- 原 `high-poly` 眼球是 1064 顶点、1020 面的双眼球；UV 铺满 0.036–0.991 全图。
- 直接贴 `brown_eye.png` 时引擎里只看到灰白巩膜，虹膜不在可见区。
- 把眼贴图上下翻转（`blue_eye_flip.png`）后虹膜出现，但落在上外眼角，呈“外斜视”。
- 按贴图暗区算虹膜 UV 中心 → 反查最近顶点，得到虹膜朝向 `(±0.72, +0.69, 0.02)`，
  即**虹膜朝后**，需要 133.8° 旋转才转向 −Y。旋转后虹膜变成眼眶边缘的一圈环，说明这套 UV 与贴图并非一一对应，
  继续调旋转没有意义。

### 改为自建眼球

1. 删除原 `high-poly`。
2. 巩膜：UV 球，半径 8 mm，位置 `x=±0.0305, z=1.333`。
3. 虹膜：**同半径球的 36° 球冠**（24 面），半径放大 1.012 贴住角膜，贴 `iris_disc.png`
   （自绘 256² 蓝虹膜 + 黑瞳 + 纤维）。
4. 关键定位：实测眼窝皮肤前缘 `y_min = -0.131`（z 1.319–1.347 区间），
   因此球心设 `y = -0.1155`，球冠随之。

### 踩过的坑

- 先用平面圆片当虹膜：圆片在球面之前 0.3 mm 会被球挡住（世界坐标 y 差 0.0003），
  推前之后又变成“贴在脸上的硬币”。
- 改用球冠后贴合问题消失，`realistic_v32` 里两只眼是蓝虹膜 + 黑瞳，正视可见。

### 当前最好版本

`realistic_v32.wgm`（44,308 tris / 52 joints / 0 morph / 8,392,848 B glb）：
皮肤贴图正确、头发盖顶、肩部无黑块、眼裂张开、蓝虹膜可见。

残留（按优先级）：
1. 眼球仍略外凸、巩膜偏白，需要再收 1 mm 并把巩膜压到 0.80 灰度。
2. 发际线硬锯齿。
3. 眉毛不可见。
4. 服装无版型。
5. 缺法线/SSS，脸偏蜡。

## 七、发际线与眉毛（v33–v35）

### 发帽花掉的真正原因

发帽是从头部面片复制来的，**UV 仍是皮肤 UV**，却挂了 `long01.mhmat`（头发贴图）。
等于在头发贴图里随机采样，边界自然出现肤色/浅色碎块。改成纯色材质 `hair_cap_solid`
（0.085, 0.052, 0.045 / 粗糙度 0.48）后，头顶变成整块深色，碎块消失。

### 眉毛

原来给的是 `eyebrow004.png` + alpha clip，引擎片元里 `alpha < 0.45 discard` 会把细眉直接剔掉。
改纯色不透明 `brow_solid`（0.075, 0.055, 0.048）后眉毛可见，但形态偏"怒眉"，需要后续换眉形。

### 发际线锯齿：没解决，原因已定位

- 发帽边界只有 **20 个顶点**（删面留下的粗边），所以边缘是折线状。
- 试过 `SUBSURF(SIMPLE)` 两级再收边界：`BOUNDARY2` 仍是 20，三角面从 44.3k 涨到 60.7k，
  画面反而更乱（`realistic_v35`），已弃用，回退到 v33。
- 结论：靠"删面 + solidify"做不出自然发际线，下一步应改为**按发际线曲线生成帽体**
  （椭圆弧投影到头皮再挤出），或换一套自带闭合发帽的头发资产。

### 当前最好版本

`realistic_v33.wgm`（44,308 tris / 52 joints / 0 morph / 8,304,004 B glb）：
皮肤贴图正确、头顶纯色发帽、肩部无黑块、眼裂张开、蓝虹膜可见、眉毛可见、巩膜压到 0.80 灰。

## 八、发际线第二轮尝试（v36–v39）

- **v37（球冠 + Shrinkwrap）失败**：先按 `z = 1.314 - 0.714y` 切线切球冠，再 shrinkwrap 到头部。
  第一次 `CAP_VERTS 0`，原因是球体顶点是局部坐标、切平面用的是世界坐标；把位移烘进网格后能切出
  862 顶点 / 848 面，但贴头后出现大片破洞和错位（`engine_head_v37.png`），弃用。
- **v35（对发帽细分再收边）也失败**：边界顶点仍是 20，三角面 44.3k → 60.7k，画面更乱，已回退。
- **v39（沿边界长发梢）可用**：对 v33 的发帽取 74 条边界边，每条边向下拉出一片 7–17 mm 的随机长度四边形，
  共 74 片，x 方向外扩 1.2%，y 前移 1.8 mm。发际线从"一刀切的折线"变成不规则碎发，遮住了硬边。
  `realistic_v39.wgm`：44,900 tris / **53 joints**（比之前多 1，待查）/ 0 morph / 8,330,800 B。
- 结论：这套"删面 + 补发梢"只能做到"不明显"，做不到自然发际线。真要过关需要换自带闭合发帽的头发资产，
  或改用曲线（hair curves）生成。

### v39 文件

`realistic_v39.glb/.wgm`、`realistic_rigged_v39.blend`、`engine_head_v39.png`、`export_v39.py`

## 九、53 关节根因与 bob01 换发尝试（v40–v44）

### 53 关节：是伪顶点组，不是骨骼

- `Human.rig` 骨骼数在 v33 和 v39 里都是 **52**。
- 问题出在 `eye_iris_L.001` 上多了一个 `mixamorig:Head.001` 顶点组（建眼球时重复创建同名组被自动改名），
  glTF 导出把它当成了第 53 个关节。
- 修法：导出前删掉所有名字不在骨架里的顶点组。v40 起 cook 日志恢复 `52 joints`。

### bob01（闭合发帽）导入实测：三次拟合都不成立

| 版本 | 做法 | 结果 |
|---|---|---|
| v40 | 直接导入 + 按 1.429/1.666 缩放 | 导入器转轴，发帽落到 y≈-5，画面全是头发内壁 |
| v41 | 指定 `forward_axis='Y', up_axis='Z'` | 原始 bbox 不变（x −1.13~0.96, y 5.72~8.05, z −0.80~1.67），说明资产本身不是标准朝向 |
| v42 | 绕 X 转 90° 后按头高 1.05 倍缩放、顶对齐 | bbox 变成 y −0.486~0.26，深度 0.75 m（头只有 0.31 m），刘海盖住眼睛 |
| v43/v44 | 再缩 0.8、y 压 0.72、整体上抬 24 mm | 刘海仍在眼部，贴图上的红色高光变成两道竖条 |

结论：bob01 的建模轴向与比例和这套头骨不匹配，靠全局缩放/平移凑不出来；
要用它必须做逐区域变形（发际线对齐 + 后脑贴合），成本高于收益。

### 现状

当前最好仍是 `realistic_v33.wgm`（发帽 + 侧分长发 + 蓝眼 + 可见眉）。
v40–v44 的价值是：**确认了 53 关节根因并修掉**，以及**排除了 MakeHuman 换发这条路**。

下一步二选一：
1. 用 VRoid Studio 自建/自带闭合发帽的发型导出（合规，需桌面 GUI 操作）。
2. 在 Blender 里手工重做发际线（沿曲线建帽），成本高但完全可控。

## 十、v45：给冻结底模补表情 Morph（2026-12-10）

### 为什么必须补

v33 是 0 morph。引擎日志里 `face=smile / face=sad` 只是状态字符串，
脸上不会有任何变化——闭眼、微笑、惊讶全部失效。这就是「0 morph 是隐患」的实证。

### 关键发现：UDP 情绪层只驱动 4 个 Fcl 语义

- 引擎 `model.cpp` 的情绪混合层（joy/sorrow/angry/mouth-open）写的是
  `weights[0..3]`，对应 `Fcl_ALL_Joy / Fcl_ALL_Sorrow / Fcl_ALL_Angry / Fcl_MTH_A`。
- v45 第一版只加了 27 个 ARKit 名字的键，`WHALE3D_MORPH_TRACE=1` 能看到
  `MorphWeights joy=...` 在爬，但 `MorphTrace maxDelta=0.00000`——名字对不上，位移为 0。
- 第二版把 ARKit 键**组合**成四个 Fcl 键，`maxDelta` 立刻变成 0.008+，表情可见。

### 烘焙管线的两个坑

1. `modifier_apply` 不能作用于带形态键的网格。做法：复制 Human →
   `object.convert(target='MESH')`（一次性应用 MASK + 宏形）→ 删原对象 →
   补回 Armature 修改器与父级。**必须先 `pose_position='REST'`**，否则会把姿态烘进网格。
2. `shape_key_add` 在没有任何形态键时，第一个键会变成 Basis（relative_key 指向自己）。
   结果：第一个表情凭空消失，其余键以变形脸为基准。必须先显式建 `Basis`。

### 幅度

420 px 窗口里头部约 100 px，1 mm ≈ 0.5 px。第一版 smile 6 mm 在 0.53 权重下只有 1.5 px，
肉眼几乎不可见。放大到 12.5 mm（嘴角）/24 mm（下颌）/9 mm（皱眉）后才读得出来。

### 成品

- `realistic_v45.glb`（8,139,128 B）/ `realistic_v45.wgm`（31304 tris / 52 joints / 115 morph targets）
- 27 个 ARKit 键（眼、嘴、颊、下颌）+ 7 个眉键 + 4 个 Fcl 组合键（头）/ 2 个 Fcl 眉键
- 引擎实测：`happy` 嘴角上扬+颧部抬起；`sad` 嘴角下垂；`WHALE3D_BLINK_HOLD=1` 双眼闭合
- 截图：`engine_happy_v45.png`、`engine_sad_v45.png`、`engine_blink_v45.png`、`engine_neutral_v45.png`

### 仍未解决

- 表情幅度偏大时嘴角会把下巴带出褶皱（蒙皮权重是 MPFB 自动生成的，没有口轮匝肌分区）。
- 发际线锯齿、额头在闭眼时轻微拉扯（blink 区域吃到了发际线附近的顶点）。
- 三角形从 44308 降到 31304：`convert` 把 MASK 真正烘掉了（v33 的 export_apply 没完全删），
  身体外观一致，但要在后续版本确认没有误删内部面。
- 换装（圣诞装）、ASR→LLM→TTS 整链仍未接到 v45。

## 十一、surprised 进白名单 + v3.4 realistic 便携包

### 引擎侧改动（`3d/engine/src`）

- `Model::applyEmotion` 新增 surprise 分支（`surprised / surprise / shock / shocked`），
  不再走 joy 的笑脸，而是单独的目标：`morphSurpriseTarget`。
- `model_impl.h` 增 `morphSurpriseTarget/Current`；`loader_gltf.cpp` 载入时清零。
- `buildMorphWeights`：惊喜时 `JawOpen = max(speakingBlend, surprise*0.8)`，
  `BrowInnerUp 0.9`、`BrowOuterUp 0.85`、`EyeWide 0.9`。
- 重编 `wg3d.dll` 并覆盖 `F:\WhaleGirlPet\3d\wg3d.dll`（3,544,624 B，2026-12-10 20:37）。

### 去掉会叠加的 Fcl 组合键

v45 第二版同时有 ARKit 键和 Fcl 组合键，引擎把两套都写进权重，
微笑变成「双倍幅度」，下巴被拉皱。定稿只保留 ARKit 一族（B1 的 VRoid 资产才用 Fcl），
`realistic_v45.glb` 回到 23 个脸部键 + 5 个眉键，cook 后 97 个 morph target。

### Python 侧

`app/emotion_bridge.py` 的 `RENDER_EMOTIONS` 和 `PERFORMANCE_FOR_EMOTION`
补上 `surprised / surprise`，否则 LLM 输出惊喜会在桥接层就被丢掉。

### 便携包

- 目录：`build\3d-package-v34-realistic`（19 个文件，40,238,968 B）
- 压缩：`dist\3d\whale3d-whale-girl-v3.4-realistic-dev.zip`（26,033,894 B）
- 内容：`whale3d.exe` + `SDL3.dll` + 新 `wg3d.dll` + `assets/shaders` +
  `whale_girl.wgm` + `realistic_v45.wgm` 与四张 `.msz` + `realistic_v33.wgm` 对照
- 解压后实测 60 秒：30 fps 稳定、内存 134.0 → 133.9 MB（无增长）、
  自动眨眼在日志里出现过 `face=blink`，`happy/surprised/sad` 均被接受。

### 还没做

- 安装器（Inno）还没加 3.4 条目，目前只有便携 zip。
- 2 小时浸泡未跑，只跑了 60 秒冒烟。
- ASR→LLM→TTS→UDP 整链、以及 RMS 驱动 `JawOpen` 的口型同步还没接。

## 十二、v45 表情回归：happy 别名与眨眼覆盖（2026-12-10）

### 结论：morph 管线是通的，之前是入口和 QA 覆盖的问题

- `realistic_v45.wgm` cook 后 31,304 tris / 52 joints / 97 morph targets；WGM 里 `JawOpen` 最大位移 0.02396 m、`MouthSmileLeft` 0.01098 m、`EyeBlinkLeft` 0.01661 m，位移不是 0。
- `test_morph_api` 对 v45 全项 PASS：`happy` 预设写入 `MouthSmileLeft`，`JOY` 别名可用，`neutral` 清空预设层，未知 morph 被拒绝。
- `Model::setFace` 之前只接受 `open/blink/smile/sad/angry`。`WHALE3D_FACE=happy` 返回 false，headless summary 里 `face` 仍是 `open`；所以“happy 截图不笑”首先是入口没生效，不是 morph 没算。
- 自动眨眼 `triggerBlink()` 会把 `forcedFace` 清零。QA 进程跑 5 秒后只要眨一次眼，强制笑脸就永久回到中性；这是第二层覆盖问题。

### 引擎侧改动（`3d/engine/src/model.cpp`，engine 目录仍是 .gitignore 的私有树）

1. `setFace()` 增加与 `applyEmotion()` 一致的同义词：
   - `smile / happy / joy / excited / laugh` → forcedFace=2，`morphJoyTarget=1.0`
   - `sad / tired / sleepy / bored` → 负脸第 0 帧，`morphSorrowTarget=1.0`
   - `angry` → 负脸第 1 帧，`morphAngryTarget=1.0`
2. `triggerBlink()` 保存并恢复 `forcedFace`，眨眼只做覆盖，不再改变脸型模式。
3. `test_morph_api.cpp` 增加三条回归：happy 别名被接受、别名驱动 `MouthSmileLeft`、眨眼后 forced happy 仍保持 `faceName()=="smile"`。

### 验证

- `test_morph_api_v45.exe realistic_v45.wgm` → `RESULT PASS`（新增 4 条检查全 PASS）。
- 修复后 `WHALE3D_FACE=happy` 的 headless summary：`"face":"smile"`。
- 冻结 idle 的对照图：`v45_freeze_neutral.png`（中性） vs `v45_freeze_happy.png`（嘴角上扬、眼裂收窄）；不冻结时 idle 相位会让差异看起来更小。
- 运行库：`F:\WhaleGirlPet\3d\wg3d.dll` 3,545,136 B，2026-12-10 20:47；旧库备份 `wg3d.dll.bak-facealiases-20261210`。

### 仍未解决

- 基础眉形本身偏“怒眉”，ARKit 的 BrowInnerUp 只能叠加，不能把静息眉形变平；要改底模眉骨/眉片顶点或换眉形。
- 发际线硬锯齿、服装无版型、缺法线/SSS 仍是 v33 遗留项，v45 没有改变。
- 表情幅度偏大时嘴角会带出下巴褶皱，MPFB 自动权重没有口轮匝肌分区。
