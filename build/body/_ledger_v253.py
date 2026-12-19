import io
p = r"F:\WhaleGirlPet\docs\b1-v22-audit-20261216\README.md"
sec = r"""## 266. v253 重复摸头回归 — 同一临时壳连续两次 pat 均 4/4 手指链就绪，无 8 链上限/残留问题（2026-12-20）

**目的.** 验证 v251 补丁的链生命周期：第一次 pat 淡出归零后，`setTwoBoneIK` 不删除链而是 weight=0 保留；检查第二次 pat 重装同一批 id（`wave` + `pat_*`）不会撞 8 链上限、不会残留失败状态。

**方法.** 临时 harness（`shellsrc_v251h`）在 1.0 s 首轮触发基础上，当 `t > 1.8f` 再置 `waveUntil = 3.0f` 制造第二轮 pat（仅测试钩子，不在补丁）；运行 `whale3d.exe --duration=3.6 --fixed-dt=1/30 assets/models/whale_girl_b1_maid_v218_relaxedhands.wgm`。

**结果（`build/route_b/v253_repeat_pat_report.txt`，exit 0）.** 日志依次出现两轮：
- 第 1 轮：`Wave: chain RightArm ready target=(-0.284,1.649,0.055)` → `Wave: finger chains 4/4 ready`
- 第 2 轮：`Wave: chain RightArm ready target=(-0.285,1.649,0.049)` → `Wave: finger chains 4/4 ready`
- 结束：`fixed-step: ticks=107 elapsed=3.5667 step=0.033333`（无报错、无 “no usable right-arm chain”）

**说明.** 同一壳上两轮均 arm 1 链 + 4 指链就绪（总 5 ≤ 8）；第二轮目标 z 差 6 mm 来自 rest/视线/姿态的微小状态差，不影响链接受。私有仓仍只读（前后 29 行）。下一节号 267。
"""
s = io.open(p, encoding="utf-8").read()
if "## 266. v253 重复摸头回归" not in s:
    s = s.rstrip("\n") + "\n\n" + sec
    io.open(p, "w", encoding="utf-8", newline="\n").write(s)
    print("appended, lines", s.count("\n")+1)
else:
    print("already present")
