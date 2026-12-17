# 3D 人物制作学习笔记（2026-12-07）

> 目的：不是泛泛收藏教程，而是把公开资料里的可验证方法，映射到「大肥鱼 / 鲸鱼娘」当前 v10d 的真实问题上：侧脸扁平、眼白圈、没有会动的眼皮、发丝穿脸、Toon 脸部阴影脏、表情回归弱。
>
> 结论先行：**v10d 的侧脸问题不是“再压一下脸皮”能解决的，是头部拓扑和侧面体积缺失；眼皮问题不是“再贴一条皮肤”能解决的，是眼睑没有进入脸皮网格、没有 blink/surprised 形态键或眼睑骨。**

---

## 1. 公开资料里反复出现的六条硬规则

### 1.1 面部拓扑：先做肌肉环，不要先做鼻子

- 面部拓扑的核心是围绕眼窝（orbicularis oculi）和嘴（orbicularis oris）的同心环；环要顺着肌肉收缩方向，不能横切。
- 嘴至少 2–3 圈同心环，表情范围大要 4–5 圈；嘴角允许 5 边极点，但极点要放在非活跃变形区。
- 眼睑至少要 2 圈环，一圈沿眼睑边缘，一圈提供体积；动画建议 3–4 圈眼眶环。动漫大眼需要更密的眼眶区，但“风格化”不会降低变形要求。
- 常见错误：眼、嘴区域出现三角形；环在活跃区中断；全脸密度均匀；用矩形网格直接盖曲面。

**对大肥鱼：** 现在的脸是 VRoid 前脸壳 + 局部缩放，眼窝是一个大几何开口，没有真正包住眼球的眼睑环。所以眼皮只能靠贴片，侧面必然穿帮。

来源：
- https://vsquad.art/blog/modeling-guide-to-achieving-good-face-topology
- https://devcody.com/why-is-my-topology-so-bad-edge-flow-guide-for-3d-modeling-beginners-0020/
- https://cloud.tencent.com/developer/article/2786596
- http://www.davidbadgerow.com/maya/downloads/files/HyperRealFacialRigging.pdf
- https://threedium.io/create/3d-models/refine

### 1.2 动漫头不是“正面一张脸”，至少要有三条边

- 动漫风格头的关键轮廓由三条边决定：正面脸颊/脸侧、侧面从下巴到额头的中线、3/4 视角的 cheek loop。
- 做法是先用一个球体做头骨 guide，再把正面、侧面、3/4 的轮廓桥接起来；耳朵、脖子可以后接，但头必须是一个有体积的球体，不是平板。
- 先定侧面剪影，再补正面细节；从正面、侧面、3/4、仰俯多个角度检查。

**对大肥鱼：** v10d 的 `y -= 2.0*x²` 只是在现有前脸壳上做横向弯折，没有后脑、颧骨、下颌角、耳后体积。30° 看到的是“脸皮边缘 + 头发”，所以像面具。正确路线是重做头骨 base，或至少补 side cheek/jaw 连接面，而不是继续调 warp 系数。

来源：
- https://80.lv/articles/make-3d-launch-from-dragon-ball-look-2d-in-blender/
- https://tips.clip-studio.com/en-us/articles/11980
- https://courses.cs.washington.edu/courses/cse458/19au/content/projects/project2/

### 1.3 眼睑要靠网格 + 形态键/骨骼，不靠贴片

- 眼睑是脸皮的一部分：上眼睑下压、下眼睑上抬，需要眼睑环和眼球体积配合；否则闭眼会切进眼球或闭不紧。
- Blender Studio 的面部绑定课程把眼睑做成 ribbon mesh + 眼睑变形骨 + 局部控制 + 权重 + auto blink；眉毛/脸颊用 shape keys。
- VRM 的标准表情用 BlendShape/Shape Key：`Blink`、`Blink_L`、`Blink_R`、`Joy`、`Angry`、`Sorrow`、`Fun`、`Surprised`、`Neutral`，口型 `A/I/U/E/O`。
- 每个形态键要用顶点组限制范围，左右分开做；相对形态键按 0–1 权重叠加。

**对大肥鱼：** v10d 的上眼皮是独立皮肤条，不参与 morph，所以 surprised 不能睁眼、sad/angry 只有嘴动。下一步应把上/下眼睑并进 Face 网格，做 2–3 圈眼睑环，再建 `Blink`、`Surprised`、`Angry`、`Sorrow` 形态键或 4 根眼睑骨，最后在 VRM 里绑定。

来源：
- https://studio.blender.org/training/facial-rigging/
- https://vrm.dev/en/univrm/blendshape/univrm_blendshape
- https://creator.cluster.mu/2024/09/11/shapekey/
- https://code27.com/blogs/news/blender-vrm-beginner-export-guide-bring-your-character-to-life
- https://irendering.net/facial-rigging-with-shape-keys-with-blender/
- https://create.roblox.com/docs/ja-jp/art/characters/facial-animation/creating-basic-heads

