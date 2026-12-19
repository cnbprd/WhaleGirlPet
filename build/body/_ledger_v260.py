import io
p = r"F:\WhaleGirlPet\docs\b1-v22-audit-20261216\README.md"
sec = r"""## 273. v260 补丁索引补充验证证据与真实窗口 E2E 待办（2026-12-20）

**改动.** 更新 `docs/patches/README.md`，新增「已验证证据（临时副本，私有仓只读）」与「待授权后才能做（真实私有仓）」两节，汇总：编译、2.2 s pat 实跑、trace、IK probe 5/5、LookAt Head 别名、20 s 重复 pat 10 轮长跑（fps 28.5–30.3，ticks=599），并明确 harness 专用环境变量不属于补丁；列出应用补丁→真实桌面鼠标摸头 E2E→长时窗口 soak/安装包待授权步骤。无代码/资产改动，私有仓仍 29 行只读未动。下一节号 274。
"""
s = io.open(p, encoding="utf-8").read()
if "## 273. v260 补丁索引补充" not in s:
    s = s.rstrip("\n") + "\n\n" + sec
    io.open(p, "w", encoding="utf-8", newline="\n").write(s)
    print("appended", s.count("\n")+1)
else: print("already")
