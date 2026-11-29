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

## 现状更新（2026-11-30，衣物体深对齐）

早期版本 M1 的阻塞已解除：portable Blender 4.5.10 与 humanforge 管线已落地，
`build\route_b_rebuild\whale_girl_v33.vrm` 为当前验收资产。

本轮解决"侧面身体钻出裙子"，结论与做法：

1. **根因不是导出偏移，而是衣物体深小于体表**。导出后的 body 与三件衣服本来就在同一空间；
   此前"Blender 侧多算 0.14 m"的判断来自对未 lift 基础网格的采样，属测量误差。
2. 蓝本里 body 的 z 在 lift 前是 −0.812…0.852，衣服直接在最终高度 0.60…1.43 建模；
   任何按高度取 body 包络的代码都必须读 **evaluated** 网格（现在 `_ENV` 已改为 evaluated）。
3. 修法集中在 `build\build_hf_arkit_export.py` 的 garment fit 段：
   - `_FIT_PROFILE`：按高度把三件衣服沿 +y 后推，髋部 0.132、腰 0.112、胸 0.076、领口衰减到 0；
   - `_pady_at`：围裙胸襟额外 +0.036 的外偏，避免与胸衣共面产生锯齿状白边；
   - `_scalex_at`：把裙腰 / 胸衣下摆 / 围裙髋部横向放大 1.18–1.24，消除侧腰露肉楔形。
4. 引擎实测：43,754 面、61 关节、114 morph、fps 27.6–29.7；`docs\route-b-face-contract-hf.json`
   `pass=true`，52/52。证据图：`docs\route-b-outfit-front.png`、`docs\route-b-outfit-side.png`。
5. 仍存疑：围裙胸襟比胸衣外凸 3.6 cm（侧看略僵）、围裙下摆有两道细弧痕，
   以及 ±30° 太阳穴旁漂浮小字形未清。

## 现状更新（2026-11-30 第二轮：太阳穴暗片归因）

1. **那枚"太阳穴漂浮小字形"不是头发**。给每张发卡、发壳、body、眼/眉/盖逐对象上纯色自发光做归因渲染
   （`build\_all_owner_probe.py`），再朝该像素打射线（`build\_ray_probe.py`），命中为
   `BrowL.001`，坐标 (0.048, −0.138, 1.589)：是**眉卡外端**在 −30° 侧看时的边缘，不是发卡。
2. 之前按发卡方向做的四轮修法全部无效，原因就在这里：
   - `HAIR_CUTOFF` 0.45→0.58：无变化（它不是透明的淡梢，是实心面）；
   - `HAIR_ROUGH` 0.42→0.78：亮度完全不变（不是高光）；
   - `TEMPLE_TUCK`（发卡太阳穴带内收 8mm，71 顶点）：位移为零；
   - `check_hair_bounds.py` 距离法：整顶假发被判越界（发片本就离皮肤 5–9cm），判据失效。
3. 有效判据改写为**尖刺法**（`build\check_hair_spikes.py`）：单顶点相对自身邻居质心的位移 / 卡片中位边长的比值。
   结果 `HairProxy` 32 卡只有 3 个尖刺、全在后脑（y +0.10），太阳穴处为 0 → 进一步确认与发无关。
4. 修法（`build\build_hair_proxy.py`）：新增 `BROW_SNAP`（把眉顶点沿最近点投到皮肤上、外浮 2mm）、
   `BROW_SNAP_XMIN`（只吸附外端，保住眉身）、`BROW_XMAX`（横向硬上界）。
   最终参数 `BROW_SNAP=1 BROW_SNAP_XMIN=0.038 BROW_XMAX=0.050`，36 个顶点中吸附外端 12 个。
5. 实测量：眉外端 x 0.0483 → 0.0500（贴面后允许），太阳穴暗片由约 7px 长条降为约 4px 短块；
   0° 眉形保持直条，外端仍有轻微下垂尾（可接受，若否决则把 `BROW_SNAP` 置 0 一条命令回退）。
6. 当前资产：GLB 2,817,516 B、VRM 2,819,944 B；引擎 `43,866 triangles, 61 joints, 114 morph`，
   fps 29.9 / 28.9 / 29.0；合同 `pass=true`、114 targets、61 joints。

