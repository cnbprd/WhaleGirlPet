# 3D 大肥鱼 · v56/v57 手臂垂落尝试与回退判定（2026-12-12）

> 承接 `3d-v55-engine-visibility-20261212.md`。v55 是"能跑、可读"的引擎资产（66 关节 / 36 morph / 自动眨眼 / 藏青裙 / 深蓝发）。本轮尝试把引擎可见帧里的 T-pose 手臂改成自然垂臂，v56、v57 两条路都试过，**都失败**——判定为回退，引擎资产维持 **v55**。

## 目标与根因

可见帧里手臂平举，因为：
- Mixamo 骨架的 **rest = T-pose**（`probe_v55_arms.py` 实测：上臂 `horiz_fromZ≈138°`，距垂直还差 42°，手到 x=±0.49）。
- 引擎 `self-animator` 把 idle **锚定在 rest 姿态**做程序化采样；rest 是 T-pose，idle 就是 T-pose。

## 两条路都试了，都救不了

| 版本 | 做法 | 结果 |
|---|---|---|
| v56 | 改 **rest 骨**（edit_bones）把整条手臂链刚性旋到 175° | rest 变了但 pose==rest 时**网格不变形**；导出 GLB 的 mesh 仍是 T 布局，引擎 inverseBind 一算又回 T-pose。失败 |
| v57 | 保持 rest=T，用 **pose bone** 旋转上臂 + `export_apply=True` 把垂臂**烘焙进 mesh** | 引擎从 rest 重新蒙皮，手臂**照旧 T-pose**；且 `export_apply` 对"蒙皮+shape key"网格**丢掉了 32 个 morph**（cook：v55=36 morph → v57=4 morph），自动眨眼/表情全没。**明确回退** |

**关键结论**：一个"把 idle 锚定到 rest"的程序化动画器，**既不能被改 rest 救（网格不跟），也不能被烤 mesh 救（引擎会从 rest 重蒙）**。要真·垂臂，得换机制（见下）。

## 判定

- **引擎可交付资产 = v55**（`adult_v55_full.wgm`：72584 tris / 66 joints / 36 morph / 藏青裙+深蓝发+浅色瞳 / 自动眨眼 / ~30fps）。
- v56/v57 的 `.glb/.wgm` 保留在 `build/body/` 作记录，**不进交付**。

## 真要垂臂，三条可行路径（未做，需你选）

1. **给 idle clip 写关键帧**：把 rest 的 T-pose 在 idle 动画里旋成垂臂（需要一条真实 idle 动画轨道，而不是程序化 self-animator）。成本中，且要和 walk 协调。
2. **给上臂加 SpringBone/静态偏置**：引擎侧对 Arm 骨做恒定旋转偏置（相当于给程序化 idle 加一个固定姿态层）。成本中，改引擎/资产。
3. **接受 T-pose**：A 路线（写实收尾）本来就只到"能跑"，手臂姿态属外观打磨；维持 v55。

## 产物

- `build/body/build_adult_v56.py` / `adult_v56_full.{glb,wgm}`（rest-bone 尝试）
- `build/body/build_adult_v57.py` / `adult_v57_full.{glb,wgm}`（pose-bake 尝试，morph 回退）
- `probe_v55_arms.log`（rest 几何）
