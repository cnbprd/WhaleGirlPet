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

### 还没做（已被第十二节覆盖）

- 安装器已补 3.4 条目并静默安装验证通过。
- 2 小时浸泡已于 20:45 启动（见第十二节）。
- ASR→LLM→TTS→UDP 整链与 RMS 口型已在 `tools/cognitive_loop.py` 跑通。

## 十二、v3.4-realistic 安装器 + 认知闭环 v0（2026-12-10 21:00）

### 安装器与浸泡

- `installer/build_3d_installers.ps1` 的 `$packages` 首位新增
  `Version='3.4.0' / Suffix='-realistic-dev' / PayloadKey='3.4.0-realistic-dev'`。
  zip 路径必须相对仓库根写成 `dist\3d\...`，写成 `3d\...` 会报 Package not found。
- 产物：`dist\3d\WhaleGirlPet-Setup-3.4.0-realistic-dev.exe`，26,092,008 B，
  SHA256 前缀 `564c8ffdd7fddf6143d274debdb4eca4`。
- 静默安装到 `build\install-test-v34-realistic`，exit=0，whale3d.exe / SDL3.dll /
  wg3d.dll / realistic_v45.wgm + 4 张 msz / realistic_v33.wgm / whale_girl.wgm 齐全。
- 2 小时浸泡 20:45 启动（app_pid=12684，`--duration=7200`），
  日志 `3d\longrun_v34realistic.monitor.log`；到 21:01 已 16 分钟，
  RSS 稳定 134.9 MB，CPU 线性增长，无泄漏迹象。

### 认知闭环 v0（`tools/cognitive_loop.py`）

链路：麦克风能量 VAD → faster-whisper base → 本地 dafeiyu.cpp 4B
（JSON 约束输出 reply/emotion/intensity）→ edge-tts 生成 mp3 →
`av` 解码 24 kHz 单声道 → 按 50 ms 块算 RMS → `sounddevice` 播放的同时
把 `{"emotion","intensity","source","speaking":true,"level"}` 发到 47832。

三个实测坑：

1. **本机 Ollama 不可用**：`/api/tags` 正常，但推理 500，
   原因是 `llama-server.exe` 缺失（Ollama 0.40 安装不完整）。
   闭环改走项目自带 `runtime/dafeiyu/dafeiyu-server.exe`，`ServerManager`
   需强制 `ollama_broken=True`，否则 `chat()` 直接返回 `local_not_ready`。
2. **mmproj 误配**：`runtime/models` 里只剩一个 gemma 的 mmproj，
   `mmproj_for()` 会把它配给 qwen 权重，报
   `mismatch between text model (n_embd=2560) and mmproj (n_embd=1536)`。
   纯文本对话在脚本里把 `mmproj_for` 置空即可。
3. **测试发包必须按实时节奏**：一次 burst 发 40 个包，引擎只推进一帧，
   `mouth` 会瞬间衰减回 0，容易误判「口型不工作」。按 20 Hz 持续发时，
   引擎日志 `mouth=0.93`，抽帧可见嘴唇张开（`engine_testspeaking.png`）。

### 验收证据

- 真实麦克风一轮（扬声器放问题、麦克风实录）：
  ASR「那肥鱼,你覺得今天天氣怎麼樣?」→ 回复「哇，好暖和呀，想抱抱你！」
  → edge-tts 3.02 s → 引擎 `mouth` 峰值 0.95。
- 固定问题「大肥鱼，你觉得今天天气怎么样？」的演示：
  回复「好热好热，想钻进你怀里！」happy/0.8，`mouth` 0.00–0.93。
- 视频：`build\whale_girl_cognitive_demo.mp4`（900×980，4.4 s，H.264+AAC）。
  画面是 v45 引擎实时窗口 12 fps 抓帧（头部机位 radius=1.1、CAM_HEAD=1），
  字幕与配音来自同一次 LLM/TTS 产物；**不是**一镜到底的现场麦克风录像，
  现场麦克风链路由上面那轮单独验证。