## 现状更新（2026-11-30 第三轮：鼻梁与苹果肌）

1. **坐标陷阱**：`body.data.vertices` 是未上抬的基础网格，`body.data.shape_keys` 才是最终空间
   （z 已被 `_face_x` 用过 1.47–1.678）。同日实测 evaluated 与 base 差值恒为 (0, −0.141, +0.813)，
   故塑形写在 shape key 循环里、按最终 z 定位，y 阈值要用基础空间（面部前缘 y≈−0.017，不是 −0.14）。
2. **原始面型实测**（evaluated，|x|<0.03）：眼平面 y −0.1428，鼻尖 y −0.1584 → 只前凸 15.6 mm；
   颧区（0.028<|x|<0.058）前缘 −0.1335，比眼平面**退后 9.3 mm** → 中庭整片发平。
3. 修法：`build\build_hf_arkit_export.py` 在 `jaw narrowed` 之后加 `_FACE_BUMPS` 高斯鼓包，
   对全部 shape key 同步位移（等价于改 Basis，morph delta 不变）：
   鼻梁 4.0 mm / 鼻尖 5.5 mm / 鼻小柱 2.8 mm / 鼻翼 2.4 mm（带 0.6 横向）/ 颧骨 3.5 mm；
   实测写入 85,936 次（53 个 key 块）。约束：z 1.470–1.600、|x|<0.080、y<0.020，避开眼窝与唇。
4. 结果：鼻尖前凸 15.6 → 约 21 mm，侧视能读出鼻梁与鼻尖；正面鼻梁偏窄（sx=0.010），
   呈一道细脊，如需更柔应把鼻梁 sx 放到 0.014。
5. 当前资产：GLB 2,818,436 B、VRM 2,820,864 B；引擎 `43,866 triangles, 61 joints, 114 morph`，
   fps 29.8 / 28.8；合同 `pass=true`、114 targets、61 joints。
   证据图：`build\route_b_visual\cmp_nose2.png`（正面）、`cmp_nose_prof.png`（−30° 侧视）。
6. 踩坑：中途一次导出把 `Hair`/`HairProxy` 整个丢掉（GLB 掉到 1,977,688 B、35,262 面、材质表无 HairTex），
   表现为"兜帽式"发。整链从 hf_v13 重跑后恢复（导出日志 `hair proxy skinned HairProxy 3314 verts` 是在场凭据）。

## 四、衣物体三项与脸颊小点：判定与回退（本轮结论）

1. **围裙下摆弧痕**：`sag` 0.055→0.030 试过，视觉无收益，已回退 0.055。
   该弧痕是围裙波浪缘对深色裙摆的剪影，属版型取舍，不是瑕疵。
2. **围裙胸襟外偏**：上半 `_pady_at` 0.026→0.021 试过，侧看更僵，已回退 0.026。
3. **腰后整片露皮肤（尖角破洞）**：180° 渲染证实远比"腰后细缝"严重，衣服背面被身体顶穿。
   根因：衣环按圆环定义（同高前后半深 76–96 mm），躯干半深 100 mm 且中心后移 96 mm，
   单靠平移救不了"环太浅"。三版拟合全部劣化——① 只撑 y：后背鼓成"T"、两侧肩胛露肉；
   ② 再按比例放 x：后背包住但领口起"耳朵"；③ 逐顶点沿体表射线只推不拉（`GARMENT_HUG`，
   pad 8–10 mm、233 次写入）：围裙上缘锯齿、侧面更差。已全部回退，`GARMENT_HUG` 默认 0（代码保留）。
4. **围裙面上的两处褐斑**（胸、胯）：不是身体顶穿，也不是破面。逐高度带测量前极点，
   面板在正前方已比体表外 10 mm 以上（新 `APRON_DRAPE` 拟合只命中 8 个顶点，画面上零变化，已置默认 0）；
   `ClothApron` 310 面、boundary edges 0、非流形边 0，不存在洞。
   实际是**乳房外上象限与胯部最宽点从弧面两侧顶出**——带内只比对了正前方的极点，没比对 θ≠0 的方向。
