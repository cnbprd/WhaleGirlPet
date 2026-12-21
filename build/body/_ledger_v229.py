import io
p = r"F:\WhaleGirlPet\docs\b1-v22-audit-20261216\README.md"
sec = r"""## 243. 远端同步核对 v229 — v222–v228 产出全部已推送且工作区无遗留（2026-12-19）

**操作.** `git fetch origin` 后核对 `HEAD == origin/feat/v3.3-observe`（`5096b6e5f7e7eb17bf4139a0e702b35f2619b3ec`），并用 `git ls-tree -r origin/feat/v3.3-observe` 逐项确认最近几轮产物都在远端树中：`_ledger_v228.py`、`docs/release-3.4.3-maid-v218-dev.md`、`_release_qa_v227.py`、`v227_release_qa_report.txt`、`_probe_v226_contact.py`、`v226_hair_contact_report.txt`、`_check_v225_scan.py`、`v225_drag_scan_report.txt`、`extreme_joint_export.cpp`、`_check_v224_extreme.py`、`v224_extreme_penetration_report.txt`、`_ledger_v223.py`、`v223_reltoon_sheet.png`、`_ledger_v222.py`、`v222_outline_sheet.png`。

**结果.**
- HEAD 与 upstream 一致（`5096b6e`），15/15 项均在 `origin/feat/v3.3-observe` 树内，无漏推。
- `git status --porcelain` 针对 v222–v228 相关文件的匹配数为 0（工作区只剩此前既有的 140 项噪声，如 `v173_skirti.*`、历史未跟踪图与目录，本轮未触碰）。
- 无资产/代码改动；docs-only。下一节号 244。
"""
s = io.open(p, encoding="utf-8").read()
if "## 243. 远端同步核对 v229" not in s:
    s = s.rstrip("\n") + "\n\n" + sec
    io.open(p, "w", encoding="utf-8", newline="\n").write(s)
    print("appended, lines", s.count("\n")+1)
else:
    print("already present")