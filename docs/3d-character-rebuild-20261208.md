# 3D 人物面部重建：学习、审计与 v34 路线

日期：2026-12-08（UTC+8）
项目：`F:\WhaleGirlPet`
范围：把“大肥鱼/鲸鱼娘”的 3D 人物脸做好，优先解决眼睑、苹果肌、脸型；不涉及启动动画与安装包。

## 0. 一句话结论

**当前脸的问题不是“参数没调够”，而是结构缺层。** 现有 VRoid/旧 HumanForge 脸都没有一层真正挡在眼球前面的上眼睑；睫毛贴图 `_08` 又是全透明；眉毛、嘴唇主要靠贴图，MToon 材质在引擎里没有按预期显示。继续在旧脸上修眼睑/苹果肌是无效功，必须做“整头 + 眼睑遮罩 + 睫毛/眉毛/嘴唇几何 + 材质”的 v34 重建。

## 1. 这轮联网学习到的硬规则

### 1.1 眼睑：必须是“有厚度的连续环”，而且动画需要 3–4 圈

- 眼睑要以眼球为参考建模，否则会穿模或闭不紧；上、下睑缘各是一条曲线，还要有一圈向内的厚度边，让眼睑能接光。
- 内、外眼角要用真实多边形收口，不能只靠贴图/凹凸；否则眼球装不进眼洞，或眼角像“脏东西”。
- 上睑要有独立的褶皱区；没有它，眯眼、抬眉、惊讶都会显得平。
- 动画用途建议眼眶周围 3–4 圈环线；低模至少 2 圈，但表情范围会受限。
- 眼部环线不要做成绝对正圆；从外眼角拉一条线出去，帮助建立上睑体积。

来源：
- Thunder Cloud Studio, *3D Face Modeling: A Guide to face topology*：<https://thundercloud-studio.com/article/guide-to-3d-face-modeling-topology/>
- VSQUAD, *Face Topology Guide*：<https://vsquad.art/blog/articles/modeling-guide-to-achieving-good-face-topology/>
- Blender Wiki, *Modeling the head*：<https://archive.blender.org/wiki/2015/index.php/BSoD/Introduction_to_Character_Animation/Modeling_the_head>
- Autodesk Softimage, *Modeling the Head*：<https://download.autodesk.com/global/docs/softimage2014/en_us/files/face_modeling_ModelingtheHead.htm>

### 1.2 动漫脸不是“不要拓扑”，而是“比例变了、变形规则没变”

- 大眼需要更密的眼眶环线；鼻子可以简化，但仍要保留鼻唇沟/鼻翼结构；风格化改变的是比例，不是变形规则。
- 眼睛周围至少两圈：一圈沿睑缘，一圈提供体积与闭合；上睑要有独立褶皱环。
- 眼睑厚度、泪阜、上下睑缘的转折，都是“可信度”来源；这些不是贴图能替代的。

来源：
- VSQUAD（同上）
- Thunder Cloud Studio（同上）
- *3D Modeling Stylized Characters*, SMI 2020：<https://smi2020.sciencesconf.org/data/heymann2020.pdf>
- CoderNunk, *Complete 3D Character Guide*：<https://codernunk.com/tutorials/complete-3d-character-guide/>

### 1.3 苹果肌不是“把脸颊往外推”，而是颧骨—颧小肌—颊唇沟的连续体积

- 面部肌肉是表达工具；微笑时颧大肌/颧小肌/笑肌把嘴角拉回，形成颊唇沟；把这条沟和颧部体积做出来，脸才有“活人感”。
- 风格化角色的沟要软、不要 sharp；苹果肌是“体积 + 过渡”，不是单独一块球。
- 鼻子从鼻根到鼻尖要有连续坡度；鼻翼要有垂直的转折面；鼻梁正面要有一块平的“面”，不是一条圆管。

来源：
- SMI 2020（同上）
- Autodesk Softimage（同上）

### 1.4 VRM/VRoid 的表情系统：124 个 morph，但“惊讶”是混合的

