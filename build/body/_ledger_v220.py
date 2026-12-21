import io
p = r"F:\WhaleGirlPet\docs\b1-v22-audit-20261216\README.md"
sec = r"""## 234. 诊断 v220 — 尾×裙动态穿模定量（v218 资产，idle/walk 各 120 帧全帧三角交叉检测，0 新增穿模）（2026-12-19）

**目的.** 台账 ④ 长期只有静态/合成 FK 摆动定量（v207/v208/v209），缺“引擎真实动画 + 弹簧链逐帧”的三角级动态穿模数据。本轮用 wg3d 引擎实跑 v218 的 idle/walk 动画，逐帧导出 29 个尾+裙关节的世界矩阵，离线用 v218 GLB 的 IBM/权重做 CPU 线性混合蒙皮，对尾网格与 4 组裙摆障碍逐帧做三角形×三角形交叉检测。

**脚本/探针.**
- `build/body/joint_export.cpp`：加载 v218 wgm，`setClip("idle"/"walk")`，`update(0.016)` 跳过前 30 帧 settle 后录 120 帧（1.92s，62.5Hz）；每帧用 `jointPosition` + 3 次 `jointAxis` 导出 29 关节世界矩阵（二进制 `v220_joints_{idle,walk}.bin`，`fails=0`）。29 关节 = Hips/Spine/Chest/UpperChest/Neck、LeftArm/RightArm、L/R SkirtBack/Front/Side 各 3 节、Root、Tail01/02/03。
- `build/body/_check_v220_dynamic_penetration.py`：读 v218 VRM 的 mesh4 TailSCrescent（505v/988tri）与 4 组裙摆障碍——裙身 `m6p3`（1670v/2928tri）、围裙 `m6p1`（1574v/2700tri）、下摆饰带 `m6p7`（1513v/2010tri）、下摆蕾丝 `m13p0`（1152v/1900tri）；按 `M_slot = W_frame · IBM_slot` 蒙皮后，用 bbox 预筛 + 6 边段-三角求交逐帧找交叉三角对，与 rest 基线对做差。

**方法校验（防“假 0”）.**
- rest 蒙皮重建 vs 原始顶点：最大偏差 1.44 mm（即 v205 遗留的 1.443 mm 平移残差），说明 IBM/权重/关节序读取正确。
- 导出关节矩阵：det=1.0000，正交性误差最大 1.6e-4；idle f22 Tail03 引擎位移 12.8 mm，CPU 蒙皮尾顶点最大位移 21.7 mm，量级自洽。
- rest 基线交叉对：尾 × 裙身 0、尾 × 围裙 0、尾 × 下摆饰带 0、尾 × 下摆蕾丝 0（尾根在模型空间中与 4 组障碍无静穿）。

**实测（`build/route_b/v220_dynamic_penetration_report.txt`）.**

| clip | 帧数 | 尾顶点最大位移 | 新增交叉帧 | 累计新增对次 | 单帧峰值 |
|---|---|---|---|---|---|
| idle | 120 | 21.7 mm @ f22 | **0 / 120** | 0 | 0 |
| walk | 120 | 28.9 mm @ f22 | **0 / 120** | 0 | 0 |

- 两个 clip 共 240 帧：尾三角与 4 组裙摆障碍无任何 rest 之外的三角交叉（连 rest 交叉也为 0）。
- 背面 walk 相位抓帧 `build/route_b/v220_walkback_phases.png`（背面机位 `0,1.00,-3.35,0,0.88,0` 的全身图，t=0.5/1.0/1.5/2.0s）目视：尾鳍始终在裙摆后侧摆动，未穿进裙身。

**结论.** 在当前 v218 自然摆动幅度（idle ≤21.7 mm、walk ≤28.9 mm）下，尾×裙摆动态穿模为 **0**；之前 v208 的 96 mm 极端 FK 扫描仍保留作饱和上界参考（9.6 cm 上界内 0 交叉）。④ 的“正常动画逐帧三角级定量”补齐。

**边界/未覆盖.** ① 仅覆盖尾 × 4 组裙摆障碍，未含 `m6p0` 整身衣片（30,548 tri，含躯干/袖，需 106 关节导出与更重求交）与头发×肩部；② 未做拖拽/强冲量（系统 `DynamicsBody` 外部施力）极端帧；③ 交叉检测只判表面相交，不含“贴近但未相交”的净空统计；④ 资产无改动，纯诊断 docs-only commit。

**遗留.** 运行侧手势/私有仓壳接入、⑤ 生产包/pre-release、⑥ 默认 Toon/描边、㉙ 破 36 springs/188 joints 硬约束仍等用户拍板。下一节号 235。
"""
s = io.open(p, encoding="utf-8").read()
if "## 234. 诊断 v220" not in s:
    s = s.rstrip("\n") + "\n\n" + sec
    io.open(p, "w", encoding="utf-8", newline="\n").write(s)
    print("appended, lines", s.count("\n")+1)
else:
    print("already present")