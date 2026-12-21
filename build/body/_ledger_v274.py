import io
p = r"F:\WhaleGirlPet\docs\b1-v22-audit-20261216\README.md"
sec = r"""## 287. v274 chibi v47 连续 10 次点击摸头长跑（16.5 s）— 10/10 抬起右臂，指骨缺失每次仅记一条、不刷屏不崩溃（2026-12-20）

**场景.** `shellbuild_fallbackrep`（v270 兜底 + `WHALE3D_CLICK_REPEAT_INTERVAL` harness，x 默认 210）加载 `whale_girl_chibi_v47.wgm`，`WHALE3D_CLICK_Y=100`、`WHALE3D_CLICK_HEAD_AT=0.8`、`WHALE3D_CLICK_REPEAT_INTERVAL=1.6`、`--duration=16.5 --fixed-dt=1/30`、隐藏窗口。

**结果.** exit 0，`ticks=494 elapsed=16.4667`；统计 `clicks=10`、`Head(proximity)=10`、`kind=head=10`、`triggered by head pat=10`、`UpperArm.R ready=10`、`finger frame unavailable=10`、`no usable=0`。每次 pat 仅输出一条 `finger frame unavailable`（非逐帧刷屏）；目标随头部微晃在 `(0.168/0.170, 1.570, 0.102/0.078)` 交替；10 轮无崩溃。日志 `build/route_b/v274_chibi_rep.log`、报告 `build/route_b/v274_chibi_rep_report.txt`（日志未入库）。无代码改动，v270 补丁/合集不变；仍为隐藏窗口合成点击，非真实桌面可见窗口 E2E。下一节号 288。
"""
s = io.open(p, encoding="utf-8").read()
if "## 287. v274" not in s:
    s = s.rstrip("\n") + "\n\n" + sec
    io.open(p, "w", encoding="utf-8", newline="\n").write(s)
    print("appended", s.count("\n")+1)
else: print("already")
