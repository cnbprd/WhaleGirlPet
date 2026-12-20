import io
p = r"F:\WhaleGirlPet\docs\b1-v22-audit-20261216\README.md"
sec = r"""## 277. v264 v263 重复 pat 20 s 长跑 — 10 轮全到新目标，最低 fps 29.9（2026-12-20）

**场景.** 临时 harness `shellsrc_soak263h`（= v263 源码 + hidden/auto-wave/repeat 钩子；`WHALE3D_PAT_REPEAT=1` 每 2.0 s 触发 1.2 s pat），`--duration=20 --fixed-dt=1/30 --model v218`，`WHALE3D_WAVE_AUTO=1`、`WHALE3D_PAT_REPEAT=1`、`WHALE3D_WAVE_TRACE=1`，隐藏窗口。exit 0，`fixed-step ticks=599 elapsed=19.9667`（`build/route_b/v264_soak263_report.txt`）。

**结果.** `Wave: chain RightArm ready` ×10；`Wave: finger chains 4/4 ready` ×10；`no usable` 0；`finger frame unavailable` 0；最低 `fps=29.9`。目标首轮 `(-0.200,1.699,0.065)`、末轮 `(-0.200,1.697,0.050)`；trace：第 1 轮 pat `hand=1 (-0.288,0.795) pos=1 (-0.200,1.699,0.065) elbow=(-0.298,1.517,0.007)`→释放 `(-0.354,1.026,-0.020)`；第 2 轮 pat `pos=1 (-0.201,1.698,0.054) elbow=(-0.297,1.515,-0.004)`→释放 `(-0.354,1.030,-0.028)`。`docs/patches/README.md` 同步补入该证据并修正表格标点。私有仓 `main.cpp` 未动。下一节号 278。
"""
s = io.open(p, encoding="utf-8").read()
if "## 277. v264 v263 重复 pat 20 s 长跑" not in s:
    s = s.rstrip("\n") + "\n\n" + sec
    io.open(p, "w", encoding="utf-8", newline="\n").write(s)
    print("appended", s.count("\n")+1)
else: print("already")
