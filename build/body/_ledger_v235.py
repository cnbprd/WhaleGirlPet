import io
p = r"F:\WhaleGirlPet\docs\b1-v22-audit-20261216\README.md"
sec = r"""## 249. 发布草稿 v235 — GitHub `v3.4.3-test` 草稿（Draft + Pre-release，未公开）已创建并挂载 3 个资产（2026-12-19）

**操作.** 用 `gh release create v3.4.3-test --draft --prerelease --target feat/v3.3-observe --title "鲸鱼娘桌宠 v3.4.3-test（女仆 3D · 放松手势）" --notes-file docs/release-3.4.3-maid-v218.md` 挂载 3 个文件：`WhaleGirlPet-Setup-3.4.3-maid-v218.exe`（12,093,143 B）、同目录 `.sha256` 侧车、`whale3d-maid-v218-dev.zip`（11,893,878 B）。说明正文即 `docs/release-3.4.3-maid-v218.md`。

**核对.**
- `gh release view v3.4.3-test --json ...`：`name=鲸鱼娘桌宠 v3.4.3-test（女仆 3D · 放松手势）`、`tagName=v3.4.3-test`、**`isDraft=true`**、**`isPrerelease=true`**、`url=https://github.com/cnbprd/WhaleGirlPet/releases/tag/untagged-91718f955543e52a0c26`；assets 3 个全部在列。
- 由于是 draft，GitHub 尚未创建 tag（URL 为 untagged-…）；`git ls-remote --tags origin` 未新增 `v3.4.3-test`，对外仍不可见、可随时 `gh release delete v3.4.3-test` 撤销。

**边界.** 只建了草稿，**没有发布（publish）、没有公开发送**。正式发布仍需人工确认（草稿标题/版本号、B 类署名素材、许可与未签名 SHA256 说明）；确认后执行 `gh release edit v3.4.3-test --draft=false --prerelease` 即可公开。资产/代码无改动；台账更新 docs-only。下一节号 250。
"""
s = io.open(p, encoding="utf-8").read()
if "## 249. 发布草稿 v235" not in s:
    s = s.rstrip("\n") + "\n\n" + sec
    io.open(p, "w", encoding="utf-8", newline="\n").write(s)
    print("appended, lines", s.count("\n")+1)
else:
    print("already present")
