import io
p = r"F:\WhaleGirlPet\docs\b1-v22-audit-20261216\README.md"
sec = r"""## 257. v244 极端尾摆 × 头发 — 尾×发交叉统计与合并渲染（2026-12-20）

**目的.** v243 发现 `spine_X_-30 + Tail01_X_+40` 时尾鳍抬到肩背高度、会进入头发空间。本轮补尾 m4p0 × 头发 m5p0 后侧子集（y 0.55–1.75、z<0.28、|x|<0.50；35,624 tri / 26,809 v）的交叉统计，并渲染衣片+围裙+头发+尾的合并 z-buffer 图（hide skin）。

**交叉数据（`build/route_b/v244_tail_hair_report.txt`；括号为相对 rest 10 对的新增）.**

| 场景 | 尾×发交叉 | 尾位移 | 发位移 |
|---|---|---|---|
| rest | 10（+0） | 0.0 mm | 0.0 mm |
| Tail01_X_+15 | 10（+0） | 185.8 mm | 0.0 mm |
| Tail01_X_+30 | 58（+48） | 368.4 mm | 0.0 mm |
| Tail01_X_+40 | 48（+38） | 486.8 mm | 0.0 mm |
| spine_X_-15 | 106（+106） | 0.0 mm | 172.1 mm |
| spine_X_-15 + Tail01_X_+10 | 106（+106） | 124.0 mm | 172.1 mm |
| spine_X_-30 | 214（+214） | 0.0 mm | 341.2 mm |
| spine_X_-30 + Tail01_X_+40 | 214（+214） | 486.8 mm | 341.2 mm |

**目视（`build/route_b/v244_visible_sheets/v244_tail_hair_sheet.png`）.** rest 尾鳍在背后与发尾相邻；`Tail01_X_+40` 侧视尾鳍上抬并压到上背/发片所在高度，合并渲染中青蓝尾鳍明显覆盖在头发/背部区域前方；`spine_X_-30 + Tail01_X_+40` 尾鳍同样抬到肩背并贴住发片。未看到从正面穿出，但侧视遮挡/交叉已明显。

**解读.** 尾单独上甩 >15°（+X）开始撞发（+30° 48 对、+40° 38 对，非单调）；脊椎后仰会把头发向后背方向带、同时衣片/发片靠近静置的尾，交叉升到 106（−15°）/214（−30°）。这与 v241 的尾×衣片方向一致：**脊椎后仰是尾相关穿模的共同放大器**。后续若加运行时约束，优先限制脊椎后仰与尾 +X 上甩的叠加；本轮仍为离线 LBS，未改资产/引擎/私有仓。下一节号 258。
"""
s = io.open(p, encoding="utf-8").read()
if "## 257. v244 极端尾摆 × 头发" not in s:
    s = s.rstrip("\n") + "\n\n" + sec
    io.open(p, "w", encoding="utf-8", newline="\n").write(s)
    print("appended, lines", s.count("\n")+1)
else:
    print("already present")
