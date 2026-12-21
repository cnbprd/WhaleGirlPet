import io
p = r"F:\WhaleGirlPet\docs\b1-v22-audit-20261216\README.md"
sec = r"""## 292. v279 补丁索引完整性审计 — 11 个 `.patch` 哈希/大小全部对上，补登记遗漏的 v248–v262 旧合集（2026-12-20）

**审计.** 对 `docs/patches/*.patch` 共 11 个文件计算大小与 SHA256，与 `docs/patches/README.md` 清单核对：v248(633 B / `2c1d99fb…bacc6`)、v251(6,901 B / `e8dbafa6…2c985`)、v254(1,028 B / `ca82d881…ae3a1`)、v255(957 B / `37826a77…170c3f`)、v262(1,785 B / `d8af00f4…69e6d0`)、v263(1,181 B / `226c9d47…18269`)、v270(2,500 B / `c02741b8…4b02e`)、合集 v255(8,919 B / `f0c22ed0…731d9e`)、合集 v263(10,297 B / `fd8af19d…f5e3b`)、合集 v270(12,428 B / `7194dc21…ea229`) 均一致；发现旧合集 `whale3d-shell-v248-v262-cumulative.patch`（9,277 B / `09ccd52a21f71e74def5001d075e21f8ccf14ed07ded46ba4bc97695d86e310f`，5 条 v248→v251→v254→v255→v262）在表里漏列，已补一行“合集（历史）”。无补丁内容改动、无代码改动；报告 `build/route_b/v279_patch_index_audit.txt`。下一节号 293。
"""
s = io.open(p, encoding="utf-8").read()
if "## 292. v279" not in s:
    s = s.rstrip("\n") + "\n\n" + sec
    io.open(p, "w", encoding="utf-8", newline="\n").write(s)
    print("appended", s.count("\n")+1)
else: print("already")
