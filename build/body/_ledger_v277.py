import io
p = r"F:\WhaleGirlPet\docs\b1-v22-audit-20261216\README.md"
sec = r"""## 290. v277 快速连点后停止点击 — 连点只延长保持，停手后约 1.5 s 正常释放、手臂归位（2026-12-20）

**场景.** 临时 harness `shellsrc_fallbackrep` 增加 `WHALE3D_CLICK_STOP_AT`（仅 harness）；adult v218、`WHALE3D_CLICK_HEAD_AT=0.8`、`WHALE3D_CLICK_Y=84`、`WHALE3D_CLICK_REPEAT_INTERVAL=0.15`、`WHALE3D_CLICK_STOP_AT=1.8`、`WHALE3D_WAVE_TRACE=1`、`--duration=5.0 --fixed-dt=1/30`、隐藏窗口。

**结果.** exit 0，`ticks=149 elapsed=4.9667`；`clicks=7`、`triggered=7`、`RightArm ready=1`、`finger chains 4/4 ready=1`、`no usable=0`。trace 时间线：触发前 `wave_left=-1.00 pos=1 (-0.354,1.028,-0.023)`；上升中 `wave_left=1.47 pos=1 (-0.228,1.583,0.062)`；保持 `wave_left=1.20 hand=1 (-0.292,0.912) pos=1 (-0.201,1.701,0.081)`；临近释放 `wave_left=0.24 pos=1 (-0.201,1.701,0.081)`；释放后 `wave_left=-0.80 hand=1 (-0.491,0.141) pos=1 (-0.354,1.030,-0.028) elbow=(-0.245,1.216,-0.023)`。最后一次连点在约 1.8 s，pat 保持到约 3.3 s 后正常淡出释放，臂/手回到静息位，无 IK 卡死。日志 `build/route_b/v277_burst_release.log`、报告 `build/route_b/v277_burst_release_report.txt`（日志未入库）。无代码改动，v270 补丁/合集不变；仍为隐藏窗口合成点击。下一节号 291。
"""
s = io.open(p, encoding="utf-8").read()
if "## 290. v277" not in s:
    s = s.rstrip("\n") + "\n\n" + sec
    io.open(p, "w", encoding="utf-8", newline="\n").write(s)
    print("appended", s.count("\n")+1)
else: print("already")
