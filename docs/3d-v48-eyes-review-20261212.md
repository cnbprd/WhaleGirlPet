# v48 眼部重建评审（2026-12-12）

## 结论

**接口成立，外观仍不成立。**

v48 把「贴纸眼」真正升级成了「眼球 + 眼睑」：加了 2 个半球眼球，把 16 张浮空眼睛卡片全部重投影贴到球面上，新增 4 条上下眼睑 ribbon（3 圈环 × 32 段 + Solidify），并建出 4 个表情形态键（`Blink` / `Surprised` / `Sad` / `Angry`）。

**这是 v33→v47 一路卡住的"眼睑必须进网格"那一步，第一次真的做通了**：
- 上下眼睑真的能合拢闭眼（`blink` 帧可见）
- 上眼睑真能上抬睁大（`surprised` 帧可见）
- 眉形真的会皱起（`angry` 内端下垂）

但正面 neutral 仍然是"死鱼眼"：白眼球占满、虹膜读不出来、眼睑像肤色胶条。**不能替换 v45，不能 cook，不能进引擎。**

## 做了什么

- 新增 `build/body/build_adult_v48_eyes.py`：从 `adult_head_v3.blend` 出发。
- 眼球：2 个 24×12 球体，半径 `(AX,AY,AZ)=(0.0160,0.0060,0.0085)` m，球心在卡片原点。前表面正好落在原卡片平面（y=-0.0133），不破坏 2D 识别锚点。
- 卡片重投影：16 张 `V47_EyeCard_*` 按"到球面归一化 + 分层前偏"逐顶点贴到球壳，`layer` 偏移量写在 `LAYER_OFF`（Hi 最高 0.0014，睫毛 0.0020）。
- 眼睑：`make_lid(side, upper)` 生成 3 行 × 33 段的椭圆 ribbon，行定义 `rowdef` 给前后权重，Solidify 1.5 mm，父级 `AdultHeadRoot`。
- 形态键：每个眼睑对象 5 键（Basis/Blink/Surprised/Sad/Angry）；眉线对象 2 键（Sad/Angry）。全部通过 Blender 4.5 的 `key_block.data[i].co` 写顶点。
- 渲染矩阵：0/±30/±45/±90 七个 Yaw × neutral，再加 0° 下四个表情 + 两张 close-up。

## 实测结果

### 成立的部分（可验收）

1. **Blink 能闭眼**：`v48_yaw0_blink.png` 上下眼睑合拢，露出睫毛线，眼睛真的"闭上"了。旧版本（v33/v47）的 blink 只是"皮肤条"，没有这个效果。
2. **Surprised 眼睁大**：`v48_yaw0_surprised.png` 上眼睑明显上抬、下眼睑下压，眼形变圆。
3. **Angry 内眉下压**：`v48_yaw0_angry.png` 眉线内端下沉、外端上挑，读得出"皱眉"。
4. **Sad 内眉上挑**：`v48_yaw0_sad.png` 内端上挑、眼形下压，读得出"委屈"。
5. **Y90 侧视不再穿帮**：`v48_yaw90_neutral.png` 侧视时球体 + 眼睑带 + 睫毛线连续，不再是 v33 的"乒乓球外凸"。
6. **Blender 4.5 shape key API 通了**：`mesh.shape_keys` 在 4.5 是不可迭代的 `Key` 对象，`key_block.data[i].co` 写顶点可用。已在脚本里用 `ALL_KEYS` 注册表绕过（`mesh.shape_keys` 直接 `for k in sk` 会报 `TypeError: 'Key' object is not iterable`）。这条坑记进 `docs/3d-character-production-learning-20261207.md` 的 §6 不确定点里。

### 不成立的部分（不能发布）

1. **虹膜读不出**：正面 neutral 里虹膜太小、白眼球太大，没有 2D 立绘的"大眼 + 浅色瞳"。旧 v33 的 `IRIS_K=1.42` 在本轮没沿用，`AX/AZ` 比例直接决定虹膜占位。
2. **眼睑是"肤色胶条"**：`V48_LidSkin` 用的是和脸同色 Principled `(0.62,0.45,0.40)`，没有暗色眼线、没有上唇红、没有下唇红。正面看就像两块肉皮盖住眼睛。
3. **没有睫毛材质**：`V47_EyeCard_Lash_*` 还是 v47 的深色 card，没有和虹膜/巩膜对齐的渐变、没有发丝 alpha。
4. **眼球球体在 3/4 视角有"乒乓球外凸"**：`v48_yaw45_neutral` 里球体侧视外沿明显凸出脸颊轮廓。`AY=0.0060` 的球体深度对脸颊来说是外凸的。
5. **没有 UV/贴图**：眼球、眼睑、虹膜全是纯色 Principled，没有烘出可携带的贴图，cook 到 `.wgm` 会全黑（v20 已经踩过的坑）。
6. **没有骨架合并**：眼球、眼睑、眉都是 BONE parent 到 `Head`，但没有进 64 关节完整骨架，也没做 spring 链。
7. **Sad 下眼睑没参与**：`keyrows["Sad"]` 只在 `upper` 给了 `0.28*AZ`，下眼睑 z 位移是 0，委屈感不够"从下往上"。

