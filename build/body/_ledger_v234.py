import io
p = r"F:\WhaleGirlPet\docs\b1-v22-audit-20261216\README.md"
sec = r"""## 248. 候选发布说明 v234 — 3.4.3-maid-v218（生产 AppId 本地候选）文档落盘（2026-12-19）

**内容.** 新增 `docs/release-3.4.3-maid-v218.md`：面向生产 AppId（`WhaleGirlPet3D`）本地候选包的发布说明，包含产物大小/哈希（exe 12,093,143 B SHA256 `2915d341…e5fe59`；canonical wgm `0ef77d6a…e52975`；壳 `2e32c29f…c5e219f`）、`Get-AuthenticodeSignature` 为 `NotSigned`、版本内容、验证证据表（含 v232 长序列与 v230 推点模拟结论）、已知限制与“发布前仍需人工确认”4 项（正式版本号、是否上传 pre-release、B 类素材、私有仓壳改动）。

**边界.** 文中明确标注本包为本地候选构建，未上传 GitHub、未对外发布；资产仍为 v218，未改代码/资产；文档数字均取自台账节 232–247。本轮 docs-only。

**遗留.** 发布前 4 项人工确认未变。下一节号 249。
"""
s = io.open(p, encoding="utf-8").read()
if "## 248. 候选发布说明 v234" not in s:
    s = s.rstrip("\n") + "\n\n" + sec
    io.open(p, "w", encoding="utf-8", newline="\n").write(s)
    print("appended, lines", s.count("\n")+1)
else:
    print("already present")
