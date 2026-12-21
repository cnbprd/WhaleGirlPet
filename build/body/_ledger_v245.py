import io
p = r"F:\WhaleGirlPet\docs\b1-v22-audit-20261216\README.md"
sec = r"""## 258. v245 运行时姿态包络对照（私有仓只读）— 现有角度上限落在已目视复核区间内，setLookAt/两骨IK/ClipBlend 已有调用点（2026-12-20）

**目的.** 把 v240–v244 的离线 LBS 上界与私有仓壳/引擎当前真实可达姿态对齐，判断是否真的需要加运行时限幅。**仅只读查看 `F:\whale3d\WhaleGirl3DEngine`，未修改、未 commit 私有仓。**

**只读事实（行号为当前工作区文件）.**

| 项 | 代码位置与上限 | 对照离线结果 |
|---|---|---|
| 弹簧骨角度硬夹 | `src/model.cpp` `applySpringBonesSelf()` 3151–3239：`targetX/Z` 先夹 ±0.30/±0.32，积分后 `spring.angleX` 再夹 ±0.30 rad（17.2°）、`angleZ` 夹 ±0.32 rad（18.3°） | 运行时尾/发单链最大摆角 ≤17–18°；v241 的 Tail01_X_+20~+40° 与发根 ±20~30° 属超出运行时的合成极端。Tail01_X_+15 时尾×衣片 +44、尾×发仍 +0；v243 已目视的 `spine_-15+tail+10` 未见可见穿模 |
| 姿态 lean | `src/model.cpp` 703–714 与 3132–3143：`spine`、`chest` 各分 `roll=leanX*0.18*0.5`（最大 0.09 rad≈5.2°）、`pitch=leanY*0.12*0.5`（最大 0.06 rad≈3.4°）；合计 roll≤10.3°、pitch≤6.9° | v243 已目视 `spine_X_-15`（单关节 15°，大于运行时 spine+chest 合计 6.9° 与 roll 10.3°）未见可见穿模；v241 的 −15°~−45° 属更极端 |
| 视线 gaze | `src/model.cpp` 703–707 与 3132–3136：`yaw=gazeX*0.38`，`pitch=gazeY*0.26`；`neck` 分 0.35（yaw 7.6°、pitch 5.2°），`head` 分 0.65（yaw 14.2°、pitch 9.7°）；合计 yaw≤21.8°、pitch≤14.9° | v243 已目视 `head_Y_+15`（接近合计 yaw 上限）未见可见穿模；v244 的 `spine_X_-30` 远超运行时 lean 上限 |
| `setNodeRotation` | 私有仓壳 `hosts/win-shell/main.cpp` 全文未调用；`src/model.cpp:4792` 仅提供 API，`applyNodeRotationOverrides()` 在 4444 行仅非 self 路径执行 | 我们的合成脊椎/头/尾大角度不是壳层可达路径；运行时只有上述小角度 lean/gaze + 弹簧骨 ±17–18° 夹 + 现有动力学 |
| `setClipBlend` | `hosts/win-shell/main.cpp` 278–317：漫步时按 `speed/44` 调 `setClipSpeed`，`setClipBlend(gait)` 连续步态；停止时 `setClipBlend(-1)` | 此前“离散切 clip、setClipBlend 未落地”的记录已过期，当前壳已有调用 |
| `setLookAt` / `setTwoBoneIK` | 壳 `main.cpp` 2073–2083 鼠标注视 `setLookAt("Head",...)`；2109–2173 摸头/挥手 `setTwoBoneIK`（VRM 与 Q 两套 rig 名） | 此前“接口有、行为无”的记录已过期；但**8 链手指 IK 仍未接入产品壳**（当前只是两骨手臂链） |
| 私有仓状态 | 未修改、未 commit；27 个既有未提交改动保持原样 | — |

**结论.** ① 当前运行时实际可达角度（lean ≤10.3° roll / 6.9° pitch，gaze ≤21.8° yaw / 14.9° pitch，弹簧骨 ≤17.2°/18.3°）基本落在 v240–v244 已做离线 LBS 数值扫描和 z-buffer 目视复核的范围内，而且可见性复核未见明显看穿式破面；**暂不需要为此改私有仓引擎或加新限幅**。② 真正超出运行时的是 v241–v244 里人工构造的 −30°~−45° 脊椎后仰、Tail01 +30~+40°、发根 −20~−30°，仅作上界参考。③ 待办修正：`setClipBlend`、`setLookAt`、两骨挥手 IK 在当前壳已有调用点（旧待办作废）；仍未闭环的是 8 链手指 IK/手势、拇指 6 骨零权重、长时可见窗 soak、B 类素材与是否升 Latest。下一节号 259。
"""
s = io.open(p, encoding="utf-8").read()
if "## 258. v245 运行时姿态包络对照" not in s:
    s = s.rstrip("\n") + "\n\n" + sec
    io.open(p, "w", encoding="utf-8", newline="\n").write(s)
    print("appended, lines", s.count("\n")+1)
else:
    print("already present")
