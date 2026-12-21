import io
p = r"F:\WhaleGirlPet\docs\b1-v22-audit-20261216\README.md"
sec = r"""## 250. 正式公开 v236 — GitHub Pre-release `v3.4.3-test` 已发布（3 资产 + 校验摘要一致 + 说明同步）（2026-12-19）

**操作.** 在用户连续“继续”指令下，把草稿 `v3.4.3-test` 发布为 Pre-release：`gh release edit v3.4.3-test --draft=false --prerelease`（exit=0）；随后把 `docs/release-3.4.3-maid-v218.md` 顶部状态与第 5 节从“未发布/待确认”更新为“已作为 GitHub Pre-release 发布”，并用 `gh release edit v3.4.3-test --notes-file docs/release-3.4.3-maid-v218.md` 同步到 release 正文（避免正文仍写“未上传”）。

**核对（`gh release view v3.4.3-test` + 本地哈希）.**

| 项 | 结果 |
|---|---|
| 名称 / tag | `鲸鱼娘桌宠 v3.4.3-test（女仆 3D · 放松手势）` / `v3.4.3-test`（tag 指向 `073d8d6b2abd2afdb4bc794aad19325f9c398452`） |
| 状态 | `isDraft=false`，`isPrerelease=true`，`publishedAt=2026-12-19T15:57:15Z` |
| URL | https://github.com/cnbprd/WhaleGirlPet/releases/tag/v3.4.3-test |
| 资产 1 | `WhaleGirlPet-Setup-3.4.3-maid-v218.exe` 12,093,143 B，GitHub digest `sha256:2915d341f9a8ffa0aba1c1ed7e98aeb326fc01e3be936a864bfd62aec5e3fe59`（= 本地/侧车一致） |
| 资产 2 | `WhaleGirlPet-Setup-3.4.3-maid-v218.exe.sha256` 106 B，digest `sha256:a77e138e8f870598017639257ae60b01dd1518bf530588a801b9b2f3390616ee` |
| 资产 3 | `whale3d-maid-v218-dev.zip` 11,893,878 B，digest `sha256:0e2eb5470700f7b4ce186512b752f452f470f591a183fe6f84613adbfb2bdfd3`（= 本地实测一致） |
| release notes | 已同步为新状态（`notes_has_published_status=True`），资产数 3 未丢 |

**说明.** 这是 Pre-release 公开测试版（不是 Latest）；安装包未签名，说明中已附 SHA256 与手动校验方式；B 类署名/演示素材仍未入公开仓、私有仓壳改动（细描边/运行侧手势/self 采样器节点旋转修复）仍待拍板。资产 v218 未改；本轮只更新文档与发布说明同步。下一节号 251。
"""
s = io.open(p, encoding="utf-8").read()
if "## 250. 正式公开 v236" not in s:
    s = s.rstrip("\n") + "\n\n" + sec
    io.open(p, "w", encoding="utf-8", newline="\n").write(s)
    print("appended, lines", s.count("\n")+1)
else:
    print("already present")