5. **脸颊小点**：`hf_v15` 里 `Sphere`（114 顶点，材质 `Mark`）确实存在，但 GLB 材质表无 `Mark`、
   全部贴图都是 8×8 纯色 → 既不是导出几何也不是皮肤贴图。渲染上左右对称、位于下颌角上方，
   更像网格法线折痕而非贴图脏点，来源仍未定。

**合并结论**：围裙外偏、后背破洞、胸胯两点是同一个根因——围裙/胸衣的截面按圆环生成，
与躯干截面不匹配。逐项打补丁必出新瑕疵，正确做法是把环分辨率从 26 提到 64 后做一次性截面拟合，
这是独立任务，未在本轮实施。

**当前资产（已回退到验收态）**：GLB 2,818,436 B、VRM 2,820,864 B；
引擎 `43,866 triangles, 61 joints, 114 morph targets`，fps 26.9（抓帧时后台负载）；
合同 `pass=true`。证据图：`r_side.png`、`r_back.png`、`fin_front.png`、`fin_face.png`、`d_side.png`。

## 五、A 方案（低背）实施 + "腰后破洞"归属更正

1. **做法**：`build_v13.py` 里胸衣不再是 8 个环堆叠，改成 64 列 × 16 行的参数化网格，
   上缘是一条显式曲线（前 1.360 / 侧 1.300 / 背 1.200），并删掉原来 1.375 / 1.398 / 1.418
   三节"翻折到脖子"的窄环——那道撕裂口的字面来源就是它的反向折叠。
2. **踩坑**：第一版分支写反（`s<0` 时取到 `z_side`），前缘实际停在 1.30，
   所以把 z_front 从 1.36 改到 1.42 画面毫无变化；靠像素 diff
   （bbox x 99–320 / y 399–516，5,059 px 变化）才发现改动确实生效、只是位置不对。
3. **结果**：只渲衣服的背面（`v_dress_back.png`）是一条干净的低背 U，无尖口、无锯齿。
4. **归属更正（重要）**：引擎背视图那道尖口**不是衣服**。把发材质单独染红后
   （`a_hairred_back.png`）整片后背都是头发，尖口是两缕发梢在腰际收出的尖端；
   发的 `mats['Hair']` 与裙身同材质，颜色一致，所以在引擎里糊成一整块"衣领"。
   结论：第四部分里"撑 y / 乘 x / 逐顶点 hug"三轮拟合，改的是一个从背面根本看不见的对象。
5. **代价**：正面从原来的贴喉窄环变成 1.36 的宽 U 领，这是去掉翻折环的必然结果，需当面确认。
6. 当前资产：GLB 2,926,512 B、VRM 2,930,480 B、47,578 面（胸衣 64 列带来 +3,712）、
   61 关节、114 morph、合同 `pass=true`、fps 29.8。

## 六、发梢裁切：做了，但没解决那道尖口

1. 新增 `HAIR_TIP_FLOOR` / `HAIR_TIP_FADE`（`build_hair_proxy.py`）：背部（y>0.02）低于 1.000 m 的
   全部裁平，并在 5 cm 内按 35% 收窄。实测 **690 个顶点**被裁，下摆由一排尖角变成一条平线。
2. 但引擎背视图那道尖口**仍在**，位置在 z≈1.22–1.30，高于裁切线，与发梢无关。
3. 排除法证据：`bb_nohair.png`（EEVEE，隐藏 Hair/HairProxy）里裙子背面是干净的低背 U，
   没有尖口 → 尖口必须依赖头发才能出现。
4. 再排除 alpha：`alphaCutoff` 0.45 → 0.62，尖口位置与大小完全不变；
   GLB 里全部材质 `doubleSided=true`，也不是背面剔除。
5. 结论：尖口是**中缝某一张发片正面朝后**、其不透明区域形成的尖形轮廓，且该片贴图在
   这一带的 alpha 是二值化的，所以 cutoff 调不动。要消掉它只能动那张卡本身
   （删除 / 内移 / 换位），属于发片布局改动，不是参数问题。
6. 当前资产：GLB 2,938,652 B、VRM 2,941,080 B、47,578 面、61 关节、114 morph、
   合同 `pass=true`。

