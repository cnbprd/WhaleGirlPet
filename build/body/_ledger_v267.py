import io
p = r"F:\WhaleGirlPet\docs\b1-v22-audit-20261216\README.md"
sec = r"""## 280. v267 补丁索引同步 v265/v266 证据并修正待办目标值（2026-12-20）

**改动.** `docs/patches/README.md`：验证口径引用台账节补到 277/278/279；已验证证据追加 v265 3/4 视角复核与 v266 点击命中触发摸头两条；真实窗口待办里的手位目标从旧值 `y≈1.649` 改为 `y≈1.70`（v263 目标）。无代码/补丁改动，私有仓未动。下一节号 281。
"""
s = io.open(p, encoding="utf-8").read()
if "## 280. v267" not in s:
    s = s.rstrip("\n") + "\n\n" + sec
    io.open(p, "w", encoding="utf-8", newline="\n").write(s)
    print("appended", s.count("\n")+1)
else: print("already")