### Release Notes 头发措辞（定稿）

> v3.4 已实现双形态、全量表情与身体动力学，认知闭环已初步打通。
> 已知问题：当前角色头发资产仍在迭代中，部分发片为视觉过渡方案，
> 后续版本将提供更自然的 VRM 头发资产。

### 还没做

- `cognitive_loop.py` 尚未并进 `app/main.py` 的常驻对话；目前是独立进程。
- Whisper base 对「大肥鱼」偶尔听成「那肥鱼」，且会输出繁体；需要换 small
  或加简体后处理。
- 2 小时浸泡要等 22:45 收尾；演示视频是预生成回复后的回放录屏。

### 直连 GGUF 路径修正（21:10）

`F:\WhaleGirlPetApp\workspace` 里只有 Ollama 的 manifest
（deepseek-coder / gemma4-e2b / qwen3.5 都是 1 KB 左右的 JSON），
没有模型 blobs，不能当成本地权重用；真正的 GGUF 在
`F:\WhaleGirlPetApp\models`：

- `qwen3.5-4b.gguf` 2,648,593,216 B
- `gemma4-e2b-latest.gguf` 3,427,880,672 B

`cognitive_loop.py` 默认改为直接加载
`F:\WhaleGirlPetApp\models\qwen3.5-4b.gguf`，经
`runtime/dafeiyu/dafeiyu-server.exe` 起本地 OpenAI 兼容服务，
**全程不经过 Ollama**；也支持 `--model` 指定任意 GGUF。
实测加载 6 秒（系统缓存热），回复「我呀，是从深海游过来的哦！」，
TTS 2.88 秒，UDP 口型正常。

### 三套模型灌入 workspace + 本地调用工具（21:18–21:26）

`workspace` 里原来那三个“模型”只是 1 KB 的 Ollama manifest；这次从
`D:\Ollama\workspace\blobs` 把真权重整份复制进 workspace，并按模型建目录：

| 模型 | 文件 | 字节 | SHA256 |
|---|---|---|---|
| qwen3.5:4b | `qwen3.5\4b\qwen3.5-4b.gguf` | 2,648,593,216 | `a9d0a3e1…ac50` |
| qwen3.5 mmproj | `qwen3.5\4b\mmproj-qwen3.5-4b.gguf` | 675,569,120 | `e56a899b…ca60` |
| gemma4-e2b:latest | `gemma4-e2b\latest\gemma4-e2b-latest.gguf` | 3,427,880,672 | `539a3fdd…9677` |
| deepseek-coder:6.7b | `deepseek-coder\6.7b-instruct\deepseek-coder-6.7b-instruct.gguf` | 3,827,819,904 | `59bb50d8…2ceb` |

四个 SHA256 与 Ollama blob digest 完全一致，无 `.part` 残留，总 10.58 GB。
踩坑：tag 路径（如 `workspace\qwen3.5\4b`）本身是 manifest 文件，必须先改名为
`manifest.json`、建同名目录，再往目录里复制，否则 `Could not create file`。

新增 `workspace\local_model_tool.py`（直连 GGUF，不经过 Ollama）：

```powershell
python local_model_tool.py list
python local_model_tool.py doctor          # 三模型 + server 全 PASS
python local_model_tool.py chat --model qwen3.5:4b --prompt "你好" --json
python local_model_tool.py serve --model gemma4-e2b:latest --port 8099
python local_model_tool.py embed           # 写进 ..\config.json
```

`embed` 把三套模型按 brain/fast/tool 写成绝对路径，`llm_backend` 锁定
`dafeiyu_cpp`、端口 8092，并备份原 config。实测应用侧解析：
brain→workspace qwen、fast→workspace gemma、tool→workspace deepseek。
`cognitive_loop.py` 默认模型也改为 workspace qwen，21:24 文本轮实测回复
「今天超开心，一直在游～」happy/0.8，TTS 4.08 秒。

