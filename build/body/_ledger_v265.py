import io
p = r"F:\WhaleGirlPet\docs\b1-v22-audit-20261216\README.md"
sec = r"""## 278. v265 v263 摸头姿态 3/4 视角复核 — 右前 35° 手落在头饰上（2026-12-20）

**场景.** 用 `shellbuild_soak263h`（v263 源码 + hidden/auto-wave/capture 钩子）在隐藏窗口下跑 `--duration=2.2 --fixed-dt=1/30 --model v218`、`WHALE3D_WAVE_AUTO=1`，分别设 `WHALE3D_CAM_YAW=35` 与 `-35` 抓帧 20/58；两轮 exit 0（`build/route_b/v265_views_report.txt`、原始日志 `build/route_b/v265_yawp35.log` / `v265_yawm35.log` 未入库）。

**观察（`build/route_b/v265_pat_views.png`，左 front / 中 yaw+35 / 右 yaw−35）.** 正面：右臂抬起、腕在头饰左缘、四指收拢在头饰上方；`yaw=-35`（相机看角色右侧）：手清晰落在头饰/头发左上方，轮廓读作摸头；`yaw=+35`（相机看角色左侧）：可见抬起的上臂，手被头/头发遮挡在远侧，与手在头右侧一致。未见手穿入脸部；手指与头饰边缘轻微重叠属接触贴合。v265 无需新补丁，最新合集仍为 `whale3d-shell-v248-v263-cumulative.patch`。私有仓 `main.cpp` 未动。下一节号 279。
"""
s = io.open(p, encoding="utf-8").read()
if "## 278. v265 v263 摸头姿态 3/4 视角复核" not in s:
    s = s.rstrip("\n") + "\n\n" + sec
    io.open(p, "w", encoding="utf-8", newline="\n").write(s)
    print("appended", s.count("\n")+1)
else: print("already")
