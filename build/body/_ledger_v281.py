import io
p = r"F:\WhaleGirlPet\docs\b1-v22-audit-20261216\README.md"
sec = r"""## 294. v281 补丁索引新增真实窗口 E2E 快速坐标表（2026-12-20）

**改动.** `docs/patches/README.md` 增加“真实可见窗口 E2E 快速坐标（420×620 客户区，x=210）”表：adult v218 `(210,60)` 头饰兜底、`(210,84)` 头发/脸（含目标手位与释放归位 trace 预期）、`(210,150)` 衣领 body；chibi v47 `(210,100)` 头/脸（`UpperArm.R ready` + 每轮一次 finger 提示）、`(210,220)` 胸部 body。并注明坐标为 420×620 客户区像素、缩放时同比例换算。仅文档更新，无代码/补丁改动，私有仓未动。下一节号 295。
"""
s = io.open(p, encoding="utf-8").read()
if "## 294. v281" not in s:
    s = s.rstrip("\n") + "\n\n" + sec
    io.open(p, "w", encoding="utf-8", newline="\n").write(s)
    print("appended", s.count("\n")+1)
else: print("already")