单模型冷启动实测：qwen 7.1 秒 / gemma 2.5 秒 / deepseek 9.2 秒（含加载）。

### 2 小时浸泡 PASS 与 v3.4.0-test 包（12-11 00:20）

浸泡日志 `3d\longrun_v34realistic.monitor.log`：

- 20:45:20 启动监控，20:45:16 启动引擎；22:45:31 `app_gone`。
- 120 条 `alive` 采样，0 条 error/fail/crash。
- RSS 40.0–135.1 MB；CPU 时间线性增长，无停滞。
- 引擎 `build\3d-package-v34-realistic\whale3d.log` 末行
  `fixed-step: ticks=416868 elapsed=6947.8`，帧率 27.9–30.1 FPS，
  31,304 tris、1.39–1.40 ms hitmask、face 在 smile/blink 间正常切换。
- 结论：2 小时 duration 到点自行退出，PASS。

发版包已按新 Release Notes 重打：

- 便携 zip：`dist\3d\whale3d-whale-girl-v3.4-realistic-dev.zip`
  26,035,162 B，19 个条目，已剔除运行日志 `whale3d.log`。
- 安装器：`dist\3d\WhaleGirlPet-Setup-3.4.0-realistic-dev.exe`
  26,092,146 B，SHA256 `db6eb1c5e0e3bf25ca84c942130324d698f7f32212f1f33e079e6339a4e440a4`。
- 静默安装到 `build\install-test-v34-final`，exit=0，26 个文件 / 44,651,370 B，
  v45 的 wgm 与 4 张 msz 齐全，`PACKAGE-NOTES.md` 为新版。
- 尚未推 GitHub Release；本地候选已就绪。

### ASR 升级：small + opencc + 唤醒词纠正（12-11 00:28）

同一段 3.10 秒历史录音 `build\cognitive_last.wav` 的三组对照：

| 模型 / prompt | 原始输出 |
|---|---|
| base / `大肥鱼，鲸鱼娘。` | `那肥鱼,你覺得今天天氣怎麼樣?` |
| small / `大肥鱼，鲸鱼娘。` | `大肥鱼,你觉得今天天气怎么样?` |
| small / 长 prompt 罗列三个称呼 | `鲸鱼娘 鲸鱼娘 鲸鱼娘 鲸鱼娘 你觉得今天天气怎么样?` |

结论：small + 短 prompt 最稳；长 prompt 会让 small 对「鲸鱼娘」重复偏置。

改动：

- `cognitive_loop.py` 默认 `ASR_MODEL=small`，缓存单例，只加载一次。
- `WhisperModel(..., local_files_only=True)`；否则每次加载会联网检查，
  被墙时卡 43.9 秒（实测 base/small 都是），离线缓存加载只需 2.2–2.3 秒。
- `opencc` t2s 繁转简；再只纠正「那肥鱼/大飞鱼/大飞魚/打肥鱼」四个近音。
- 新增 `--wav`，可用历史录音复跑完整链路，不必开麦。
- 新增 `warm_asr()`，麦克风模式启动时先把 small 加载好。

实测完整 WAV 轮：ASR `大肥鱼,你觉得今天天气怎么样?`（3.08 秒）→
回复「好暖和呀，想贴贴你。」happy/0.8 → TTS 2.62 秒 → 播放结束。

