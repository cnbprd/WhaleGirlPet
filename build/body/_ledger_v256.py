import io
p = r"F:\WhaleGirlPet\docs\b1-v22-audit-20261216\README.md"
sec = r"""## 269. v256 补丁合集与索引 — 4 条补丁一次应用，结果与逐条应用逐字节一致（2026-12-20）

**产出.** 新增 `docs/patches/whale3d-shell-v248-v255-cumulative.patch`（8,919 B，SHA256 `f0c22ed0134cc66d9209e038281f18b12c2e7965719980dd05394ae0a4731d9e`；`git apply --stat` 1 file changed / 90 insertions(+)/4 deletions(-)），并新增 `docs/patches/README.md` 索引（补丁表、逐条/合集应用命令、验证口径）。私有仓始终只读。

**只读预检与等价性.** `git -C F:\whale3d\WhaleGirl3DEngine apply --check docs/patches/whale3d-shell-v248-v255-cumulative.patch` 返回 0；预检前后 `git status --porcelain` 均 29 行。临时目录对私有基线 `main.cpp` 副本应用合集后文件 SHA256 `9A9E9FB3B6E62208D55C6F1BDBC446EA1C52F8C49C8C9D03E7847CC5AA1960F1`，与 v248→v251→v254→v255 顺序应用结果逐字节一致（`build/route_b/v256_patch_bundle_report.txt`）。

**边界.** 合集只覆盖 `hosts/win-shell/main.cpp` 的手势链端骨、pat 右手 4 指 IK、trace 骨名、IK probe 候选四件事；不含临时 harness 钩子（hidden/auto-wave）、不改资产/私有引擎，也未生成新安装包。下一节号 270。
"""
s = io.open(p, encoding="utf-8").read()
if "## 269. v256 补丁合集与索引" not in s:
    s = s.rstrip("\n") + "\n\n" + sec
    io.open(p, "w", encoding="utf-8", newline="\n").write(s)
    print("appended", s.count("\n")+1)
else: print("already")
