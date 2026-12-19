import io
p = r"F:\WhaleGirlPet\docs\b1-v22-audit-20261216\README.md"
sec = r"""## 267. v254 `WHALE3D_WAVE_TRACE` 骨名修复补丁 — 采样从 hand=0/pos=0 变为真实手位（2026-12-20）

**目的.** 节 264 补丁让 pat 链工作后，壳内置 QA 采样 `WHALE3D_WAVE_TRACE` 仍用 `"RightHand"` 查 `projectJoint` / `jointPosition`；v218 上该名不存在，日志会误报 `hand=0 pos=0`，容易被当成“补丁没生效”。本轮做最小增量补丁，仍不改私有仓。

**补丁（`docs/patches/v254-shell-wave-trace-names.patch`，1,028 B，SHA256 `ca82d88149a1b46f2afd205c15026f6464f6c1b8f7b5584dd7f702f3f48ae3a1`）.** 增量顺序 **v248 → v251 → v254**（临时目录逐条 apply 均 0）；`git apply --stat` 1 file changed / 2 insertions / 2 deletions：trace 中 `projectJoint("RightHand", ...)` 与 `jointPosition("RightHand", ...)` 改为 `"J_Bip_R_Hand"`，其余 `elbowPos` 用 `RightForeArm` 原本就有效。

**编译与实跑.** 临时 `shellsrc_v254` + `stage-0.133.0` 只读 + 公开 w64devkit 构建 0；再复制成 harness（仅加 hidden/auto-wave 钩子）运行 `--duration=1.0 --fixed-dt=1/30 --model v218`，`WHALE3D_WAVE_AUTO=1`、`WHALE3D_WAVE_TRACE=1`，exit 0（`build/route_b/v254_wave_trace_report.txt`）。

| 版本 | trace 日志 |
|---|---|
| 修复前（v251，旧名） | `trace: ... hand=0 (0.000,0.000) pos=0 (0.000,0.000,0.000) elbow=(-0.270,1.234,-0.031)`；下一帧 `hand=0 ... pos=0 ... elbow=(-0.315,1.298,0.006)` |
| 修复后（v254） | 首帧 `trace: ... hand=0 (0.000,0.000) pos=1 (-0.353,1.036,-0.022) elbow=(-0.270,1.234,-0.031)`；随后 `hand=1 (-0.426,0.608) pos=1 (-0.299,1.513,0.037) elbow=(-0.316,1.301,0.006)` |

**说明.** 修复后 `pos=1` 立即给出抬臂后的手位（y 从 1.036 升至 1.513，与目标 y=1.649 方向一致）；首个采样帧 `hand=0` 是 `projectJoint` 需要上一帧已绘制视图投影的既有行为，下一采样帧已 `hand=1 (NDC -0.426,0.608)`。私有仓仍只读（`git status --porcelain` 29 行）；公开仓只新增补丁、报告、台账。应用顺序总表：v248 → v251 → v254。下一节号 268。
"""
s = io.open(p, encoding="utf-8").read()
if "## 267. v254 `WHALE3D_WAVE_TRACE` 骨名修复补丁" not in s:
    s = s.rstrip("\n") + "\n\n" + sec
    io.open(p, "w", encoding="utf-8", newline="\n").write(s)
    print("appended, lines", s.count("\n")+1)
else:
    print("already present")