另一个坑：`build\_socket.py` 是 Blender 辅助脚本，会遮住标准库 `socket`；
在 `build\` 下运行任何 Python 脚本都要先把该目录移出 `sys.path`。

### 主应用 ASR 同步升级（12-11 00:35）

`app/asr_whisper.py` 原来默认 `base`，和独立闭环不是一套。现在改为 **auto**：

- 本地有 `small` 快照就用 small，没有则回退 base；不把 483MB 强塞进安装包。
- `_load_model` 已经优先走本地 snapshot，不会联网检查；实测加载 1.6–1.7 秒。
- `transcribe_wav` 输出统一走 opencc t2s + 四个唤醒词近音纠正。
- 主应用 `AsrService` 本来就在启动时 `preload_async()`，所以 small 会在界面起来后
  后台加载，不再等第一次说话。
- `requirements.txt` 增加 `opencc-python-reimplemented`。

应用模块实测 `build\cognitive_last.wav`：

```json
{"ok": true, "text": "大肥鱼,你觉得今天天气怎么样?", "conf": 0.708,
 "avg_logprob": -0.345, "elapsed_ms": 3114, "language": "zh"}
```

这是主应用真正会走的路径，不是独立脚本的旁路。

`AsrService` 启动预加载实测（QCoreApplication，不起界面）：

```
[asr] whisper small cpu/int8 loaded from local in 1.6s
[asr] whisper base  cpu/int8 loaded from local in 0.7s
cache=[('small',...), ('base',...)]
```

small 是主识别，base 只服务 TTS 播放时的唤醒词打断；两个都在后台加载，
第一次说话不用再等模型。



### 现场麦克风诊断（12-11 01:05）：系统层没有可用人声

这轮没有继续改 ASR 模型，先把「麦克风到底有没有信号」查清楚了。结论是：
**应用侧已经能选设备、能处理原生采样率，但当前机器上没有一路输入能收到人声。**

逐设备实测（1.2 秒，float32，16 kHz 或设备原生率）：

- 默认 `#01 麦克风 (USB PnP Sound Device)` MME：rms `1.5e-05`，peak `0.0002`；
  换 22050/32000/44100/48000 仍是同一量级，基本是静音。
- `#27` 同一 USB PnP 的 WDM-KS 直采：rms `0.032`，peak `0.22`；
  FFT 主峰在 **50.0 Hz**，是工频哼声，不是人声。6 秒、10 秒两次录音都
  被 Whisper 判 `no_speech`。
- `#31 麦克风 (USB Audio Device)` WDM-KS：rms `0.0037`，几乎恒定；
  逐个输出设备播 1 kHz 测试音，`during/pre` 比值只有 `0.97–1.04`，
  说明它没有拾到扬声器声音，只是固定底噪。
- Realtek `#23/#25/#26` WDM-KS：int16 下出现满幅/溢出，float32 下
  `rms` 到 `1e12` 量级，驱动格式不匹配，不能作为稳定输入。

旁证：

- CoreAudio 端点 `麦克风 (USB PnP Sound Device)` 的
  `IAudioMeterInformation.GetPeakValue()` 连续 2 秒都是 `0.0`。
- 端点未静音，`GetMute()=False`，音量标量 `1.0`；强制再 `SetMute(False)`
  后复测，MME 仍静音、WDM-KS 仍只有 50 Hz。
- 设备状态：`USB\VID_08BB&PID_2902&MI_00`（PCM2902 USB 音频编解码器）
  状态 OK；它的 Mic 口需要真的插咪头，当前更像是只插了 USB 声卡、
  Mic 口空着，或用了不兼容的 TRRS 耳机。

因此这不是 `record_utterance` 的阈值问题，也不是 Whisper 的识别问题。
我补了三处应用侧能力，等硬件恢复后可以直接接：

1. `app/asr_whisper.py` 新增 `_resolve_input_device()`：支持
   `WHALE_ASR_DEVICE_INDEX`、`WHALE_ASR_INPUT_NAME`、`WHALE_ASR_HOSTAPI`
   三种选法，按名称+主机 API 选麦比死索引更稳。
2. `record_utterance` 先试 16 kHz；WDM-KS 设备拒绝 16 kHz 时，自动改用
   设备原生采样率（44100/48000），并在每个 50 ms 块内线性重采样到 16 kHz。
   实测 `device=27` 从 `Invalid device` 变成正常录制（rms 0.032、no_speech），
   说明回退链路本身是通的。
