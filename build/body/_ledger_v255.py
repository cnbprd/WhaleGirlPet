import io
p = r"F:\WhaleGirlPet\docs\b1-v22-audit-20261216\README.md"
sec = r"""## 268. v255 `WHALE3D_IK_PROBE` 候选链名修复 — 旧 8 条全 0，新 5 条全接受（2026-12-20）

**目的.** 实测发现壳的 rig 探针 `WHALE3D_IK_PROBE=1` 对 v218 全部 `chain=0`（候选表写的是 `RightHand` / `LeftHand` / `RightUpLeg` 等不存在的节点名），会让 QA 误以为引擎不接受两骨 IK，而实际 kRigs 的 `RightArm→RightForeArm→J_Bip_R_Hand` 已被接受。本轮加正确候选，不改私有仓。

**补丁（`docs/patches/v255-shell-ik-probe-bip-chains.patch`，957 B，SHA256 `37826a77459b3b6ca7610e238dd9cf72b09bab4fd7e5574d5386ce1fb2170c3f`）.** 增量顺序 **v248 → v251 → v254 → v255**（临时 git 目录逐条 check/apply 均 0）；在 `ikProbes[]` 追加 5 条：`armBip=RightArm/RightForeArm/J_Bip_R_Hand`、`armLBip=LeftArm/LeftForeArm/J_Bip_L_Hand`、`shoulderBip=J_Bip_R_Shoulder/RightArm/RightForeArm`、`legRBip=J_Bip_R_UpperLeg/J_Bip_R_LowerLeg/J_Bip_R_Foot`、`legLBip=J_Bip_L_UpperLeg/J_Bip_L_LowerLeg/J_Bip_L_Foot`；旧 8 条保留便于对照。

**实跑（`build/route_b/v255_ikprobe_report.txt`）.** 临时目录编译 `shellbuild_v255` 0、harness（hidden/auto-wave 钩子，`WHALE3D_WAVE_AUTO=0`）exit 0，`--duration=0.6 --fixed-dt=1/30 --model v218`，`WHALE3D_IK_PROBE=1`：

| 候选 | 修复前 `chain` | 修复后 `chain` / `rootPos` |
|---|---|---|
| arm（旧 `RightHand`） | 0 | 0 / 1 (-0.117,1.392,-0.026) |
| armBip `J_Bip_R_Hand` | — | 1 / 1 (-0.117,1.392,-0.026) |
| armLBip `J_Bip_L_Hand` | — | 1 / 1 (0.100,1.397,-0.025) |
| shoulderBip `J_Bip_R_Shoulder` | — | 1 / 1 (-0.031,1.405,-0.026) |
| legRBip `J_Bip_R_UpperLeg/…` | — | 1 / 1 (-0.081,1.008,-0.000) |
| legLBip `J_Bip_L_UpperLeg/…` | — | 1 / 1 (0.082,1.012,0.000) |
| 旧 armUpper / shoulder / armL / legR / q_* | 0 | 0（保留原样） |

**说明.** 探针中 `lookat-head=0` 是 `projectJoint` 需要已绘制视口的既有行为（探针在首帧 swap 前后执行），与链名无关。私有仓 `git status --porcelain` 仍为 29 行，只读未动。应用顺序总表：**v248 → v251 → v254 → v255**。下一节号 269。
"""
s = io.open(p, encoding="utf-8").read()
if "## 268. v255 `WHALE3D_IK_PROBE`" not in s:
    s = s.rstrip("\n") + "\n\n" + sec
    io.open(p, "w", encoding="utf-8", newline="\n").write(s)
    print("appended", s.count("\n")+1)
else: print("already")