- VRoid 的 `Face` 自带 124 个 morph，常用：`eyeBlinkLeft/Right`、`eyeWideLeft/Right`、`eyeSquintLeft/Right`、`cheekSquintLeft/Right`、`Fcl_EYE_Close`、`Fcl_EYE_Joy`、`Fcl_ALL_Surprised`。
- `Surprised` 同时做两件事：上睑上抬 + 虹膜缩小；如果要单独控制，需要按虹膜子材质拆 delta。
- `cheekSquint` 可用 `Fcl_EYE_Joy` 约 25% 近似；`eyeBlink` 用 `Fcl_EYE_Close`，有些角色 80% 比 100% 更自然。
- VRM 标准表情包含 Emotion / LipSync / Blink / LookAt；引擎需要把现有 `setFace` 名称映射到这些 target，而不是只认旧 morph 名。

来源：
- Ordinary Animator, *Generating iFacialMocap Blend Shapes for VRoid*：<https://ordinaryanimator.com/blog/generating-ifacialmocap-blend-shapes-in-unity-for-vroid-characters>
- VRoid Help, *表情がおかしい*：<https://vroid.pixiv.help/hc/ja/articles/42691016551449>
- QuickMagic, *Face Tracking for MMD and VRoid*：<https://www.quickmagic.ai/Learning/getting-started/Face-Tracking-for-MMD-and-VRoid-Bring-Your-Avatar-to-Life-Guide>

### 1.5 富江/2D 参考的脸型要点

- 标准鹅蛋脸，轮廓顺滑，颧、腮不外凸；中下庭稍短，下巴圆润偏幼态，不是锥子脸。
- 眼型细长、上扬吊梢/猫眼，下三白，内眼角尖且向内下勾，轻微遮瞳；左眼角下泪痣。
- 鼻梁窄细、小翘鼻；唇形丰润、微笑唇；黑长直齐刘海。
- 关键不是“尖下巴”，而是“轮廓干净 + 眼睛冷 + 面中短”。

来源：
- 凤凰网/网易富江选角分析：<http://ishare.ifeng.com/c/s/7omWBLRZcWz>、<https://m.163.com/dy/article_cambrian/ELGCJUKQ0518BUB4.html>
- 今日头条富江脸型分析：<http://m.toutiao.com/group/7096473903694316040/>
- Tomie 角色资料：<http://www.shturl.cc/198c38e53841a9acd6bc8d90bab05b46>

> 注：本项目的 2D 鲸鱼娘立绘本身就是“富江系”比例：冷白皮、细长上挑眼、小鼻小嘴、鹅蛋脸、大眼占脸比例高。3D 应该对齐这张 2D 图，而不是对齐旧 HumanForge 的写实头。

## 2. 现状审计（实测）

### 2.1 当前生产模型 `whale_girl.vrm`

- body prim 0：16,062 verts / 26,756 tris；52 个 morph targets。
- 眼带 y 1.53–1.59 处头宽：0.1518。
- 单眼眼白宽：0.01868，只占头宽 12.3%。
- 双眼中心 `x=±0.02752`，内眼距 0.0363 ≈ 1.94 个眼宽。
- 睑片 `lid` 中心 `z=-0.01058`，眼白中心 `z=-0.0140`，眼白前表面 `z=-0.0245`；睑片在眼球后 7–8 mm，实际被眼白挡住。
- 结论：眼睛明显偏小、偏开；不是“表情不够”，是比例和遮挡层都不对。

### 2.2 v30/v31 候选为什么不能继续修

- v30 `Face` 是 root node，无父级变换；12 个 primitive 的 z 深度不在同一头部坐标：
  - Face skin `z=-0.282..0.0096`
  - Iris `z=-0.512..-0.5016`
  - Eyelash `z=-1.015..-0.989`
- v30 body 仍保留旧头：`BodyHead_FaceSkin` 4,947 verts / 8,096 tris，y 1.459–1.682；body 主皮肤只到 y 1.474。
- 所以 v30/v31 是“旧头 + 错位脸片”的叠加，不是换头；在它上面修眼睑/苹果肌，修在了不可见或错位的几何上。
- 回归图：`face_candidate_v30_20261207\regression_v30.png`、`face_candidate_v31_20261207\neutral_0.png`。

