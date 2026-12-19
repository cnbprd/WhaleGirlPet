import io
p = r"F:\WhaleGirlPet\docs\b1-v22-audit-20261216\README.md"
sec = r"""## 264. v251 摸头手势手指 IK 审阅补丁 — 在 v248 之上给 pat/挥手叠加右手 4 指屈曲，临时壳 4/4 链就绪（2026-12-20）

**目的.** 把节 259/260 验证过的“抬右臂 + 右手 4 指 IK”做成可在私有仓审阅的增量补丁，仍不改私有仓；并做同工具链编译与临时交互循环实跑验证。

**补丁（`docs/patches/v251-shell-pat-fingers.patch`，6,901 B，SHA256 `e8dbafa6155b6dcbf8cb1b009f0d8e774cc7347b579eb81090b5194605a2c985`）.** **增量补丁，需先应用 v248**（`docs/patches/v248-shell-wave-endbone.patch`）。`git apply --stat`：1 file changed / 82 insertions / 1 deletion；在临时目录按“私有仓原样 → apply v248 → check/apply v251”顺序均返回 0。内容：
- 新增 `rightHandCurlFrame(Model&, along, palm)`：从当前 `J_Bip_R_Middle1/Middle2/Index1/Little1` 位置构造 `along` 与 `palm`（叉积）。
- 状态：`waveFingersOk`、`wavePatStart`、`wavePalmRest[3]`（pat 触发安装波链时记录 rest 手架，用来给抬起后的 palm 定号）。
- 在 arm IK 淡入约 0.30 s 后（`t - wavePatStart >= 0.30f`）：用当前手架 `dir=normalize(0.62*along+0.30*palm)`，对 `J_Bip_R_{Index|Middle|Ring|Little}{1,2,3}` 依次调 `setTwoBoneIK("pat_"+F, ..., b1 + dir*0.689*reach, 0.001f)`，成功后 `setTwoBoneIKWeight(id, 1.0f, 0.20f)`；日志 `Wave: finger chains %d/4 ready`（不支持该骨名的 Q 身体记录 `finger frame unavailable` 后不重试）。
- pat 结束：先给 4 条 `pat_*` 链 `setTwoBoneIKWeight(0.0f, 0.30f)`，再给 `wave` 链 `0.0f, 0.50f`，并复位状态；链总数 5 ≤ 引擎上限 8。

**编译验证（临时副本，私有 `stage-0.133.0` 只读 + 公开 w64devkit，Ninja Release）.** `build/route_b/shellbuild_v251/` configure/build 均 0，`whale3d.exe` 链接成功；补丁内不含任何测试钩子。

**交互循环实跑（临时 harness 仅额外 `mainDesc.hidden = true` 与 `WHALE3D_WAVE_AUTO=1` 提前置 `waveUntil=1.2s`，不算发布补丁）.**

| 时长 | 日志关键行 | 退出 |
|---|---|---|
| 1.0 s（`--fixed-dt=1/30`） | `Wave: chain RightArm ready target=(-0.284,1.649,0.055)`；`Wave: finger chains 4/4 ready`；`fixed-step: ticks=29 elapsed=0.9667` | 0 |
| 2.2 s（覆盖 pat 结束/释放段） | 同上两条 `Wave:`；`fixed-step: ticks=65 elapsed=2.1667` | 0 |

**边界.** ① 实跑只是隐藏窗口的日志验证，未做真实鼠标点击/可见窗口抓帧；视觉上的抬臂+4 指屈曲证据见节 260 的公开探针图（`build/route_b/v247_pat_sheet.png` / `v247_pat_handzoom.png`）。② 私有仓仍只读：验证前后 `git status --porcelain` 均 29 行；公开仓只提交补丁、报告、台账，不提交临时副本/二进制。③ 该补丁未包含 v248 的 `RightHand`→`J_Bip_R_Hand` 变更，必须按顺序先 v248 后 v251。下一节号 265。
"""
s = io.open(p, encoding="utf-8").read()
if "## 264. v251 摸头手势手指 IK 审阅补丁" not in s:
    s = s.rstrip("\n") + "\n\n" + sec
    io.open(p, "w", encoding="utf-8", newline="\n").write(s)
    print("appended, lines", s.count("\n")+1)
else:
    print("already present")
