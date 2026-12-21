import io
p = r"F:\WhaleGirlPet\docs\b1-v22-audit-20261216\README.md"
sec = r"""## 241. 发布候选 QA 复核 v227 — v218 资产 + 3.4.3-maid-v218-dev 安装包全项核对（2026-12-19）

**目的.** 在进入正式发布/外发前做一次可复现的只读 QA 复核：资产哈希、lint 不变量、manifest、zip 包内容（canonical cook / 壳二进制）、安装包 SHA256 侧车、guard 是否全部自洽。脚本 `build/body/_release_qa_v227.py`，结果 `build/route_b/v227_release_qa_report.txt`。

**逐项结果（12/12 PASS，来源：v227_release_qa_report.txt）.**

| 项 | 结果 |
|---|---|
| v218 资产文件数 | 27 个（vrm + wgm + tex0..24.msz） |
| VRM SHA256 | `2f3fe070fab3565fcdb1bc02634e3047694f306722dd803a108176b458e9d394`，12,814,212 B |
| WGM SHA256 | `7ec74a39d68a6b02f6bb13db4f63061e8bd33dc95d67934a9c8594dfad38beef`，3,763,915 B |
| VRM lint 不变量 | `meshes=15 prims=31 tris=119661 joints=188 morphs=95 | OK` |
| manifest 条数 | 3680 条（与 guard 一致） |
| zip 条目 | 32 个文件 |
| zip 模型文件 | wgm 1 + msz 25 = 26；`zip 内 WGM SHA256 = 0ef77d6a94819b37616c898c04433c5e0d5c8fbb55c33204804ae773d4e52975`（3,763,265 B，canonical cook 一致） |
| zip 内壳 | `whale3d.exe` SHA256 `2e32c29f9ca8cf3fc710dfccc57ab28817bf3c17341530ee2bd86818cc5e219f`，3,608,207 B，与 win-shell-0130/0131 二进制逐字节一致 |
| 安装包 | `WhaleGirlPet-Setup-3.4.3-maid-v218-dev.exe`，12,093,148 B |
| 安装包 SHA256 侧车 | 实算 = 侧车 = `fce117b38ddf690a9d7f386f348d2cf4bdae3352536994d13dac59ea1ebe8439` |
| asset_guard | 扫描 3678 文件 / manifest 3680 条 / 黑名单 30 / 感知哈希 28 → OK 全部在白名单内 |

**说明/限制.**
- 本轮只做静态/哈希/包内容复核；动态验收（16 机位 diff、UDP 四情绪实收、性能 idle/walk、包内 headless exit 0 与 0 号机位 diff=0）已在 v218/v219 完成，未重复跑。
- 安装包仍为 **未签名 dev 包**（AppId `WhaleGirlPet3D-Test-MaidV218`，Suffix `-maid-v218-dev`）；正式生产包（非 dev AppId）与 GitHub pre-release 上传属对外动作，仍待用户拍板；公开仓 B 类署名/演示素材核准前不入公开仓。
- 资产 v218 未改；docs-only。下一节号 242。
"""
s = io.open(p, encoding="utf-8").read()
if "## 241. 发布候选 QA 复核 v227" not in s:
    s = s.rstrip("\n") + "\n\n" + sec
    io.open(p, "w", encoding="utf-8", newline="\n").write(s)
    print("appended, lines", s.count("\n")+1)
else:
    print("already present")