### 2.3 v32/v33 换头探针：路线成立，但视觉不过

- v32：把 v30 旧头收缩隐藏，导入 VRoid 完整 `Face` + 头/颈皮肤，拟合 `Scale(0.70,0.95,0.95)`；脸本身明显改善，但头偏窄、头发 cap 未拟合、颈 seam。
- v33：把宽度改为 `0.87`（头宽约 0.19），高度 0.95；新增：
  - 旧头在所有 53 个 shape key 中收缩；
  - VRoid Face 4,709 verts / 124 morphs + 头/颈皮肤 635–1,519 verts；
  - 刚性绑定到 `mixamorig:Head`；
  - 导出 VRM 43.3 MB，cook 成 WGM：73,244 tris / 66 joints / 1,148 morph targets；
  - 引擎 headless 加载：`gl_error=0x0`，`Model loaded`，`8 meshes`。
- 但引擎全身图暴露：脸是白面具、头发/衣服材质不对；Blender 近景暴露：没有眼睑遮罩、没有睫毛、没有深色眉毛/嘴唇体积。

### 2.4 决定性发现：贴图本身缺东西

从 v33 VRM 导出的面部贴图 alpha 实测：

| 贴图 | 用途 | Alpha 0 占比 | 结论 |
|---|---|---:|---|
| `_04.png` | 脸皮肤 | 0.0% | 只有肤色/耳朵/嘴线，没有眼睑/睫毛/腮红 |
| `_08.png` | 睫毛 | **100.0%** | **整张全透明，等于没有睫毛** |
| `_07.png` | 眉毛 | 96.1% | 只有很淡的眉形，且 MToon 色未进引擎 |
| `_09.png` | 眼线 | 85.9% | 有形状，但很薄 |
| `_01_001.png` | 嘴 | 0.0% | 有红色嘴形，但嘴部几何很小，读不出唇体积 |
| `_02.png` | 虹膜 | 83.2% | 有虹膜形状 |

**这解释了三件事：**
1. 为什么“没有眼皮”：VRoid 的眼睑是皮肤环，不是挡在眼球前的 flap；眼球是独立卡片，皮肤环挡不住它。
2. 为什么“睫毛没有”：`_08` 全透明，贴图层面就是空的。
3. 为什么“眉毛/嘴唇不显”：形状靠贴图，材质又是 MToon group；只改 Principled base color 不会影响最终 `MToon1Output`，所以之前调色等于没调。

## 3. v34 的正确做法

### 3.1 不再做的事

- 不再在 v30/v31 旧头上局部雕眼睑/苹果肌。
- 不再用“把睑片往后/往前挪几毫米”冒充眼睑。
- 不再用 Workbench 黑块判断眼睫毛；必须 Eevee/引擎实拍。
- 不再用 2D 贴片/脸卡冒充 3D 人物。

### 3.2 必做的五层

1. **整头基底**：VRoid 完整头（Face + 头/颈皮肤）作为脸/眼睑/表情基底；保留当前身体、女仆装、鲸鱼尾、蓝发资产。
2. **真正的上下眼睑遮罩**：
   - 每只眼做上、下两片有厚度的 skin flap，位于眼球前 `y≈-0.166..-0.185`（当前眼球前表面 `y=-0.163`）。
   - 上睑缘在瞳孔上方约 30–35% 处，形成半睁/吊梢；外眼角上挑，内眼角尖。
   - 至少 2 圈环线：睑缘一圈、体积一圈；动画再加 1–2 圈。
   - 眼睑 flap 与脸皮肤同材质/同权重，绑定 `mixamorig:Head`；blink 用单独 shape key 或骨骼。
3. **睫毛几何**：`_08` 全透明，不能再依赖贴图；每只眼做 3–5 片黑色睫毛 card，沿上睑缘排布，外眼角加长；下睫毛 1–2 片。
4. **眉毛/嘴唇/腮红/鼻影**：
   - 眉毛用几何或高对比贴图（深灰黑），不要依赖 `_07` 的淡灰。
   - 嘴唇做真实唇体积/唇线，颜色用深玫瑰；嘴角微微上翘。
   - 苹果肌用颧部体积 +  soft blush；鼻影用低透明度三角/椭圆 decal，不要画成一条线。
