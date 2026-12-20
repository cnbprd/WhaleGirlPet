import io
p=r"F:\WhaleGirlPet\docs\b1-v22-audit-20261216\README.md"
sec=r"""## 297. v284 右手四指 IK 定量复核 — 摸头时四指弯曲 70.5°–93.2°，松手后回到 160° 静止角（2026-12-20）

在隐藏 harness（`shellsrc_fallbackh` / `shellsrc_fallbackrep`，仅 QA 环境变量 `WHALE3D_FINGER_TRACE=1`，不属于任何补丁）中采样 `J_Bip_R_{Index,Middle,Ring,Little}{1,2,3}` 关节坐标，按 `bend = angle(k−m, tip−m)` 与 `chord = |tip−k|` 量化四指姿态：

| 手指 | 静止 bend / chord | 单次摸头 bend（Δ）/ chord | 释放后 bend Δ / chord Δ | 0.4 s 连点 6 次 bend（Δ）/ chord | 连点释放后 bend Δ |
|---|---|---|---|---|---|
| Index | 160.0° / 32.8 mm | 67.8°（−92.2°）/ 21.5 mm（65.7%） | +0.1° / +0.1 mm | 66.8°（−93.2°）/ 21.4 mm（65.2%） | +0.0° |
| Middle | 159.8° / 36.1 mm | 71.4°（−88.4°）/ 24.4 mm（67.7%） | +0.6° / +0.1 mm | 71.2°（−88.6°）/ 24.3 mm（67.5%） | +0.1° |
| Ring | 160.0° / 34.3 mm | 76.6°（−83.4°）/ 24.0 mm（70.0%） | −0.2° / −0.1 mm | 76.8°（−83.2°）/ 24.1 mm（70.4%） | +0.2° |
| Little | 159.9° / 29.5 mm | 86.3°（−73.6°）/ 22.3 mm（75.4%） | +0.2° / +0.1 mm | 89.4°（−70.5°）/ 22.7 mm（76.8%） | +0.2° |

- 单次：adult v218 `(210,60)` 0.8 s 点击、4.5 s 采样（日志 `build/route_b/v284_fingertrace_adult.log`）：静止（t=0）→ 摸头保持（t=2.0，四指链于 t≈1.1 安装）→ 释放后（t=4.0）。四指 `pat_*` 链弯曲角均减小 73.6°–92.2°（即显著收拢），松手后 4 指弯曲角与弦长恢复到静止值（误差 ≤0.6° / ≤0.1 mm）。
- 连续点击：adult `(210,60)` 0.8 s 起每 0.4 s 点击至 2.8 s（6 次点击），日志 `HARNESS click down`=6、`triggered by head pat`=6、`RightArm ready`=1、`finger chains 4/4 ready`=1（链复用无重复安装）；摸头保持期间四指持续收拢（t=2.47），3.0 s 停止续点后于 4.5 s 释放淡出、5.97 s 四指回到静止角（Δ≤0.2°）。
- 汇总数据 `build/route_b/v284_fingertrace_summary.json`；解析脚本 `build/body/_v284_parse2.py`。结论：v251 四指 IK 在非对称 v270 壳实收的 0.97 版本上姿态与释放回弹均闭合，无残留变形。
"""
s=io.open(p,encoding="utf-8").read()
if "## 297. v284" not in s:
    io.open(p,"w",encoding="utf-8",newline="\n").write(s.rstrip("\n")+"\n\n"+sec)
    print("ledger appended")
else: print("already")