3. 回调增加去直流偏置；USB 声卡常见 DC 偏置不会再被 VAD 当成能量。

新增 `tools/mic_probe.py`：

```powershell
$py tools\mic_probe.py list
$py tools\mic_probe.py pick --seconds 1.5
$py tools\mic_probe.py test --device 31 --seconds 6
```

`pick` 会按 `speech%` 和 `hum%` 给每个输入打分；本机当前最高分是 #31，
但它的 `speech%` 只是恒定底噪，不是人声，所以工具明确提示“先检查 Mic 口”。

下一步是硬件动作，不是代码动作：把一只确认能用的麦克风插到
`USB PnP Sound Device` 的 Mic 口（或换 USB 麦克风），在 Windows
“声音设置 → 输入”里看到电平条随说话跳动，再跑 `mic_probe pick`，
把推荐索引写进 `WHALE_ASR_DEVICE_INDEX`。在那之前，现场麦克风不能算通过。

补充（12-11 00:55）：用户反馈“麦没问题”并提供屏幕录制
`屏幕录制 2026-12-11 005103.mp4`。核验结果：

- 录屏音轨解码为 16 kHz 单声道后 **rms=0.0、peak=0.0**，整段 114 秒全静音；
  它证明的是设备枚举/驱动界面，不是麦克风有输入。
- 为排除 PortAudio 单一路径，追加 **FFmpeg DirectShow** 独立采集
  `麦克风 (USB PnP Sound Device)` 5 秒：`rms=4.66e-06`、`peak=0.00012`，
  仍是静音。
- 用 Explorer 在用户桌面会话直接运行同一套诊断（绕开代理父子进程）：
  结果与代理内一致，MME `1.5e-05`、WASAPI shared `0.0`、
  WDM-KS 只有 50 Hz、`#31` 恒定 `0.004`。
- WASAPI 独占模式能打开 `#21`，但拿到的仍是 `rms=0.033` 的 50 Hz 工频；
  说明不是共享模式/会话隔离，而是端点没有收到人声。

因此当时的事实是：**设备在，驱动在，但代理侧采集没有音频信号**。如果这只麦在
QQ/录音机/豆包里确实能用，需要拿到那个应用实际使用的端点或一段非静音
录音，才能对齐。

## 现场麦克风最终验收（12-11 01:05）— PASS

用户提供 `C:\Users\yangmengke\Desktop\录音.m4a`，并确认是 Windows 录音机所录。
核验：

- 6.32 秒、48 kHz 立体声 AAC，`rms=0.205`、`peak=1.0`。
- `LocalState\Metadata\录音.m4a.json` 存在，确认来源是 Windows Sound Recorder。
- Whisper small 识别：`你好大肥鱼。今天天气怎么样?`，conf `0.794`。
- 随后用 `mic_live_test.py --device 1 --seconds 8` 在用户现场说话时录到
  `rms=0.1498`、`peak=0.99997`，识别 `大肥鱼,你觉得今天天气怎么样?`，
  conf `0.92`。
- `cognitive_loop.py --listen` 现场一轮：ASR 同一句，LLM 回复
  `今天天气真好，想和你一起玩`，`emotion=happy`、`intensity=0.8`，
  edge-tts 3.29 秒；引擎日志收到 125 个 `speaking=1` 包，level 覆盖
  `0.00–1.00`，`mouth` 峰值 `0.89`，`face=smile`。

结论修正：**麦克风本身、Windows 录音机、PortAudio 默认端点 #1 都是正常的，
现场麦克风验收 PASS。** 之前的“静音”是测试窗口内没有人说话、环境噪声
低于 VAD 阈值造成的假象，不是端点或驱动故障。此前“桌面采集拿不到信号”
的结论作废。

遗留性能问题：`cognitive_loop.record_utterance` 的静音阈值 `0.012` 偏低，
房间底噪就能让它一直录到 `max_seconds=12`，导致整轮从开口到回复约 18 秒。

