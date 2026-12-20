import io
p = r"F:\WhaleGirlPet\docs\b1-v22-audit-20261216\README.md"
sec = r"""## 289. v276 pat 激活期间快速连点 15 次 — 触发 15/15 仅延长 waveUntil，IK 链只安装 1 次不泄漏（2026-12-20）

**场景.** `shellbuild_fallbackrep` 加载 adult v218（`whale_girl_b1_maid_v218_relaxedhands.wgm`），`WHALE3D_CLICK_Y=84`、`WHALE3D_CLICK_HEAD_AT=0.8`、`WHALE3D_CLICK_REPEAT_INTERVAL=0.15`、`--duration=3.0 --fixed-dt=1/30`、隐藏窗口。

**结果.** exit 0，`ticks=89 elapsed=2.9667`；统计 `clicks=15`、`kind=head=15`、`triggered by head pat=15`、`RightArm ready=1`、`finger chains 4/4 ready=1`、`no usable=0`。15 次点击全部落在同一次激活的 pat 窗口内，仅反复延长 `waveUntil`，没有每次重建 IK 链（手臂链/指链各只装 1 次），未出现重复安装或链泄漏。末段 trace：`wave_left=1.47 hand=1 (-0.316,0.802) pos=1 (-0.217,1.631,0.069) elbow=(-0.327,1.457,0.008)`；`wave_left=1.51 hand=1 (-0.295,0.932) pos=1 (-0.201,1.701,0.081) elbow=(-0.290,1.520,0.009)`，手位达到目标。日志 `build/route_b/v276_rapid.log`、报告 `build/route_b/v276_rapid_report.txt`（日志未入库）。无代码改动，v270 补丁/合集不变；仍为隐藏窗口合成点击。下一节号 290。
"""
s = io.open(p, encoding="utf-8").read()
if "## 289. v276" not in s:
    s = s.rstrip("\n") + "\n\n" + sec
    io.open(p, "w", encoding="utf-8", newline="\n").write(s)
    print("appended", s.count("\n")+1)
else: print("already")