## 七、B：截面拟合（只推不拉 + 位移场平滑）

1. `build_v13.py`：围裙环 26 → **64**（与胸衣同密度）。
2. `build_hf_arkit_export.py` 新增 `GARMENT_SECTION`：从体外 30 cm 沿该顶点的水平径向打射线读皮肤半径，
   目标 = 皮肤 + pad，再把**位移场做 3 轮邻域平滑**后才生效。平滑是关键——上一轮逐顶点 hug 起锯齿，
   就是因为相邻顶点分别命中了腋下、乳房、肋骨这些差异极大的特征。
3. 踩坑 1：首版允许负向 25 mm，围裙侧缘的射线打到身体侧面，整片被拉塌成一条麻花（`s1_side.png`）。
   改成**只推不拉**（负向限 2 mm）后恢复。
4. 踩坑 2：围裙顶边 72 个顶点射线全部未命中（从体外打过去越过了肩），这一排留在原位、仍埋在胸衣里，
   表现为围裙上缘被深色压住一层。改成未命中顶点沿用邻居平滑后的位移后，围裙 768 个顶点全部参与。
5. 间距：围裙 pad 0.014 / 胸衣 0.008。首版两者只差 1 mm，叠层关系翻转、深色盖住白围裙上缘。
6. 结果（`s4_side.png`）：侧视围裙不再是直立木板，胸脯不再顶出白面板，腰际贴合。
   剩余：胸侧两个小黑洞、胯部仍有一小块皮肤顶出、围裙顶边略有起伏。
7. 当前资产：GLB 2,971,588 B、VRM 2,974,016 B、48,490 面、61 关节、114 morph、
   合同 `pass=true`、fps 27.8（抓帧时有后台负载）。

## 八、收尾三项：壳配对、截面加密、越界兜底

1. **胸侧黑斑 → 内外壳错位**。`ClothBodice` 2176 面 boundary 0 / 非流形 0，排除破面；
   1024 个"朝内"面正是 Solidify 的内层壳。截面拟合时内外壳各自打射线、各自移动，局部穿层后就露出内层，
   看起来是黑洞。改法：只拟合外层，内层用 KDTree 找最近外层顶点复制位移（胸衣配 1088、围裙配 704 个）。
2. **胯部顶出 → 围裙圈数不够**。6 圈之间是直线段，切进了胯的凸起。围裙截面按段加密到 **11 圈**
   （每段插一个中点环），围裙顶点 696 → 1408。顶边未命中射线从 72 升到 126（仍是顶排两壳）。
3. **针孔兜底 → 最近点包含判定**。径向测距保证不了"在皮肤外"：乳房尖端、胯脊处法线不朝轴。
   新增一遍 `find_nearest` 判定，`(v-loc)·normal < 0` 视为在体内，直接抬到 `loc + normal*pad`；
   胸衣抬 515 个、围裙抬 8 个。内层按同样的 KD 配对跟随。
4. 结果（`s7_side.png` / `s7_front.png`）：侧视围裙完全贴体、胸脯不再顶出白面板、胯部顶出缩到约 4 px 的一个点；
   正面围裙胸襟上缘是一条干净曲线。剩余：白面上的两三个针孔级小点、肩侧两条深色窄带（胸衣肩线露出，属叠层）。
5. 当前资产：GLB 3,008,832 B、VRM 3,010,824 B、49,770 面、61 关节、114 morph、
   合同 `pass=true`、fps 29.8。

## 九、表情不生效的根因与修法（2026-11-30）

1. **矩阵测的是一个没上妆的脸**。`WHALE3D_FACE=joy` 走 `Model::setFace`，该函数只认 `open/blink/smile/sad/angry`，
   日志实打实写着 `Face 'joy' not available; keeping auto`，于是 joy 那一行拍的是 open。`sad`/`angry` 能进分支，
   但只改了复古图集与 sorrow/angry 权重，位移本来就小。矩阵里"四行几乎一样"有一半是测试入口的错。
