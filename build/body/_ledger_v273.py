import io
p = r"F:\WhaleGirlPet\docs\b1-v22-audit-20261216\README.md"
sec = r"""## 286. v273 chibi v47 纵向点击命中图 — 兜底热区仅接管 y=90–120，胸/腰/胯仍判 body，上方空白不误触（2026-12-20）

**场景.** `shellbuild_fallbackh`（含 v270 兜底 + `WHALE3D_CLICK_X/Y` harness）加载 `whale_girl_chibi_v47.wgm`，`x=210`、`WHALE3D_CLICK_HEAD_AT=0.6`、`--duration=1.6 --fixed-dt=1/30`、隐藏窗口；Head 投影 NDC `(-0.017,0.476)`。

| y | 命中 | 分类 | 触发 |
|---|---|---|---|
| 20 / 40 / 60 / 70 / 80 | 无命中 | - | 0 |
| 90 / 100 / 120 | `Head(proximity)` | head | 1 |
| 140 / 150 / 160 | `Head`（关节） | head | 1 |
| 180 / 200 | `Neck` | head | 1 |
| 220 | `Chest` | body | 0 |
| 260 | `Spine` | body | 0 |
| 300 | `Hips` | body | 0 |

**结论.** chibi 上 v270 兜底只在 `y=90–120` 接管（原 `pickJoint` 在此段漏命中），`y=140–160` 回到 Head 关节、`180–200` 为 Neck（按既有规则算 head），`220+` 的胸/腰/胯均判 body 不触发；`y≤80` 空白/头顶上方不误触。全部 exit 0；报告 `build/route_b/v273_chibi_hmap_report.txt`，日志 `v273_chibi_y*.log` 未入库。无代码改动，v270 补丁/合集不变；仍为隐藏窗口合成点击。下一节号 287。
"""
s = io.open(p, encoding="utf-8").read()
if "## 286. v273" not in s:
    s = s.rstrip("\n") + "\n\n" + sec
    io.open(p, "w", encoding="utf-8", newline="\n").write(s)
    print("appended", s.count("\n")+1)
else: print("already")