5. **头发与颈部**：
   - 头发 cap 按新头围重新拟合；`HairUnder` 不能是白色 underlayer；`HairTex` 的 alpha/颜色要在引擎里验证。
   - 颈 seam 用脖子延长 + 领口/颈饰遮住；不能露出锯齿边。

### 3.3 验收门槛

| 门槛 | 通过标准 |
|---|---|
| 正面 | 眼白占头宽 ≥ 18%；双眼内距 ≤ 1.6 眼宽；上睑遮住虹膜上缘 25–35% |
| 侧面 45°/90° | 上睑有厚度、鼻梁有投影、下巴不前突；无眼白穿出、无睑片悬空 |
| 表情 | blink 闭紧、surprise 上睑上抬 + 虹膜不缩、smile 有颊唇沟 |
| 引擎 | 头部近景可读；无白面具/透明发/黑块睫毛；gl_error=0；30s idle 无异常 |
| 资产 | 三角面 ≤ 90k；morph ≤ 125（当前 1,148 是 VRM 导入按 primitive 重复计数，需在 cook 层去重）；包体增量 ≤ 8 MB |

> 1,148 这个数不是“真的有 1,148 个表情”，而是 VRM 多 primitive 的 target 重复计数；但引擎已经能加载，说明上限不是当前第一瓶颈。真正要管的是“每层 morph 是否映射到 `setFace`”。

## 4. 路线判断

- **推荐**：VRoid 整头移植 + 富江化雕刻 + 眼睑/睫毛/嘴唇几何 + 材质统一；这是当前资产条件下成本最低、成功率最高的路线。
- **备选**：从零建 quad 头；成本高、周期长，只在 VRoid 许可证不允许发行时启用。
- **不推荐**：继续在旧 HumanForge 头上修；结构根因不解决，修得越细越像“老头戴面具”。

## 5. 未决问题

1. VRoid 基础模型的许可证/再分发权限未核实；当前只能作为本地探针，不能直接进发行包。
2. 头身比：2D 立绘约 5 头身，当前 3D 身体约 7.5 头身；是“放大头”还是“换 Q 版身体”未拍板。
3. 最终发型/服装：继续蓝发女仆装，还是富江黑长直 + 白裙；未定。
4. 表情优先级：眨眼/惊讶/开心/说话口型，哪些必须进 v34 首个包；未定。

## 6. 评分

- 学习与审计：**8/10**（根因挖到贴图 alpha 和材质层，结论可复现）。
- v33 视觉结果：**4/10**（低于 7，不能作为交付；只是结构探针）。
- 引擎加载：**7/10**（73,244 tris / 1,148 targets / gl_error=0 通过，但头部近景与材质未验收）。
- 综合：**6.5/10**（方向对，脸还没做好；下一步必须做 v34 五层，而不是继续调参）。

## 7. 证据文件

- v33 探针：`build\character-finish\v33_head_probe_20261208\`
  - `v33_probe_0/30/45/90.png`：换头几何探针
  - `v33_tint_0/45/90.png`：保留贴图的材质探针（仍缺眼睑/睫毛/发丝）
  - `v33_head_probe.blend`：可继续编辑
  - `whale_girl_v33_head.vrm` / `.wgm`：引擎加载候选
  - `engine_shot.png`、`engine_head.png`：引擎全身/头部截图
- 测量脚本：
  - `build\character-finish\measure_head.py`
  - `build\character-finish\measure_vroid_head.py`
  - `build\character-finish\measure_v33_eyes.py`
  - `build\character-finish\inspect_v33_vrm.py`
- 旧路线对照：
  - `face_candidate_v30_20261207\regression_v30.png`
  - `face_candidate_v31_20261207\neutral_0.png`
  - `docs\character-finish\2026-12-06-face-eyelid-cheek-probe.md`