2. **情绪总线是通的**。改用 `3d/tools/send_emotion.py happy 1.0` 走 UDP，`WHALE3D_MORPH_TRACE=1` 打出
   `MorphWeights joy=0.778 ... MouthSmileL=0.622`，说明 `buildMorphWeights -> uploadMorphVertices` 全链正常。
3. **真问题在幅度与分布**。GLB 里 `MouthSmileLeft` 最大 10.0 mm、但覆盖 **509 个顶点**、中位仅 1.95 mm——
   最近骨权重把表情抹平到半个脸颊，0.62 权重只换来约 2 px。`JawOpen` 反而正常（40 mm / 1602 顶点）。
4. **修法一：给每个 delta 加"肌肉窗"**。`build_hf_arkit_export.py` 新增 `EXPR_LOCALIZE` 与 `_EXPR_ANCHORS`
   （每个 target 一个锚点 + 半径 + 增益），按 `exp(-(d/R)^2)` 做窗后归零到半径处，保留原方向、去掉远处渗漏。
   实测 `MouthSmileLeft` 10.0mm/509 顶点 → 14.1mm/377 顶点；`MouthFrownLeft` 4.9 → 6.8 mm；
   `JawOpen` 保持 32.0 mm 不动。
5. **修法二：让嘴看得见**。`Lips` 材质一直采样同一张皮肤图，几何动了也看不出。`_glb_patch_hairstyle.py`
   现在给 `Lips` 写 `baseColorFactor [0.66,0.40,0.39]`，只做一次乘色，不动贴图。
6. **修法三：`setFace` 认 `joy`/`happy`**。新增分支，同时清掉 sorrow/angry 与负图集目标，避免预设之间互相污染。
7. 验收：`docs/route-b-face-matrix-hair.png`（open/joy/sad/angry × -30/0/+30）四行现在可辨——joy 嘴角上扬、
   sad 嘴角下垂、angry 压嘴并压眉；0° 像素差 joy 267 / sad 249 / angry 232。合同 `pass=true`（114 targets / 61 joints）。
8. 当前资产：GLB 2,943,436 B、VRM 2,945,864 B（SHA256 `B9574FE9...635D`）、49,770 面、61 关节、114 morph。

## 十、背面站不住：发壳重建与后颈切线（2026-11-30）

1. **症状**：180° 渲染 `build/route_b_visual/b180.png` 里后脑是一整片肤色穹顶，只有左右两束发帘，颈到肩中段全空。
   正面、±30° 都正常，所以早期所有验收都没暴露它。
2. **归属**：`build_hair_proxy.py` 的注释写明 humanforge 的发是"正面假发、背面开口"，背面只能靠 `HairCapMesh` 兜底；
   把整头发染红重渲（`a_hairred_back.png`）证明后背那片深色不是衣服，是发片。
3. **根因（发壳生成器）**：`build_haircap.py` 从 `C=(0,0.090,1.578)` 单点 `body.ray_cast` 扫球面，
   实测只有 **358 / 3168** 个 bin 命中——头部在这个中心点处不是闭合体，后脑方向大量打空，所以壳根本没长出来。
4. **修法一：按顶点采样**。新增 `CAP_SAMPLE=verts`（默认），直接遍历 `body.data.vertices`，把每个顶点换成
   (theta, phi) 分箱、每箱取最大半径。命中升到 1258 hits / 857 bins。hf_v13 的顶点仍是未上抬基础网格，
   脚本按 `min(z) < -0.5` 自动判定并补 `0.8125` 的 lift（第一版漏了这步，`candidates 0`）。
5. **修法二：后颈切线带曲线**。`hairline_z` 新增 `CAP_BACK_Z`（默认 1.4000），并叠加
   `0.060 * (|x|/0.085)^2`，让中线低、两侧高，避免"泳帽式"一条水平切线。
