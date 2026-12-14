# 3D 大肥鱼 · 路线 A（写实收尾）v53 闭环（2026-12-12）

> 承接 `3d-v52-full-review-20261212.md` 的"头型分叉"。用户拍板 **A：写实头收尾**——接受 MPFB 写实头，在皮肤 / 头发 / 表情三块磨到位，天花板定为"写实 chibi 桌面宠"，不追求 2D 动漫脸。

## 结论

**路线 A 闭环达成。** v53 在 `adult_v52b_full.blend` 之上做了三处修改并出定版图：

| 项 | 改动 | 实测 |
|---|---|---|
| 皮肤 | `AdultSkin` 改 Principled 桃色 `(0.80,0.55,0.45)` + Subsurface Weight 0.18 / Radius `(0.9,0.35,0.22)` / Scale 0.05，Emission 全关 | 石膏感明显减轻；仍偏蜡（AgX 冲淡，记录为 A 路线天花板） |
| 头发 | `Hair` / `HairProxy` 换程序化 `V53_HairGradient`：Object-Z MapRange(1.20→1.68) 接 3 档 ColorRamp（发梢亮青 `(0.10,0.55,0.68)` → 中段 `(0.03,0.16,0.30)` → 发根深蓝 `(0.008,0.025,0.085)`），Roughness 0.32 | 符合 CHARACTER.md 锚点"发根深蓝→发梢亮青渐变"；侧面发梢亮青可读 |
| 表情 | 眉卡（`V47_EyeCard_Brow_L/R`）补 Sad/Angry 键（v51 合入时 `shape_key_clear` 丢失）：Sad 内端上挑 +0.0025~0.0065，Angry 内端下压 −0.0060 外端上挑 +0.0030 | 总键数 16→20；`head_angry` 可见皱眉 |

## 定版图

- 全身四视角：`docs/adult-v53-routeA-20261212/v53_full{0,30,-30,90}.png`
- 表情五连 + 3/4 视角两张：`v53_head_{neutral,blink,surprised,sad,angry}.png`、`v53_head_yaw30_{neutral,sad}.png`
- 资产：`build/body/adult_v53_full.blend`（脚本 `build/body/build_adult_v53.py`）

## A 路线验收（按 v52 评审定的口径）

**通过：**
1. 眼睛在全身角色上可见（v52 挖眼窝 + v48–v50 眼球/虹膜/眼睑），四视角不穿帮。
2. 四表情（blink/surprised/sad/angry）+ 眉键共 20 键全部可驱动。
3. 头发渐变符合角色锚点；头饰/蓝宝石/鳍耳/女仆装/鞋齐全，组装无缺件。
4. 全身可渲染、可保存、可 GLB 导出链路（沿用 v47 的 export 方式）。

**记录为天花板（不再投入）：**
1. 写实 MPFB 头的脸型/眼型——A 路线明确接受，"写实中年脸"即上限。
2. 皮肤在 AgX 强光下仍偏蜡/石膏——SSS 已加，根因是 AgX 色调映射冲淡饱和色，属渲染域而非资产缺陷。
3. 发是渐变实体壳，非 alpha 发片——A 路线不升级为 2D 级发丝。

## 引擎冒烟（2026-12-12，进引擎）

v53 已导出 GLB（头发渐变换纯色防全黑）→ `whale3d-cook.exe` 烤出 `.wgm`（72584 tris / 36 morph / **0 joints**）→ 主 `whale3d.exe` headless 120 帧：**exit 0、gl_error 0x0、center_alpha 255，模型真实加载成功**；但无骨架 → self animator 不可用，idle 是静态站姿（36 morph 仍可驱动）。详见 `3d-v53-engine-smoke-20261212.md`；补 66 骨骨架是下一步。

## 遗留（不在 A 范围，供后续）

- 进引擎：`whale3d-cook.exe` cook + headless 冒烟（A 路线落地为桌面宠的最后一步）。
- 手指/发骨/裙骨缺失、无弹簧链——引擎侧二次动力学前需要补。
- 若日后改走路线 B（动漫 52-ARKit 脸），v48–v50 的眼球/眼睑/卡参数（`CX,CY,CZ/AX,AY,AZ/IRIS_DX,DZ`）已参数化，可直接复用。
