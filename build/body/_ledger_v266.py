import io
p = r"F:\WhaleGirlPet\docs\b1-v22-audit-20261216\README.md"
sec = r"""## 279. v266 点击命中 → 摸头触发路径实跑（隐藏窗口合成鼠标事件）— 命中头骨并触发 pat（2026-12-20）

**改动范围.** 新建临时 harness `build/route_b/shellsrc_clickh`（复制 `shellsrc_soak263h`，仅在事件循环前加 1 段 `WHALE3D_CLICK_HEAD_AT` / `WHALE3D_CLICK_Y` 钩子：到时刻把 `SDL_EVENT_MOUSE_BUTTON_DOWN/UP` 打到窗口 `(210, y)` 并 `SDL_PushEvent`）；构建 `shellbuild_clickh` exit 0。**无新补丁**，私有仓未动。

**结果.** 首次试 `y=150`：`pick: joint=J_Sec_L_CollarRibbon_01 dist=3.136 kind=body`，未触发 wave（位置偏低，符合预期）。第二次 `WHALE3D_CLICK_Y=84`、`WHALE3D_CLICK_HEAD_AT=0.8`、不设 `WHALE3D_WAVE_AUTO`、`--duration=2.6 --fixed-dt=1/30`：exit 0，`ticks=77 elapsed=2.5667`；日志时序为 `HARNESS click down at t=0.833` → `pick: joint=J_Sec_Hair1_01 dist=3.196 kind=head` → `Wave: triggered by head pat` → `Wave: chain RightArm ready target=(-0.201,1.701,0.081)` → `Wave: finger chains 4/4 ready`；帧 58 trace `wave_left=0.40 hand=1 (-0.291,0.839) pos=1 (-0.201,1.701,0.081) elbow=(-0.291,1.520,0.009) spring0=1 (0.087,0.053)`。抓帧 `build/route_b/v266_click84_f58.ppm`（PNG 同前缀）可见右臂上抬、腕贴头饰左缘、四指收拢。报告 `build/route_b/v266_click_report.txt`，日志 `v266_click84.log` / `v266_click.log`。

**边界.** 这是壳内 SDL 事件队列注入，验证了 `pickJoint → head 分类 → waveUntil → IK/手指` 的真实点击处理分支；仍**不是**真实桌面上 OS 级可见窗口的鼠标 E2E。最新合集仍为 `whale3d-shell-v248-v263-cumulative.patch`。下一节号 280。
"""
s = io.open(p, encoding="utf-8").read()
if "## 279. v266 点击命中" not in s:
    s = s.rstrip("\n") + "\n\n" + sec
    io.open(p, "w", encoding="utf-8", newline="\n").write(s)
    print("appended", s.count("\n")+1)
else: print("already")