## 延迟优化（12-11 01:13）

已改 `tools/cognitive_loop.py`：

- `record_utterance` 换成 `_UtteranceGate`：前 0.35 秒量底噪，门限取
  `median(noise)*2.5`、`noise+0.03`、`0.10` 三者最小值；收尾用
  `max(0.006, threshold*0.5, speech_peak*0.28)` 的相对跌幅，单轮上限 8 秒。
  离线回放：现场 8 秒录音保留 3.65 秒，录音机 6.3 秒录音保留 2.85 秒，
  历史 3.1 秒录音保留 3.0 秒。
- `transcribe` 补 `vad_filter=True`、`best_of=5`、`temperature=0`、
  `without_timestamps=True`；同一段 8 秒现场录音 ASR 从 **17.0 秒降到 3.48 秒**。
- LLM 系统提示压短，prompt 从 **165 token 降到 91 token**；本地引擎线程
  从 4 提到 8，prompt 预填 **6.2 秒降到 2.6 秒**，整轮 LLM
  **11.6 秒降到 7.8 秒**。
- 新增后台 `warm_llm()`，在等麦克风/ASR 时并行加载 LLM；`_manager()`
  加锁，避免预热线程和主线程重复起服务。
- 实测 `gemma4-e2b` 冷加载 21 秒，虽然推理只 4 秒，但不适合首轮；主脑
  仍保留 `qwen3.5:4b`。

## 打包适配（12-11 01:14）

`WhaleGirlPet.spec` 与 `build.ps1` 原先排除 `numpy`，且没有收集
`faster_whisper` 的 VAD 资源、`ctranslate2` DLL、`tokenizers` pyd、
`opencc` 字典和 `onnxruntime`。已改为：

- 从 `EXCLUDES` 移除 `numpy`；
- hiddenimports 增加 `asr_whisper / asr_service / numpy / sounddevice /
  faster_whisper / ctranslate2 / tokenizers / opencc / onnxruntime / av`；
- `collect_all('faster_whisper')`、`ctranslate2`、`tokenizers`；
- `opencc / onnxruntime / sounddevice` 由 PyInstaller contrib hook 收集。

用独立 `build\dist-asr-test` 构建验证，不动现有 `dist` 产物。

构建结果：

- 总 **408.6 MB / 736 文件**，其中 ctranslate2 65.4 MB、onnxruntime 44.1 MB、
  numpy 26.6 MB、faster_whisper 1.3 MB（含 `silero_vad_v6.onnx`）、
  OpenCC 字典 1.1 MB（含 `t2s.json` / `TSCharacters.txt`）、portaudio 1.9 MB。
- 新增 `app/main.py --asr-selftest`：不启动 GUI，直接调用
  `asr_whisper.recognize()`，结果写 `runtime\asr-selftest.json`，成功退出码 0。
- 源码自检：`ok=true`，`大肥鱼,你觉得今天天气怎么样?`，conf `0.881`，
  elapsed `7917 ms`。
- **打包版自检：exit=0，`ok=true`，同一句，conf `0.881`，elapsed `7756 ms`。**
  测试时把仓库 `runtime` 以 junction 挂到测试包旁边；验收后已移除 junction。

发版注意：最终安装器必须把 `runtime\models\asr` 的 small 快照一起带上，
否则安装版只能走 base/下载回退。当前 `F:\WhaleGirlPetApp\runtime` 里没有
`models\asr`，这是下一步要补的打包项。

## 新 VAD 现场验收与安装版 runtime 自检（12-11 01:26）

- `_UtteranceGate` 默认收尾从 0.7 秒调到 **0.9 秒**，避免停顿把一句话切碎。
- 01:25 现场第一轮：8 秒内无语音，`no_speech`；第二轮在新 VAD 下成功触发：
  门限 0.100，录音 1.30 秒、峰值 0.417，ASR 4.22 秒，
  LLM 约 8 秒，TTS 3.19 秒，播放完成。日志见 `build\live_loop_newvad2.log`。
