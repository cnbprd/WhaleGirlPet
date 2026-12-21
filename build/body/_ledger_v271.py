import io
p = r"F:\WhaleGirlPet\docs\b1-v22-audit-20261216\README.md"
sec = r"""## 284. v271 v270 兜底热区横向边界复测 — 头饰顶 y=60 命中带 x=170–240，y=135 两侧为发丝/肩饰关节球交替（2026-12-20）

**场景.** 把临时 harness `shellsrc_fallbackh` 的点击坐标扩展为 `WHALE3D_CLICK_X` / `WHALE3D_CLICK_Y`（仅 harness，不属于补丁），`shellbuild_fallbackh` 重编 0；`clickAt=0.6`、`--duration=1.7 --fixed-dt=1/30`、隐藏窗口、Head 投影 NDC `(-0.017,0.599)`。

**y=60（头饰顶部）横向扫描.** `x=120/140/160` 无命中不触发；`x=170,180,190,210,230,240` 全部 `Head(proximity) kind=head` 并触发摸头；`x=250/260/280` 无命中不触发。观察到的有效带为 `x=170–240`（宽 70 px，基本落在 420 宽窗口中央头饰区域），带外不误触。

**y=135（脸下缘/侧发/肩饰高度）横向扫描.** `x=120` 无命中；`x=140/160` 命中 `J_Sec_Hair3_12_end` / `J_Sec_Hair3_12`（head，触发）；`x=180` 命中 `J_Sec_R_ShoulderRuffle_01`（body，不触发）；`x=200/220` 命中 `J_Sec_Hair3_04_end` / `J_Sec_Hair3_03_end`（head，触发）；`x=240` 命中 `J_Sec_L_ShoulderRuffle_02`（body，不触发）；`x=260` 命中 `J_Sec_Hair3_13_end`（head，触发）；`x=280/300` 无命中。此处均为原有 `pickJoint` 关节球命中，兜底未接管；两侧发丝与肩饰按关节球交替属既有行为，不计入 v270 回归。全部运行 exit 0；报告 `build/route_b/v271_hscan_report.txt`，日志 `v271_y{60,135}_x*.log` 未入库。无代码改动，v270 补丁/合集不变。下一节号 285。
"""
s = io.open(p, encoding="utf-8").read()
if "## 284. v271" not in s:
    s = s.rstrip("\n") + "\n\n" + sec
    io.open(p, "w", encoding="utf-8", newline="\n").write(s)
    print("appended", s.count("\n")+1)
else: print("already")
