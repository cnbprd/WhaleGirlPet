import io
p = r"F:\WhaleGirlPet\docs\b1-v22-audit-20261216\README.md"
sec = r"""## 271. v258 LookAt `"Head"` 别名实测 — `active=1 axis=1`，无需补丁（2026-12-20）

**问题.** 审计 v218 VRM 皮肤关节只有 `J_Bip_C_Head` 而没有节点名 `"Head"`；同时 `WHALE3D_IK_PROBE` 的 `projectJoint("Head")` 返回 0。需确认 `setLookAt("Head") / jointAxis("Head")` 是否也失效（若是则注视链路断）。

**做法.** 临时 harness `build/route_b/shellsrc_lookh`（= v255h 源码基础上强制 gaze：`WHALE3D_FORCE_GAZE=1` 将 `cursorGaze=(0.45,0.25)`、`weight=0.55`）编译 `shellbuild_lookh`；运行 `--duration=0.8 --fixed-dt=1/30 --model v218`，`WHALE3D_LOOKAT_TRACE=1`、`WHALE3D_GAZE_TRACE=1`，`WHALE3D_WAVE_AUTO=0`。exit 0（`build/route_b/v258_lookat_probe_report.txt`）。

**日志证据.**
- `gaze: mouse=(2506,357) anchor=(1630,616) rel=(0.45,0.25) at=0.55`
- `look: active=1 weight=0.55 gaze=(0.45,0.25) layer=0.00 axis=1 (-0.00,-0.01,1.00)`

**结论.** 引擎对 `"Head"` 有别名解析：`setLookAt("Head")` 返回成功（`active=1`），`jointAxis("Head")` 返回 1（轴 z≈1，x/y≈0 合理）；且挥手目标 `(-0.284,1.649,0.055)` 也非 fallback，证明 `jointPosition("Head")` 成功。`projectJoint("Head")=0` 仅因探针在首次 swap 前运行（无已绘制视口投影）；**v258 不做代码改动**，仅记录结论避免重复排查。私有仓仍只读 29 行。下一节号 272。
"""
s = io.open(p, encoding="utf-8").read()
if "## 271. v258 LookAt" not in s:
    s = s.rstrip("\n") + "\n\n" + sec
    io.open(p, "w", encoding="utf-8", newline="\n").write(s)
    print("appended", s.count("\n")+1)
else: print("already")
