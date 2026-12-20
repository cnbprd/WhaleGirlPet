import io
p = r"F:\WhaleGirlPet\docs\b1-v22-audit-20261216\README.md"
sec = r"""## 285. v272 v270 兜底 + 摸头跨模型复核：chibi v47 — Head 兜底触发、UpperArm.R 链抬起、指骨按既有 Q 体逻辑跳过（2026-12-20）

**场景.** 用 `shellbuild_fallbackh`（含 v270 兜底 + 可配置点击坐标 harness）加载 `3d/assets/models/whale_girl_chibi_v47.wgm`，`WHALE3D_CLICK_X=210`、`WHALE3D_CLICK_Y=100`、`WHALE3D_CLICK_HEAD_AT=0.8`、隐藏窗口；先跑 `--duration=1.0` 抓帧确认 chibi 头部位于约 `(210,100)`，再跑 `--duration=2.1/2.2 --fixed-dt=1/30` 做点击与抓帧。

**结果.** 点击日志：`HARNESS head ndc=(-0.018,0.476)` → `pick: joint=Head(proximity) dist=0.000 kind=head` → `Wave: triggered by head pat` → `Wave: chain UpperArm.R ready target=(0.168,1.570,0.102)` → `Wave: finger frame unavailable on this body`（预期：chibi 无 `J_Bip_R_*` 指骨，走既有 Q 体跳过；无崩溃）。`--duration=2.1` exit 0、`ticks=62 elapsed=2.0667`。`WHALE3D_WAVE_TRACE` 在 chibi 上 `hand=0 pos=0`，因 trace 探针使用 VRM 骨名，chibi 无对应骨；改由抓帧验证：`build/route_b/v272_chibi_pat_f58.png` 可见 chibi 右臂抬起、手在头部右侧摸头姿态。报告 `build/route_b/v272_chibi_report.txt`，日志 `v272_chibi_click.log` / `v272_chibi_pat.log` 未入库。

**结论与边界.** v270 的 `projectJoint("Head")` 兜底在第二套骨架（chibi）上同样生效，原 `UpperArm.R` 手臂链正常安装，指骨缺失按既有逻辑安全跳过。仍是隐藏窗口合成 SDL 点击，不是真实桌面可见窗口 E2E；无新补丁，v270/合集不变，私有仓未动。下一节号 286。
"""
s = io.open(p, encoding="utf-8").read()
if "## 285. v272" not in s:
    s = s.rstrip("\n") + "\n\n" + sec
    io.open(p, "w", encoding="utf-8", newline="\n").write(s)
    print("appended", s.count("\n")+1)
else: print("already")