### 1.4 动漫脸的 Toon 阴影要靠“代理法线”，不是硬调 shader

- Toon 着色把光照量化成硬边色阶，法线的小波动会变成可见硬斑；脸颊、下颌容易出现不合理阴影。
- 生产里常用 **normal transfer / face proxy normals**：从一个简化球体或半圆柱代理把法线传给脸，让脸按光滑大形着色，而不是按真实拓扑的凹凸着色。
- 另一种做法是用 Geometry Nodes 根据剪影生成简化法线，再做 toon shading；轮廓线常用 inverted hull，颜色用基色乘 0.3–0.5，不要纯黑。
- MToon/VRM 的 toon 参数：shading shift 控制明暗交界位置，shading hardness 控制过渡硬度；动漫头像常用硬过渡。

**对大肥鱼：** 现在脸颊的深色楔形、下颌黑边，很可能不是“脸型”问题，而是脸皮法线 + VRoid 拓扑在 toon 下被放大。应先做 face normal transfer（球体代理），再判断脸型。轮廓线也不要纯黑，改用暗肤色/暗发色。

来源：
- https://blenderartists.org/t/flat-cartoon-comic-look-in-cycles-possible/627159
- https://3dxdev.com/assets/easy-custom-normals-clean-toon-anime-shading/
- https://studio.blender.org/blog/cartoon-character-shading-with-geometry-nodes/
- https://threedium.io/create/3d-models/avatars/anime
- https://docs.blender.org/manual/th/4.5/render/shader_nodes/shader/toon.html

### 1.5 头发：cap + 分层 cards + 碰撞体，不是一束束穿脸

- 实时游戏头发主流仍是 hair cards：用带 alpha 的发片模拟发束，4k–20k 三角形是常见范围；短发常用 hair cap + cards。
- 分层：底层最不透明、覆盖头皮；中层做体积；顶层做 flyaway。低预算时手工摆放比自动生成更稳。
- 每层都要在引擎里实时检查 see-through、gap、纹理重复；头发必须有 collider，否则会穿头/穿脸。
- VRM SpringBone 用 Root Bones + Stiffness/Gravity/Drag + Collider Groups；头发、裙摆、尾巴都适合，但必须给头和身体加碰撞体。

**对大肥鱼：** 现在鬓发穿脸，是因为头发 cards 没有和脸/头做碰撞，且脸侧没有体积把发束挡在外面。先补头/脸 collider，再检查发片层级；不要只调弹簧刚度。

来源：
- https://cgmasteracademy.com/blog/jeff-hindsbol-hansen.html
- https://dev.epicgames.com/community/learning/tutorials/Kp2e/unreal-engine-metahuman-hair-card-generator
- https://www.sidefx.com/tutorials/procedural-hair-cards-with-houdini-free-version-and-substance-designer-for-game-meshes/
- https://vrm.dev/en/univrm/springbone/univrm_secondary
- https://code27.jp/blogs/news/blender-vrm-beginner-export-guide-bring-your-character-to-life

### 1.6 完整角色管线：blockout → 高模 → retopo → UV → 绑定 → 动画 → 引擎

- 游戏角色常见 15 步：3 视图 → 原型 → 高模 → 低模拓扑 → UV → 法线烘焙 → 贴图 → 蒙皮 → 骨骼/顶点动画 → 引擎 shader → 实时物理 → 动画控制 → 角色控制器 → 特效/语音。
- 简化四段：原画 → 建模 → 动画 → 渲染。
- 拓扑必须先于绑定；UV 缝放隐蔽处，统一 texel density；绑定要测试极限姿势，权重归一化（Auto Normalize）。
- 关节至少 3 圈边，膝盖/肘部常见 8–12 圈；先摆极限姿势再定权重。

**对大肥鱼：** 当前是“先做脸皮，再补表情/侧脸”，顺序反了。v11 应按 blockout（头骨球）→ 侧面/3/4 轮廓 → 眼睑环 → retopo/UV → 绑定 → toon/法线 → 头发碰撞 的顺序重走。

来源：
- https://unity.com/kr/blog/games/advanced-tips-for-character-art-production-in-unity
- https://www.taichi-graphics.com/meshy/blog/3d-modeling-for-games
- https://www.vanas.ca/en/blog/how-video-game-characters-are-made-concept-art-to-3d-model
- https://blog.proudlionstudios.com/blog/the-3d-modeling-process-for-games-a-developers-guide
- https://cada-edu.com/guides/blender-weight-painting-how-to-skin-a-character-for-games
- https://pixune.com/blog/rigging-and-skinning-pipeline-for-characters/

### 1.7 服装：先模拟，再 retopo，再转移 UV

