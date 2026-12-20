import io
p=r"F:\WhaleGirlPet\docs\b1-v22-audit-20261216\README.md"
sec=r"""## 296. v283 非对称兜底修正后的抓帧复核 — adult 头饰摸头姿态、chibi y=100 抬臂、chibi y=205 不触发（2026-12-20）

用 `shellbuild_fallbackh`（含 v263 + 非对称 v270，隐藏窗口 + 0.8 s 合成点击）重抓 2.5 s 三组帧（f1/f20/f58）：adult v218 `(210,60)` 日志 `Head(proximity) kind=head` → `triggered` → `RightArm ready target=(-0.201,1.701,0.081)` → `finger chains 4/4 ready`，帧 58 右手落在头饰左缘（4× 手部裁图可见手指贴在头饰上、袖口位于脸左上方）；chibi v47 `(210,100)` `Head(proximity)` → `triggered` → `UpperArm.R ready target=(0.168,1.570,0.102)` → `finger frame unavailable`，帧 58 可见右侧手臂抬至头侧；chibi v47 `(210,205)` 日志无 `pick:`/`triggered`/`ready`（全程 `wave_left=-1/-2/-3`），帧 58 与 f1 同为垂臂站姿，确认胸/围裙缝隙不再误触发。拼图 `build/route_b/v283_contact_sheet.png`，局部图 `v283_adult60_zoom.png`、`v283_adult60_hand4x.png`、`v283_chibi100_zoom.png`，报告 `build/route_b/v283_visual_report.txt`（原始 PPM/日志未入库）。
"""
s=io.open(p,encoding="utf-8").read()
if "## 296. v283" not in s:
    io.open(p,"w",encoding="utf-8",newline="\n").write(s.rstrip("\n")+"\n\n"+sec)
    print("ledger appended")
else: print("already")
