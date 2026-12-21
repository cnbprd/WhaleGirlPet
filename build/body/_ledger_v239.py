import io
p = r"F:\WhaleGirlPet\docs\b1-v22-audit-20261216\README.md"
sec = r"""## 253. 发布资产下载补验 v239 — `v3.4.3-test` 三资产全部完成下载对账（2026-12-20）

**背景.** 节 251 的匿名审计中 zip 下载校验通过，但 exe 因本机到 GitHub CDN 的 connect timeout / recv reset 未下完。本轮补测。

**结果.**

| 资产 | 方式 | 大小 | 实算 SHA256 | 对账 |
|---|---|---|---|---|
| `whale3d-maid-v218-dev.zip` | 匿名 `curl`（节 251） | 11,893,878 B | `0e2eb5470700f7b4ce186512b752f452f470f591a183fe6f84613adbfb2bdfd3` | = API digest |
| `WhaleGirlPet-Setup-3.4.3-maid-v218.exe.sha256` | 匿名 `curl --http1.1` | 106 B | `a77e138e8f870598017639257ae60b01dd1518bf530588a801b9b2f3390616ee` | = API digest |
| `WhaleGirlPet-Setup-3.4.3-maid-v218.exe` | 匿名 `curl` 仍失败；改用 `gh release download v3.4.3-test -p ...`（带认证走 GitHub API），exit 0 | 12,093,143 B | `2915d341f9a8ffa0aba1c1ed7e98aeb326fc01e3be936a864bfd62aec5e3fe59` | = 本地 / `.sha256` / API digest |

**结论.** `v3.4.3-test` 的 3 个发布资产全部完成实际下载与 SHA256 对账，一致。exe 走认证通道可下完，匿名通道失败仍归因本机网络对 CDN 大文件的连接重置，不是发布资产损坏。临时下载目录已清理；本轮仅追加台账（docs-only）。下一节号 254。
"""
s = io.open(p, encoding="utf-8").read()
if "## 253. 发布资产下载补验 v239" not in s:
    s = s.rstrip("\n") + "\n\n" + sec
    io.open(p, "w", encoding="utf-8", newline="\n").write(s)
    print("appended, lines", s.count("\n")+1)
else:
    print("already present")
