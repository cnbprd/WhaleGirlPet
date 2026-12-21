import io
p = r"F:\WhaleGirlPet\docs\b1-v22-audit-20261216\README.md"
sec = r"""## 293. v280 逐条 7 补丁 vs v248–v270 合集等价复核 — 结果文件 SHA256 完全一致（2026-12-20）

**做法.** 复制私有基线 `hosts/win-shell/main.cpp` 到 `build/route_b/applycheck_seq270`，按顺序应用 v248→v251→v254→v255→v262→v263→v270，7 个补丁全部 `rc=0`。结果文件 SHA256 `4EE70105313B302BB8A11FAB57E58AB8EA45B003A6E7A49F28C4189D270043D2`，与 `applycheck_v270b`（直接应用 `whale3d-shell-v248-v270-cumulative.patch`）的结果文件 SHA256 完全相同（`identical=True`）。`docs/patches/README.md` 验证口径已更新。报告 `build/route_b/v280_seq_vs_cum.txt`。无代码/补丁改动，私有仓未动。下一节号 294。
"""
s = io.open(p, encoding="utf-8").read()
if "## 293. v280" not in s:
    s = s.rstrip("\n") + "\n\n" + sec
    io.open(p, "w", encoding="utf-8", newline="\n").write(s)
    print("appended", s.count("\n")+1)
else: print("already")
