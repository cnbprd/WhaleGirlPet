import io
p = r"F:\WhaleGirlPet\docs\b1-v22-audit-20261216\README.md"
sec = r"""## 252. 文档同步 v238 — README / CHANGELOG 补齐 `v3.4.3-test` 预发布下载入口与已知限制（2026-12-20）

**改动（docs-only）.**

- `README.md`：
  - 顶部“项目状态”从 2026-11-30 的“3D 分支未打 tag、未发 Release”更新为 2026-12-20 状态：GitHub Latest 仍是 `v3.2.0-sprite`，3D 女仆主线已以 Pre-release `v3.4.3-test`（2026-12-19，v218 基线，未签名）公开测试发布，并链接 `docs/release-3.4.3-maid-v218.md`。
  - “下载”区新增“3D 女仆预发布（推荐测试）”表：`WhaleGirlPet-Setup-3.4.3-maid-v218.exe`、`.sha256`（附应有 SHA256）、`whale3d-maid-v218-dev.zip`，并保留 `v3.2.0-sprite` 为“当前 Latest 稳定公开版”。
  - “快速开始 · 方式一”同步说明最新预发布为 `v3.4.3-test`、Latest 仍为 `v3.2.0-sprite`，文件表增加预发布安装包与便携包两行。
  - “当前 3D 主线”段首注明能力表是 `v3.2.0-sprite` 概览，新主线为 `v3.4.3-test`（188 joints / 36 springs / 119,661 tris），并指向发布说明。
  - “更新日志”段尾同步 Current Latest / 最新预发布口径。
- `CHANGELOG.md`：顶部新增 `2026-12-19：v3.4.3-test 3D 女仆预发布` 条目，记录安装包大小/SHA256、v218 放松手势、亮色 2-band Toon、UDP 四情绪、硬约束、验收结果、已知限制与发布后公开审计。

**核对.** 未改任何代码或资产；未改 Latest 指向与 `v3.4.3-test` 预发布状态；README 中 `v3.2.0-sprite 是当前公开版` / `未打 tag、未发 Release` 等过期表述已清除。下一节号 253。
"""
s = io.open(p, encoding="utf-8").read()
if "## 252. 文档同步 v238" not in s:
    s = s.rstrip("\n") + "\n\n" + sec
    io.open(p, "w", encoding="utf-8", newline="\n").write(s)
    print("appended, lines", s.count("\n")+1)
else:
    print("already present")