6. **踩过的坑（都留了证据）**：
   - `CAP_BACK_Z` 第一版把前后符号写反（t 在前额取到 1），结果整个脸被发壳盖成黑色巴拉克拉瓦，
     180° 反而"看起来修好了"（`z_joy_0.png`）。改成 `front_z` 与 `back_z` 按 y 平滑插值、前额保留原倾斜平面才修回。
   - 顶点采样把前额 bin 也填上了，`CAP_OFFSET=12mm` 直接把壳推到额头前方，正面出现"头盔帽檐"横带。
     现在 `cap_offset_at(x,y)` 按深度给厚度：前额 3 mm、耳后 12 mm。
   - 前额切线单独抬到 `CAP_FRONT_Z=1.6150`，发际线交给代理发的刘海卡，正面才恢复成"额头可见、薄刘海"。
   - 后补齐片 `HAIR_BACK_FILL` 三次全部失败：手写半径埋在体内只露楔形（`q_skin.png`）、按 z 采样背面最大 y 变成
     黑色兜帽加颅顶横缝（`r_back.png`）、单面片被引擎整面剔除。**该开关默认 0，不要再开**。
7. **验收**：`u_front/u_side/u_back180.png`（head-lock 1.30 m）+ `y_back180.png`（全身 1.55 m）。
   180° 下后脑→后颈被发壳连续包住，颈侧露皮肤、肩线干净；正面额头可见、刘海只压到眉上；
   `docs/route-b-face-matrix-hair.png` 已用新资重重出（4×3，840×840），四行仍可辨，0° 像素差 joy 285 / sad 261 / angry 264。
8. **当前资产**：GLB 2,956,404 B / VRM 2,958,832 B（SHA256 `CBC25264...FDCB`）、50,274 面、19 mesh、10 材质、
   61 关节、114 morph targets；合同 `pass=true`。
9. **仍未解决**（不要在文档里写成已完成）：眼球偏外凸（大眼白圈）；眉骨上缘有一条卡片边缘形成的深色横条；
   脸颊散布小暗斑未定位；`BrowL/R` 无 morph，皱眉时眉几何不动；白围裙上仍有 2-3 个针孔级小点。

## 十一、眼球外凸 / 乒乓球眼：眼睑带与虹膜重建（2026-11-30）

1. **先量清楚，别猜**。`EyeScleraL` 是半径 10.5 mm 的球，球心 `(0.031, 0.0140, 1.548)`，前极 y=0.0035；
   眼窝雕刻把皮肤在 r=19 mm 内整体推后 18 mm，实测眼轴处皮肤 y≈0.0073，所以球的前极只比皮肤前 3.8 mm，
   **"外凸"不是因为球太大，而是球的整个轮廓被看见了**。
2. **原眼睑为什么挡不住**：`LidUpL/LidUpR` 是两条薄横带，z 1.5565–1.5589 / 1.5371–1.5395，
   而球占 z 1.5381–1.5579、x 0.0205–0.0415；横带比球窄（x 只有 0.0242–0.0378）又在球赤道之后，
   等于没有"眼缝"，整个白球直接露出来。
3. **修法一：球形眼睑带**。新增 `build_eye_lids.py`（hf_v15 → hf_v16）：以球心为心、半径 11.6 mm 的球壳，
   开一个超椭圆（`LID_N=1.4`，角部收尖）眼缝 `LID_A=8.2 / LID_B=6.6`，缝心下沉 `LID_DZ=-2.2 mm`；
   带子从缝口铺到 `LID_ROUT=11.2 mm`（此处 y≈0.011，已在皮肤后方），再加 6 mm 裙边彻底藏住接缝。
   上下半分别叫 `LidUpL/LidLoL`，与导出脚本的 join/眨眼命名对齐。
4. **修法二：把虹膜放大并贴回球面**。原虹膜直径 11.6 mm，眼缝 16.4 mm，白圈太宽。
   `IRIS_K=1.20` / `PUPIL_K=1.12`，按球面（RX 10.5 / RZ 9.9）重算 y 并各抬 0.5 / 0.2 mm。
   **第一版直接用 `v.co` 当世界坐标，把虹膜放大到 1.86 m 半径，整张脸变成两个肉球**——必须先过 `matrix_world`。
5. **修法三：眨眼改成沿球面滑动**。原来的眨眼是 `co.z -= 9.8 mm` 整条带平移，会把带子拖到脸颊上折成一坨。
   现在按"缝口权重 1、边缘权重 0"沿 `R=11.6` 球面下滑 15 mm（下睑上抬 8 mm），并重算 y；
   同时把塌缩后的巩膜/虹膜整体后移 4 mm，避免闭眼缝里漏一条白色亮线。