- 这一轮识别文本是「看前期怎么样。」，偏短，疑似收尾过早；
  因此把 `WHALE_LOOP_END_SILENCE` 默认值改为 0.9。离线回放：
  `mic_live_test.wav` 保留 3.40 秒、`recorder.wav` 2.85 秒、
  `cognitive_last.wav` 0.95 秒。
- 把 small 快照复制到 `F:\WhaleGirlPetApp\runtime\models\asr`，
  总 486,213,279 B；`model.bin` 483,546,902 B。
- 用测试包 junction 指向 **安装版 runtime** 跑 `--asr-selftest`：
  `whisper small cpu/int8 loaded from local in 1.6s`，exit=0，
  conf `0.881`，elapsed `5454 ms`，结果 `build\asr-selftest-appruntime.json`。
  这验证了安装版目录结构能找到 small，而不是回退 base。
- 仍未做：安装器 `whale_pet.iss` 没有把 `runtime\models\asr` 写进 `[Files]`；
  当前只是本机 `F:\WhaleGirlPetApp\runtime` 已就位。

## base vs small 现场对照（12-11 01:35）

同一段现场 8 秒 `build\mic_live_test.wav`：

- base：加载 1.97 秒、ASR **1.15 秒**、`大肥鱼,你觉得今天天气怎么样?`、avg -0.112
- small：加载 1.83 秒、ASR **3.43 秒**、同一句、avg -0.126

6.31 秒录音机 `recorder.wav`：base 1.00 秒、small 3.42 秒，文本一致。
1.30 秒短句 `cognitive_last.wav`：base 输出「大肥鱼。」，
small 幻觉成「看前期怎么样。」（avg -1.156）。

结论：**桌面短指令默认 base**，比 small 快约 3 倍，短句更稳；small 只在
`WHALE_ASR_MODEL=small` 或 `WHALE_ASR_PREFER_SMALL=1` 时启用。

已改：

- `app/asr_whisper.py::_default_main_size()` 默认返回 base；
- `tools/cognitive_loop.py` 的 `WHISPER_MODEL` 默认 base；
- 安装版 runtime 同时放入 base（145,217,532 B）和 small，便于显式切换；
- 重打 `build\dist-asr-test`，打包版 `--asr-selftest`：base 加载 0.6 秒，
  exit=0，conf **0.894**，elapsed **1925 ms**；包体 **428,431,151 B / 736 文件**。
  日志 `build\pyi-asr-build3.log`，结果 `build\asr-selftest-base-packaged.json`。

安装器建议：只带 base，安装包比带 small 少约 338 MB。`whale_pet.iss` 尚未
加入 `runtime\models\asr`，下一步按 base payload 打主应用安装器。

## 安装器 base payload 已挂上（12-11 01:40）

- 新增 `installer\stage_asr_base.ps1`，从 `runtime\models\asr` 复制 base
  快照到 `build\asr-base-payload`；实测总 **147,883,848 B**，`model.bin`
  **145,217,532 B**。
- `installer\whale_pet.iss` 的 `[Files]` 新增：
  `Source: "..\build\asr-base-payload\*"; DestDir: "{app}\runtime\models\asr"`，
  带 `skipifsourcedoesntexist`，目录缺失时旧构建仍可复用。
- 安装器文件头仍是 3.0.27，`dist\WhaleGirlPet` 仍是 2026-11-26 旧包；
  因此本轮只把 ASR payload 和脚本挂好，没有直接重打一个版本号错乱的安装包。
  下一步应先把 `dist\WhaleGirlPet` 切到新 ASR 包，再统一升版本编译。

## 3.1.1 安装器与真实麦克风验收（12-11 01:55）

- `app/paths.py` 版本升 **3.1.1**；`installer\whale_pet.iss` 的 AppVersion /
  AppVerName / UninstallDisplayName / OutputBaseFilename / SetupWindowTitle
  全部切到 3.1.1。
