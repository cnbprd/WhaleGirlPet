# 写实人物方向 · 第一次底模验证

日期：2026-12-09　工具：Blender 4.5 + MPFB 2.x（本机已装）+ MakeHuman CC0 系统资产包（267 MB）

## 一、这次到底做了什么

不是把 B1 的脸“调真实”——VRoid 的拓扑是二次元比例，纹理再怎么改也到不了真人。这次是验证**换底模**这条路能不能走通：

1. 用 MPFB 在 Blender 里生成写实女性底模：亚洲、青年、低肌肉、低体脂，身高 1.43 m（可按需缩放）。
2. 套用 CC0 皮肤 `young_asian_female`（MakeSkin 分层材质，含面部、嘴唇、眼睑、耳朵等 7 个材质槽）。
3. 装上高模眼球、眉毛 004、睫毛 01、长发 `long01`，发色用节点乘法压成深海军蓝。
4. Cycles 64 采样，85 mm 镜头，三点布光，出正面与 3/4 两张。

结果：一张能看出是“真人比例亚洲女性”的头，五官位置、鼻梁、唇形、下颌都是写实结构，不再是二次元的大眼小鼻。

## 二、必须说清的差距

| 项 | 现状 | 要到“能当桌宠”还缺 |
|---|---|---|
| 头发 | 整块低模发壳，发际线是折线，像头盔 | 发片/发束分层，或 groom 曲线；后脑要补体积 |
| 皮肤 | 偏白、偏平，毛孔细节在中景看不出来 | 引擎侧 PBR + 次表面散射；贴图烘焙到 2K |
| 眼睛 | 眼球与睫毛已装，虹膜偏棕 | 换蓝色虹膜、加高光反射层 |
| 表情 | MPFB 自带 9 个 shape key，未接引擎 | 需要 FACS/ARKit 52 组，或至少 12 组常用表情 |
| 骨骼 | 无（只有 base mesh 的 joint 顶点组） | MPFB standard rig → 映射到引擎 humanoid 命名 |
| 衣服 | 无 | 女仆装要按新体型重蒙皮，旧 Mixamo 权重不能直接用 |
| 耳鳍/鲸尾 | 无 | 按新头围/臀围重新拟合 |
| 引擎着色 | 只有 half-Lambert 漫反射 | 加 PBR 分支：GGX 高光、SSS 近似、法线贴图 |

## 二·补：v2 → v9 这一轮改了什么

第一次渲染有两个硬伤：皮肤过曝发白、头发是一块带折痕的壳。逐项修：

1. **虹膜改蓝**：原材质是 `brown.mhmat`，直接在 Principled 前插 HueSat（饱和 0.15）+ MULTIPLY(0.30,0.50,0.95, 0.80)，棕瞳变冷蓝灰，眼白没有被染脏。
2. **嘴唇加血色**：`Human.lips` 前乘 (0.86,0.42,0.42)，Fac 0.45。
3. **肤色去白**：`Human.body` 前乘 (0.90,0.76,0.69)，Fac 0.50，并开 Subsurface Weight 0.12、半径 (1.0,0.35,0.18)。
4. **头发去折带**：`long01` 全部 smooth + Subsurf（视口 1 / 渲染 2），粗糙度从默认拉到 0.58，再乘 (0.42,0.44,0.58) 压成深蓝黑。
5. **灯光收敛**：key 32→26 W、fill 10→8 W、rim 28→4 W。原来 28 W 边缘光在发丝轮廓上打出一条白边，像描边贴纸。

一个必须记下来的坑：**MPFB 的人体网格带形态键，`obj.data.vertices` 读到的是未求值网格**。按它算头顶得到 1.666 m，实际求值后是 1.429 m，差值 0.24 m——直接导致前两次渲染把人头框到画面外。取景必须走 `evaluated_depsgraph_get()` + `to_mesh()`。

结果：`head_v9_front / q34 / bust`，900×1100，Cycles 96 采样，工程 `realistic_head_v9.blend`。



- 只做“写实头像 + 引擎 PBR 皮肤”：**3–5 天**，能到“近距离像真人”，中景仍有塑料感。
- 做到“能替换桌宠”的全身：**2–3 周**，含绑定、表情、女仆装重蒙皮、耳鳍鲸尾重做、动画回归。
- 期间 B1 不能动，否则两头空。

## 四、许可

- MPFB 插件与 MakeHuman 系统资产包均为 CC0，可商用、可修改、可再分发，比 VRoid 样例资产干净。
- 生成的网格与贴图可自由使用；建议在关于页保留一句 “Base mesh generated with MPFB / MakeHuman CC0 assets”。

## 五、文件

- 正面：`F:\WhaleGirlPet\build\realistic\head_v9_front.png`
- 3/4：`F:\WhaleGirlPet\build\realistic\head_v9_q34.png`
- 半身：`F:\WhaleGirlPet\build\realistic\head_v9_bust.png`
- 工程：`F:\WhaleGirlPet\build\realistic\realistic_head_v9.blend`
- 对照板：`F:\WhaleGirlPet\docs\whale-realistic-vs-b1-20261209.png`
- 生成脚本：`F:\WhaleGirlPet\build\realistic\render_v9.py`（头发/皮肤/灯光/取景一体）

## 六、我的建议

**双形态并行**：B1 女仆继续当默认形态，写实版作为第二形态在后台推进。引擎已经有双形态切换脚手架（协议 + 双模型），不需要再改架构；等写实版过了“绑定 + 表情 + 衣服”三关，再决定要不要把它扶正。
