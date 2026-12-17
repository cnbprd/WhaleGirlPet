# 3D 大肥鱼 · v55 引擎可见性修正 + 桌面宠落地记录（2026-12-12）

> 承接 `3d-v54-rig-engine-20261212.md`。v54 打通了 66 关节自驱动（能跑），但**可见帧**暴露"引擎里全黑/全白"：程序化头发渐变被 glTF 拍平成白色、近黑裙糊成一团、眼睛发白。v55 把引擎读得到的材质全部修正，重导 + 重 cook + 重截可见帧验证。

## 根因（dump GLB 坐实）

glTF/GLB 每个材质**只带单一 `baseColorFactor`，不携带节点网络**。Blender 侧的：
- `V53_HairGradient`（ColorRamp 发根蓝→发梢青）导出后变成 **(1,1,1,1) 白**；
- `AdultMaidSkirt` baseColor=(0.01,0.012,0.022) 近黑，引擎 `albedo=uBaseColor×vColor`、无 Emission → 糊成黑团；
- 眼睛/睫毛/眼线/眉/嘴/蓝宝石在导出的 `.001` 副本 datablock 上仍是白。
v49/v51 上手的颜色落在"未引用"的 datablock 上，被引擎实际引用的是白色副本。

## v55 改了什么（32 个材质 datablock，全部 unlink Base Color 节点 + 写死纯色）

| 材质 | 前 | 后 |
|---|---|---|
| AdultMaidSkirt | (0.01,0.012,0.022) 近黑 | **(0.13,0.17,0.30) 可辨识藏青** |
| V53_HairGradient | 导出变白 | **(0.03,0.10,0.24) 实心深蓝** |
| AdultMaidBodice | (0.012,0.012,0.016) | (0.06,0.07,0.12) 深蓝 |
| V47_M_Accent_Iris | — | (0.16,0.44,0.56) 浅青虹膜 |
| V47_M_Blue（蓝宝石） | (0.8,0.8,0.8) 灰 | (0.18,0.42,0.72) 蓝 |
| V47_M_MouthLine | (0.8,0.8,0.8) | (0.35,0.10,0.10) 红 |
| 睫毛/眼线/下睑/眉 | 白 | 深色 |

dump 新 GLB 确认 7 项关键色已全部烤进 baseColorFactor。

## 引擎运行（已验证）

- `whale3d-cook.exe` → `adult_v55_full.wgm`：**72584 tris / 66 joints / 36 morph**，`self animator ready: 66 joints, clips=idle/walk`
- 主 `whale3d.exe` 可见窗口跑 `adult_v55_full.wgm`：`fps=29.6`、`animator=self clip=idle`、自动眨眼（`face=blink` 日志出现）
- `capture_engine_frames.ps1` 截 4 秒 12 帧（420×620），全部 ~43KB 非空白（真渲染）

## 可见帧对比（v54 → v55）

| 项 | v54 可见帧 | v55 可见帧 |
|---|---|---|
| 头发 | 发白 | 深蓝 ✓ |
| 裙子 | 纯黑团 | 藏青 ✓ |
| 虹膜 | 白板 | 浅青+黑瞳 ✓ |
| 耳鳍 | — | 青蓝 ✓ |

## 遗留（如实，下一轮再碰）

1. **手臂 T-pose**：可见帧里双手平举，idle clip 尚未采成自然垂臂姿势（rest 即平举 / 采样未落到 pose）。需要把 idle 起始 pose 或 clip 关键帧调到自然。
2. **裙子仍是圆顶/球状 blockout**：`ClothSkirt` 是刚性 blockout，无弹簧/无权重，读作大圆顶。要"裙摆垂坠"得加裙骨 + 二次动力学（v47 §11 的 skirt spring 思路）。
3. **脸是写实 MPFB 头**：A 路线已接受，非 2D 动漫脸。
4. **头发是实心深蓝，非发丝渐变**：glTF 单 baseColorFactor 的限制，渐变只在 Blender 预览可读。

## 产物

- `build/body/adult_v55_full.blend` / `.glb` / `.wgm`
- `build/body/v55_vis_frames/`（12 可见帧）、`v55_vis.log`
- 脚本 `build_adult_v55.py`、`dump_glb_mats.py`

**大肥鱼已"从 Blender 预览变成真能跑的桌面宠"**：`whale3d.exe <wgm>` 即可运行，66 关节自驱动、可见、不崩。上述 4 项遗留是外观打磨，不影响"能跑"。