## 关键新发现

1. **Blender 4.5 shape key 顶点 API 变了**：`key_block.data[i].co` 仍可写，但 `mesh.shape_keys` 本身是 `bpy.types.Key`（单个），不是可迭代的集合。旧脚本里 `[k for k in sk if ...]` 这种写法在 4.5 直接 `TypeError`。修法：在 `shape_key_add` 时把返回的 key block 存进全局 `ALL_KEYS`，渲染/表情切换用这个注册表，不重新枚举 `mesh.shape_keys`。
2. **"眼睑进网格"这条路终于验证可行**：v47 之前的所有版本（v33 humanforge / v46 blockout / v47 grafting）眼睑都是"贴片/皮肤条"，所以 `blink` / `surprised` 从来做不出"眼闭上"的效果。v48 第一次用真正的 3 行 × 32 段 ribbon + Solidify + 形态键把这件事做通了。**接口关过了，这是这轮真正的产出。**
3. **"眼球是球体"在 3/4 视角会外凸**：旧 v47 评审说"乒乓球外凸不是球太大，是整个球轮廓露出来"。v48 的 `AX/AZ` 沿脸颊曲线放，正面 OK，但 45° 侧视球体外沿还是会凸出。要彻底修掉得把眼球改成"沿脸颊截面裁剪的半壳"，而不是完整球体。

## 决策

- **v48 眼部：技术验证通过（4 键可驱动 + Y90 不穿帮），视觉验收不通过（虹膜/眼睑/睫毛/球体外凸）。**
- 不替换 v45、不 cook、不进引擎、不发 Release。
- 不在 v48 上继续磨服装/头发。

## 下一步（按依赖排）

1. **虹膜放大 + 浅色瞳**（0.5 天）：把 `LAYER_OFF` 里 Iris/Pupil 的分层前偏加大，或者直接把 `AX` 拉大让虹膜占 60% 眼宽；瞳色换成 2D 的浅色（参考 `assets/_matting/sheet-v2.png` 正面瞳色）。
2. **眼睑材质分层**（1 天）：`V48_LidSkin` 改成 3 段——上睑暗色眼线、下睑浅唇色、内眼角深红；用顶点色或按 `rowdef` 行号给不同材质。
3. **睫毛 alpha + 发丝**（1 天）：`V47_EyeCard_Lash_*` 从深色 card 改成 alpha 发片，贴图从 2D 立绘拆。
4. **眼球改半壳**（1 天）：完整球体换成"沿脸颊截面裁剪的半壳"，消除 45° 外凸。
5. **UV + 贴图 + 骨架合并**（2–4 天）：把 v48 的 6 件新对象（2 球 + 4 眼睑）烘出 512×256 贴图，进 64 关节完整骨架，再 cook 冒烟。
6. **Sad 下眼睑参与**（0.2 天）：`keyrows["Sad"]` 给下眼睑 `+0.15*AZ`。

## 产物

- `build/body/build_adult_v48_eyes.py`
- `build/body/adult_head_v48_eyes.blend`（14.5 MB）
- `docs/adult-v48-eyes-20261212/v48_yaw0_neutral.png` / `_close.png`
- `docs/adult-v48-eyes-20261212/v48_yaw{0,30,-30,45,-45,90,-90}_neutral.png`
- `docs/adult-v48-eyes-20261212/v48_yaw0_{blink,surprised,sad,angry}.png`
- `docs/adult-v48-eyes-20261212/v48_yaw30_blink.png` / `v48_yaw-30_sad.png`

## 与 2D 立绘对照

`docs/3d-vs-2d-gap-20261211.png` 是 12-11 的差距板；v48 这一轮把"眼睑能不能闭上"从 2 分提到 7 分，"虹膜可读"还在 3 分，"整体像立绘"整体 5/10。下一轮按上面 §下一步 走，先把虹膜和眼睑材质修对，再做半壳和 UV。
