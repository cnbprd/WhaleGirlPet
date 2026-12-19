import io
p = r"F:\WhaleGirlPet\docs\b1-v22-audit-20261216\README.md"
sec = r"""## 246. 稳定性复验 v232 — 1200 帧 idle/walk 连跑（v218 + win-shell-0131，headless）（2026-12-19）

**目的.** 此前性能验收只跑了 60 帧 ×5 次；本轮用 `--frames=1200 --fixed-dt=0.016`（每 clip 约 19.2 s 模拟时长）连跑 idle / walk，确认长序列下帧耗时、hitch 与内存不漂移。结果 `build/route_b/v232_soak_{idle,walk}.json`。

| clip | 帧数 | 实跑 fps | p50 / p95 / p99 ms | hitch | update / render ms | RSS | exit |
|---|---|---|---|---|---|---|---|
| idle | 1200 | 518.73 | 1.14 / 2.08 / 2.74 | 1 | 0.12 / 0.05 | 194.9 MB | 0 |
| walk | 1200 | 563.14 | 1.10 / 1.80 / 2.21 | 1 | 0.12 / 0.04 | 194.8 MB | 0 |

**说明/限制.** headless 无窗口提交与透明分层合成（fps 远高于有窗 66–75 fps 属预期，衡量的是更新+蒙皮+readback 成本）；RSS 与此前 60 帧 5 轮（194.7–198.7 MB）同量级无增长，hitch 均仅 1 次（应为首帧预热）。未做真实桌面窗口长时间 soak。资产/代码无改动；docs-only。下一节号 247。
"""
s = io.open(p, encoding="utf-8").read()
if "## 246. 稳定性复验 v232" not in s:
    s = s.rstrip("\n") + "\n\n" + sec
    io.open(p, "w", encoding="utf-8", newline="\n").write(s)
    print("appended, lines", s.count("\n")+1)
else:
    print("already present")