- Marvelous Designer 的典型流程：2D 版片 → 缝合 → 模拟 → 导出三角面/四边面 → 在 Maya/ZBrush 重拓扑 → 把原 UV/顶点位置 Transfer 回低模 → 加厚度 → 烘焙。
- 游戏服装可用 Quad Optimize / EveryWear 自动重拓扑和拷贝权重，但贴身服装通常直接蒙皮，不参与实时布料模拟。
- 多层裙摆可以用纹理表现层数，减少几何。

**对大肥鱼：** 圣诞装/女仆装如果后续要动，不要直接在 Blender 里手捏褶子；用 MD 模拟 → retopo → 转移 UV，能省大量时间。当前优先级低于脸和头发。

来源：
- https://support.marvelousdesigner.com/hc/en-us/articles/47358145573401--Tips-Tricks-Discover-Better-Workflow-with-Marvelous-Designer-and-Unreal-Engine
- https://www.marvelousdesigner.com/learn/userspotlight/post/246a6951f08142738951f20ce1c9c079
- https://s3.marvelousdesigner.com/newmdweb/magazine/Online-MD-2025_3rd_Edition.pdf

---

## 2. 对 v10d 的逐条诊断

| 现象 | 公开资料对应的根因 | 不该再做什么 | 应该做什么 |
|---|---|---|---|
| 30° 侧脸像面具 | 没有头骨球体/3/4 cheek loop，只有前脸壳 | 继续调 `y -= k*x²`、继续压脸皮 | 重建头 base，补颞骨、颧骨、下颌角、耳后连接 |
| 远侧眼白露条 | 眼片是平面卡片，没有随眼窝曲率；眼睑没有包住眼球 | 继续放大虹膜/缩小眼白 | 眼片按眼窝球面弯曲；眼睑进入脸皮网格 |
| 上眼皮是静态条 | 眼睑不在 Face 网格，没有 blink/surprised 形态键 | 再加一条皮肤片 | 眼睑环 + `Blink`/`Surprised`/`Angry` shape key 或眼睑骨 |
| 脸颊深色楔形 | toon 硬边放大了脸皮法线/拓扑 | 继续改贴图颜色 | 球体代理法线 transfer，再调 MToon |
| 鬓发穿脸 | 头发 cards 没有 collider，脸侧没有体积 | 只调 SpringBone stiffness | 加头/脸 collider，补脸侧体积，检查发片层级 |
| 额头中线暗线 | 可能是发丝或残留贴图，未定位 | 盲改 | 用隐藏层/材质分组逐项排除 |

---

## 3. 建议的 v11 制作顺序（按依赖关系，不按喜好）

### 阶段 A：头骨 base（1–2 天）
1. 用球体做头骨 proxy，标出正面、侧面、3/4 三条轮廓。
2. 先做侧面剪影：额头 → 鼻根 → 鼻尖 → 人中 → 上唇 → 下唇 → 下巴 → 下颌角 → 耳后。
3. 桥接正面颧骨/脸颊，保证 3/4 有 cheek loop；不要先抠眼睛。
4. 用 0°/30°/45°/90° 四个角度检查剪影；侧面不过，不进入下一步。

### 阶段 B：眼窝与眼睑（2–3 天）
1. 眼窝至少 3 圈环；上/下眼睑各 2 圈，沿眼睑边缘走。
2. 眼球用球体，虹膜/瞳孔贴合球面；眼片不要平面卡片。
3. 建 `Blink`、`Blink_L`、`Blink_R`、`Surprised`、`Angry`、`Sorrow` 形态键；每个键用顶点组限制在眼睑区域。
4. 在 VRM 里绑定标准表情；在引擎里用 UDP 驱动，拍 0°/±30° 的 blink/surprised/sad/angry 回归。

### 阶段 C：法线与 Toon（1 天）
1. 做脸皮 normal transfer：球体/半圆柱 proxy → Data Transfer → Custom Normals。
2. 再评估脸颊阴影和下颌黑边；很多“脸型问题”会消失。
3. 轮廓线改暗肤色/暗发色，不要纯黑；MToon shading shift/hardness 按参考调。

### 阶段 D：头发与碰撞（1–2 天）
1. 头发分 cap + 底层/中层/flyaway 三层。
2. 头和脸加 collider；先解决穿脸，再调弹簧。
3. 在 0°/±30° 检查发片 see-through、gap、穿模。

### 阶段 E：QA 门禁
- 角度：0°、±30°、±45°、90°。
- 表情：neutral、surprised、sad、angry、blink、speak（A/I/U/E/O）。
- 每项都拍引擎图；任何一项穿帮/面具边，不标 PASS。
- 通过后才做 24h 浸泡、安装包、生产替换。

---

## 4. 技能学习清单（按对项目的收益排序）

