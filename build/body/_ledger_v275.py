import io
p = r"F:\WhaleGirlPet\docs\b1-v22-audit-20261216\README.md"
sec = r"""## 288. v275 补丁索引回填 v271–v274 证据并记录私有仓只读 check（2026-12-20）

**改动.** `docs/patches/README.md`：验证口径补记对私有仓只读 `git -C F:\whale3d\WhaleGirl3DEngine apply --check ...whale3d-shell-v248-v270-cumulative.patch` 返回 0、且 `hosts/win-shell/main.cpp` 工作树状态为空；已验证证据追加 v271 横向边界与 v272–v274 chibi 跨模型复核。未写入私有仓，无代码改动。下一节号 289。
"""
s = io.open(p, encoding="utf-8").read()
if "## 288. v275" not in s:
    s = s.rstrip("\n") + "\n\n" + sec
    io.open(p, "w", encoding="utf-8", newline="\n").write(s)
    print("appended", s.count("\n")+1)
else: print("already")
