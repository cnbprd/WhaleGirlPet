import io
p = r"F:\WhaleGirlPet\docs\b1-v22-audit-20261216\README.md"
sec = r"""## 270. v257 合集四补丁同壳联合回归 — 挥手链、4 指链、trace、IK probe 同时通过（2026-12-20）

**场景.** 在已按 v248→v251→v254→v255 顺序打补丁并编译的临时 harness 壳 `build/route_b/shellbuild_v255h`（额外 hidden + WHALE3D_WAVE_AUTO 钩子）上，同一次 2.2 s 运行同时开启 `WHALE3D_WAVE_AUTO=1`、`WHALE3D_WAVE_TRACE=1`、`WHALE3D_IK_PROBE=1`，`--duration=2.2 --fixed-dt=1/30 --model v218`（`build/route_b/v257_combined_report.txt`）。

**结果.** exit 0；`fixed-step: ticks=65 elapsed=2.1667`；`fps=30.9/29.9`、`triangles=119661`、`clip=idle`、`face=open→blink`、`center_alpha=255`；无 `no usable right-arm chain`、无手指链失败。
- 挥手：`Wave: chain RightArm ready target=(-0.284,1.649,0.055)`；`Wave: finger chains 4/4 ready`。
- trace 三段：`wave_left=1.20 hand=0 pos=1 (-0.353,1.036,-0.022)`（首帧 hand=0 已知）；`wave_left=0.23 hand=1 (-0.427,0.602) pos=1 (-0.300,1.507,0.036)`；释放后 `wave_left=-0.80 hand=1 (-0.493,0.138) pos=1 (-0.354,1.026,-0.020)`。
- IK probe 新候选 5/5 `chain=1 rootPos=1`：armBip (-0.117,1.392,-0.026)、armLBip (0.100,1.397,-0.025)、shoulderBip (-0.031,1.405,-0.026)、legRBip (-0.081,1.008,-0.000)、legLBip (0.082,1.012,0.000)。
- 临时壳环境告警（与补丁无关）：exe 目录无 `assets/2d_bridge/manifest.json`，Sprite overlay 初始化跳过；不影响 3D 手势与渲染。

**意义.** 四条补丁同壳共存，无互相覆盖或链上限/权重残留回归；该运行仍是隐藏窗口 harness，不代表真实桌面鼠标 E2E。私有仓只读未动。下一节号 271。
"""
s = io.open(p, encoding="utf-8").read()
if "## 270. v257 合集四补丁同壳联合回归" not in s:
    s = s.rstrip("\n") + "\n\n" + sec
    io.open(p, "w", encoding="utf-8", newline="\n").write(s)
    print("appended", s.count("\n")+1)
else: print("already")