| 优先级 | 技能 | 学到什么程度算够用 | 练习产物 |
|---|---|---|---|
| P0 | 头部 blockout + 3/4 轮廓 | 能从球体做出正面/侧面/3/4 一致的头 | 一个光头 base，四角度剪影通过 |
| P0 | 面部拓扑（眼/嘴环） | 能独立布出眼窝 3 环、嘴 2–3 环 | 一张 face topology 截图 + 极限表情测试 |
| P0 | 眼睑绑定（shape key / 骨） | 能做出 blink、surprised、angry 三个表情 | VRM 表情在引擎里可切换 |
| P1 | 法线 transfer / toon | 能消除脸颊硬阴影和下颌黑边 | 同一模型 transfer 前后对比 |
| P1 | 头发 cards + collider | 能做出不穿脸的短发/鬓发 | 0°/±30° 头发回归图 |
| P1 | 权重绘制 | 关节极限姿势不塌、不糖纸 | 肘/膝/肩三个 pose 测试 |
| P2 | 服装 MD → retopo → UV | 能独立完成一件贴身衣服 | 女仆围裙/圣诞装一件 |
| P2 | 动画基础 | 能看懂 idle/说话/惊讶的节奏 | 3 段 5 秒动作 |

---

## 5. 关键来源（按主题）

**拓扑 / 头 / 侧脸**
- https://vsquad.art/blog/modeling-guide-to-achieving-good-face-topology
- https://80.lv/articles/make-3d-launch-from-dragon-ball-look-2d-in-blender/
- https://courses.cs.washington.edu/courses/cse458/19au/content/projects/project2/
- https://devcody.com/why-is-my-topology-so-bad-edge-flow-guide-for-3d-modeling-beginners-0020/
- https://cloud.tencent.com/developer/article/2786596

**眼睑 / 表情 / VRM**
- https://studio.blender.org/training/facial-rigging/
- https://vrm.dev/en/univrm/blendshape/univrm_blendshape
- https://creator.cluster.mu/2024/09/11/shapekey/
- https://code27.com/blogs/news/blender-vrm-beginner-export-guide-bring-your-character-to-life
- https://irendering.net/facial-rigging-with-shape-keys-with-blender/
- https://create.roblox.com/docs/ja-jp/art/characters/facial-animation/creating-basic-heads

**Toon / 法线**
- https://blenderartists.org/t/flat-cartoon-comic-look-in-cycles-possible/627159
- https://3dxdev.com/assets/easy-custom-normals-clean-toon-anime-shading/
- https://studio.blender.org/blog/cartoon-character-shading-with-geometry-nodes/
- https://threedium.io/create/3d-models/avatars/anime

**头发 / 弹簧**
- https://cgmasteracademy.com/blog/jeff-hindsbol-hansen.html
- https://dev.epicgames.com/community/learning/tutorials/Kp2e/unreal-engine-metahuman-hair-card-generator
- https://vrm.dev/en/univrm/springbone/univrm_secondary
- https://code27.jp/blogs/news/blender-vrm-beginner-export-guide-bring-your-character-to-life

**服装**
- https://support.marvelousdesigner.com/hc/en-us/articles/47358145573401--Tips-Tricks-Discover-Better-Workflow-with-Marvelous-Designer-and-Unreal-Engine
- https://www.marvelousdesigner.com/learn/userspotlight/post/246a6951f08142738951f20ce1c9c079
- https://s3.marvelousdesigner.com/newmdweb/magazine/Online-MD-2025_3rd_Edition.pdf

**管线 / 绑定**
- https://unity.com/kr/blog/games/advanced-tips-for-character-art-production-in-unity
- https://www.taichi-graphics.com/meshy/blog/3d-modeling-for-games
- https://www.vanas.ca/en/blog/how-video-game-characters-are-made-concept-art-to-3d-model
- https://cada-edu.com/guides/blender-weight-painting-how-to-skin-a-character-for-games
- https://pixune.com/blog/rigging-and-skinning-pipeline-for-characters/

---

## 6. 不确定点（不装懂）

- 公开资料不能替代对当前 VRM 网格的逐顶点检查；“侧脸扁平”到底缺的是颧骨、下颌角还是耳后，需要打开网格看截面才能定。
- 额头中线暗线还没定位，可能是发丝、贴图接缝或材质层，不能凭图断定。
- VRM 1.0 的 expression override / 执行顺序在不同引擎实现里可能不同；本项目的 cooked WGM 是否完整保留 morph target delta，仍需一次运行时验证。
- 头发卡片的最优数量取决于镜头距离和 LOD；4k–20k 是公开资料的常见范围，不是本项目的硬指标。

---

## 7. 一句话结论

**先把头做成一个真正的球体，再把眼睑做进脸皮，再用代理法线救 toon 阴影；继续在 v10d 的前脸壳上加贴片和 warp，只会得到更精致的面具。**
