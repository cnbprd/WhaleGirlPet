import io
p = r"F:\WhaleGirlPet\docs\b1-v22-audit-20261216\README.md"
sec = r"""## 272. v259 重复摸头 20 s 长跑 — 10 轮 pat 全过，无链泄漏/失败（2026-12-20）

**场景.** 临时 harness `shellsrc_soakh`（= v255h 源码，外加 `WHALE3D_PAT_REPEAT=1` 周期触发：当 `t > waveUntil + 0.8` 重置 `waveUntil=t+1.2`，即每 2.0 s 触发 1.2 s pat）；`--duration=20 --fixed-dt=1/30 --model v218`，`WHALE3D_WAVE_AUTO=1`、`WHALE3D_PAT_REPEAT=1`、`WHALE3D_MULTI_INSTANCE=1`、`WHALE3D_WAVE_TRACE=1`，隐藏窗口。exit 0，wall 21.5 s，`fixed-step ticks=599 elapsed=19.9667`（`build/route_b/v259_soak_report.txt`、原始 `build/route_b/v259_soak.log` 未入库）。

**统计.** `Wave: chain RightArm ready` ×10；`Wave: finger chains 4/4 ready` ×10；`no usable right-arm chain` 0；`finger frame unavailable` 0。
- 首轮 target `(-0.284,1.649,0.055)`；末轮 `(-0.283,1.647,0.040)`，10 轮目标稳定。
- trace 跨轮：抬臂过程 `hand=1`、`pos=1 (-0.306,1.450,0.021) / (-0.305,1.465,0.035)`；释放后 `(-0.353,1.027,-0.018)`，spring0=1。
- 性能尾部：`fps` 28.5–30.3，`triangles=119661` 恒定，`clip=idle`，`face=open`，`update_us` 128–153，`hitmask` 0.6–0.7 ms。

**意义.** 连续 10 轮安装→手指 4 链→淡出释放→重新安装，无 8 链上限溢出、无权重残留导致失败；验证时长 20 s 仍为隐藏 harness，真实桌面窗口长跑 E2E 尚未做。私有仓只读未动。下一节号 273。
"""
s = io.open(p, encoding="utf-8").read()
if "## 272. v259 重复摸头 20 s 长跑" not in s:
    s = s.rstrip("\n") + "\n\n" + sec
    io.open(p, "w", encoding="utf-8", newline="\n").write(s)
    print("appended", s.count("\n")+1)
else: print("already")
