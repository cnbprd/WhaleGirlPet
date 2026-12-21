import io
p = r"F:\WhaleGirlPet\docs\b1-v22-audit-20261216\README.md"
sec = r"""## 242. 发布说明 v228 — 3.4.3-maid-v218-dev 测试构建说明落盘（文档整理，无资产/代码改动）（2026-12-19）

**内容.** 新增 `docs/release-3.4.3-maid-v218-dev.md`，把 v218 资产与 v219 dev 安装包的校验和、本版要点、验收证据索引（对应台账节 232–241）、已知限制（未签名、发束静态贴合、急摆未测、拇指零权重、许可口径）与 PowerShell SHA256 校验命令收进一份可直接发给验收方的说明文档。

**要点核对.**
- 文中全部数字直接取自台账 232/233/234/235/238/239/240/241 与 `v227_release_qa_report.txt`：安装包 12,093,148 B SHA256 `fce117b3…1ebe8439`；v218 VRM 12,814,212 B / WGM 3,763,915 B 哈希；壳 `whale3d.exe` `2e32c29f…c5e219f`；zip 32 条目 11,893,878 B；lint/guard/perf/UDP/16 机位/穿模数据同前。
- 明确标注 `WhaleGirlPet-Setup-3.4.3-maid-v218-dev.exe` 为**未签名开发测试包**（AppId `WhaleGirlPet3D-Test-MaidV218`），不是正式生产发布包，未执行任何 GitHub Release/上传等对外动作。
- 资产仍为 v218，未改任何模型/脚本/安装包；本轮 docs-only。

**遗留（仍待拍板）.** 正式生产包（非 dev AppId）与 GitHub pre-release、许可/署名素材核准、是否改私有仓壳（描边 px1 / 运行侧手势 / self 采样器节点旋转修复）。下一节号 243。
"""
s = io.open(p, encoding="utf-8").read()
if "## 242. 发布说明 v228" not in s:
    s = s.rstrip("\n") + "\n\n" + sec
    io.open(p, "w", encoding="utf-8", newline="\n").write(s)
    print("appended, lines", s.count("\n")+1)
else:
    print("already present")