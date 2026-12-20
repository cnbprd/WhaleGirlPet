import io
p = r"F:\WhaleGirlPet\docs\b1-v22-audit-20261216\README.md"
sec = r"""## 281. v268 连续 10 次合成点头 + 摸头长跑（16.5 s，点击触发路径）— 10/10 命中头骨并重建 IK（2026-12-20）

**场景.** 在 `shellsrc_clickh` 基础上复制 `shellsrc_clickrep`，加 `WHALE3D_CLICK_REPEAT_INTERVAL` 定时重复点击；`shellbuild_clickrep` 构建 0。隐藏窗口 `--duration=16.5 --fixed-dt=1/30 --model v218`，`WHALE3D_CLICK_HEAD_AT=0.8`、`WHALE3D_CLICK_Y=84`、`WHALE3D_CLICK_REPEAT_INTERVAL=1.6`、`WHALE3D_WAVE_TRACE=1`；不设 `WHALE3D_WAVE_AUTO` / `WHALE3D_PAT_REPEAT`。

**结果.** exit 0；共 10 次点击（t=0.833, 2.400, 4.033, 5.633, 7.233, 8.833, 10.433, 12.033, 13.633, 15.233）。统计：`kind=head` 10、`kind=body` 0、`triggered by head pat` 10、`RightArm ready` 10、`finger chains 4/4 ready` 10、`no usable` 0、`finger frame unavailable` 0。首击命中 `J_Sec_Hair1_01`，其后均 `J_Sec_Hair2_01`（距离 3.19–3.24）；目标在 `(-0.201,1.701,0.081)` 与 `(-0.201,1.697,0.050)` 间小幅交替（头部晃动）。末段 trace：淡入中 `wave_left=1.42 pos=1 (-0.270,1.395,0.019)`（IK 权重仍在 0.25 s 淡入），保持帧 `wave_left=0.42 hand=1 (-0.288,0.831) pos=1 (-0.201,1.697,0.050) elbow=(-0.300,1.514,-0.002)` 精确到目标。报告 `build/route_b/v268_clickrep_report.txt`、日志 `v268_clickrep.log`（未入库）。临时构建目录缺 `assets/2d_bridge/manifest.json` 的 Sprite layer 告警与补丁无关。

**边界.** 仍是隐藏窗口内的 SDL 事件注入，不是 OS 级可见窗口鼠标 E2E；无新补丁，最新合集仍 `whale3d-shell-v248-v263-cumulative.patch`，私有仓未动。下一节号 282。
"""
s = io.open(p, encoding="utf-8").read()
if "## 281. v268" not in s:
    s = s.rstrip("\n") + "\n\n" + sec
    io.open(p, "w", encoding="utf-8", newline="\n").write(s)
    print("appended", s.count("\n")+1)
else: print("already")