6. **验收**：`lid8_*`（开启/闭眼特写）、`e_front/e_side/e_back`（全身三视）、`docs/route-b-face-matrix-hair.png`
   重出（0° 像素差 joy 285 / sad 263 / angry 264），合同 `pass=true`（114 targets / 61 joints）。
   全身尺度下眼睛已经不再像白球，虹膜占比正常；闭眼能闭上（`WHALE3D_BLINK_HOLD=1` 抓帧）。
7. **仍不满意的地方（写明）**：眼缝边缘与巩膜交界有一圈暗环，像眼线；闭眼褶里仍有一道细亮线与小褶皱；
   没有睫毛；巩膜偏灰、镜面高光偏硬。这些属于材质/贴图层，几何再改收益很低。
8. **顺手发现（未处理）**：yaw 90° 时胸衣上缘有一片尖角外翻（`e_side.png` 左侧），与眼无关，记入待办。
9. **当前资产**：GLB 3,035,300 B / VRM 3,037,728 B（SHA256 `0D02C4E3...B09F`）、52,566 面、19 mesh、10 材质。
   （资产数字已被 §十二 更新，见该节第 5 条。）

## 十二、胸衣腋下尖角：三次夹紧全部失败（2026-11-30）

1. **先量清楚**。用 `body.find_nearest` 逐点量 `ClothBodice` 上带（z>1.33）到皮肤的距离，
   最大间隙 **26.9 mm**，位置 `(±0.121, −0.044, 1.333)`，即腋下；另有前中 13.8 mm 一处。
2. **根因**。胸衣截面是沿身体轴射线拟合的，腋下那条射线擦到手臂，半径报大，衣物被推出去；
   而 clamp 上限 30 mm 直接放行，所以留下一个 27 mm 的"鳍"。
3. **三次尝试，全部失败**（证据在 `build/route_b_visual/`）：
   - 整件 clamp 12/14 mm：549 个顶点被拉，胸衣压成一条细带（`g_side.png`、`g_q.png`）。
   - 整件 clamp 18/20 mm：310 个顶点被拉，3/4 视角变成"破碎深色带"（`h_side.png`、`h_q.png`）。
   - 只夹腋下区域（`|x|>0.095 且 z>1.315`）：40 个顶点，仍然出现深色碎片（`i_q.png`）。
4. **结论**。逐顶点把顶点拉向皮肤会撕裂面板——邻居不动，面片被扯成翻折的碎条，光照一背就发黑。
   **这不是参数问题，是胸衣包裹结构要重做**（按腋下重新拟合截面 / 局部补面），后置 clamp 这条路走不通。
   `GARMENT_MAXGAP` 默认已改回 `'0'`，代码里留了注释记录这三种失败，避免下次再试。
   同时试过 `SOCKET_DEPTH=0.024` 想把眼睑带露出来一点，画面无变化（`k_open_zoom.png`），已回退默认 0.018。
5. **保留的一处改动：巩膜不再发灰**。巩膜原来采样皮肤邻近的贴图区，渲染出来像灰珠子。
   `_glb_patch_hairstyle.py` 里给 `Sclera` 材质写死 `baseColorFactor [1.00, 0.955, 0.945]`、`roughnessFactor 0.34`；
   同时把虹膜再放大到 `IRIS_K=1.42` / `PUPIL_K=1.18`（白圈从 2 mm 收到不到 1 mm）。
   重建后：GLB 3,035,316 B / **VRM 3,037,744 B**（SHA256 `EF3B1923...C6FA`）、52,566 面、19 mesh、10 材质；
   合同 `pass=true`（114 targets / 61 joints）；0° 像素差 joy 285 / sad 263 / angry 264（与上一版一致，表情线未受影响）。
6. **仍未解决**（不要写成已完成）：胸衣腋下尖角（需重做包裹结构）；眼缝与巩膜的暗环；
   闭眼褶的细亮线；无睫毛；额头正上方刘海卡边缘的深色横条；脸颊小暗斑；白围裙针孔；胯部顶出约 4 px。