- `dist\WhaleGirlPet` 旧 2026-11-26 包已备份为
  `dist\WhaleGirlPet-3.0.27-backup-20261211`，新包从 `build\dist-asr-test`
  复制，**428,434,516 B / 736 文件**。
- 安装器编译 exit 0，`dist\WhaleGirlPet-Setup-3.1.1.exe`
  **276,507,001 B**，日志 `build\iscc-3.1.1.log`。
- 静默安装到 `build\install-test-asr-311`：exit 0，**646,967,510 B / 802 文件**；
  `runtime\models\asr\...\model.bin` **145,217,532 B**（base）。
  注意：安装器 `[Run]` 会自动启动 app，`Start-Process -Wait` 会一直等这个
  app，测试时需要手动关掉它。
- 安装版 `--asr-selftest`：exit 0，base 加载 0.6 秒，conf **0.894**，
  elapsed **1733 ms**。
- 安装版 `--mic-selftest`：真实 PortAudio 采集 **3.05 秒**，RMS **0.0608**，
  overflow 0；识别「大肥鱼,你觉得今天天气怎么样?」，conf **0.857**，
  ASR **1687 ms**，exit 0。结果 `build\mic-selftest-installed-311.json`。
- 01:53 的 0.9 秒 VAD 现场复跑仍是 `no_speech`（8 秒内没检测到人声）；
  0.9 秒目前只有离线回放证据，现场还没拿到完整一句。

## 3.1.3 版本对齐（12-11 02:05）

GitHub 已有 `v3.1.1` / `v3.1.2` 的历史 Release，不能复用 3.1.1 tag；主应用
版本改为 **3.1.3**，重新打包并编译：

- 包体 `dist\WhaleGirlPet` **428,434,516 B / 736 文件**。
- `dist\WhaleGirlPet-Setup-3.1.3.exe` **276,497,504 B**，ISCC exit 0，
  日志 `build\iscc-3.1.3.log`。
- 静默安装 `build\install-test-asr-313`：exit 0，**646,966,169 B / 798 文件**；
  base `model.bin` 145,217,532 B。
- 安装版 `--asr-selftest`：exit 0，base 加载 0.9 秒，conf **0.894**，
  elapsed **2279 ms**，结果 `build\asr-selftest-installed-313.json`。
- 真实麦克风 `--mic-selftest` 的 3.1.1 证据仍有效（同一份代码）；3.1.3
  没有再让用户重复说话。

## Release 归档（12-11 02:15）

- 分支 `feat/v3.3-observe` 已合并远端帧率/动力学 PR 并推送，工作区 **0 未提交项**；
  当前 HEAD `2036a3b`。
- **v3.4.0-test**（Pre-release，tag `7ddf508`）：
  `https://github.com/cnbprd/WhaleGirlPet/releases/tag/v3.4.0-test`
  资产：`whale3d-whale-girl-v3.4-realistic-dev.zip` 26,035,162 B；
  `WhaleGirlPet-Setup-3.4.0-realistic-dev.exe` 26,092,146 B + sha256。
- **v3.1.3**（Pre-release，tag `3f9e630`）：
  `https://github.com/cnbprd/WhaleGirlPet/releases/tag/v3.1.3`
  资产：`WhaleGirlPet-Setup-3.1.3.exe` 276,497,504 B + sha256；
  SHA256 `49ade44d84556ddee4522bd92da52b234329cc71a176e9e81900d970c202c944`。
- 用打包版真实麦克风录音 `build\install-test-asr-311\runtime\mic-selftest.wav`
  （3.05 秒）回放 0.9 秒 gate：`reason=ok`、`speech_start=7`、
  保留 **2.70 秒**、peak 0.164。这是真实语音的离线 gate 验证，不是实时现场；
  两次实时复跑都在 8 秒窗口内没检测到人声，仍未拿到实时 0.9 秒样本。
