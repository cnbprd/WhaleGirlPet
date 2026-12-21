import io
p = r"F:\WhaleGirlPet\docs\b1-v22-audit-20261216\README.md"
sec = r"""## 251. 发布后公开审计 v237 — 匿名 API/页面可达、release 正文无私有路径、zip 匿名下载校验一致（2026-12-19）

**检查项与结果.**

| 检查 | 结果 |
|---|---|
| 匿名 GitHub API（无 auth，`api.github.com/repos/cnbprd/WhaleGirlPet/releases/tags/v3.4.3-test`） | OK：`draft=False`、`prerelease=True`、`tag_name=v3.4.3-test`、`published_at=2026-12-19T15:57:15Z`、assets=3 |
| API 资产 digest | exe `2915d341…e5fe59`、sha256 侧车 `a77e138e…0616ee`、zip `0e2eb547…2bdfd3`，均与本地实算一致 |
| release 正文隐私扫描 | `body_len=3231`，无 `F:\` / `whale3d\` / `C:\Users` 等本地/私有路径；仅引用公开台账节号 |
| release 页面匿名访问 | HTTP 200，154,978 B |
| 匿名下载 zip | 11,893,878 B 下载完成，实算 SHA256 `0e2eb547…2bdfd3` 与 API digest 一致 |
| 匿名下载 exe | 本次网络到 `github.com:443` 多次 connect timeout / recv reset，未完成下载（zip 同一轮先成功）；属本机到 GitHub CDN 的瞬时网络问题，不据此判定发布异常；API 侧 digest 与本地一致 |
| tag 指向 | `git ls-remote origin refs/tags/v3.4.3-test` → `073d8d6b2abd2afdb4bc794aad19325f9c398452` |

**结论.** 公开 Pre-release 对外可见、正文无私有路径泄漏、资产哈希可对账；未改动代码或资产，仅追加台账（docs-only）。下一节号 252。
"""
s = io.open(p, encoding="utf-8").read()
if "## 251. 发布后公开审计 v237" not in s:
    s = s.rstrip("\n") + "\n\n" + sec
    io.open(p, "w", encoding="utf-8", newline="\n").write(s)
    print("appended, lines", s.count("\n")+1)
else:
    print("already present")
