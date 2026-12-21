import io
p = r"F:\WhaleGirlPet\docs\b1-v22-audit-20261216\README.md"
sec = r"""## 245. 端到端复验 v231 — 3.4.3-maid-v218-dev 安装包静默安装 → 包内 headless 抓帧 → 卸载（2026-12-19）

**目的.** v227 只核对了静态哈希/包内容；本轮对最终安装包做一次真实端到端冒烟：静默安装到独立临时目录，核对安装后文件哈希，用安装目录里的 `whale3d.exe` + 资产跑 headless 抓帧并对账 `v218_0.png`，再静默卸载。报告 `build/route_b/v231_pkg_e2e_report.txt`。

**实测.**
| 步骤 | 结果 |
|---|---|
| 静默安装（`/VERYSILENT /SUPPRESSMSGBOXES /NORESTART /DIR=<TEMP>\wg_pkg_v231`） | exit=0；12 个顶层文件 + `assets/models`（wgm + tex0..24）齐全 |
| 安装后 `whale_girl.wgm` | SHA256 `0EF77D6A…D4E52975`（3,763,265 B，= canonical cook） |
| 安装后 `whale3d.exe` | SHA256 `2E32C29F…CC5E219F`（3,608,207 B，= win-shell-0130/0131） |
| 包内 headless（idle，0 号机位，1.2 s / 60 帧） | exit=0；fps 74.99，p50 1.30 ms，p95 2.17，p99 3.43，hitch 1，update 0.13 ms，render 0.03 ms，rss 196.8 MB |
| 包内抓帧 vs `build/route_b/v218_0.png`（420×620） | **diff>30 = 0 px，maxabs = 1**（逐像素一致） |
| 静默卸载（`unins000.exe /VERYSILENT /SUPPRESSMSGBOXES /NORESTART`） | exit=0；安装文件全部移除（仅剩运行日志 whale3d.log，已清理） |

**结论.** 安装包从安装→运行→画面→卸载全链路正常，`3.4.3-maid-v218-dev` 可作为内部测试安装包交付；仍为未签名 dev 包。资产/代码无改动，本轮只补端到端证据；docs-only。下一节号 246。
"""
s = io.open(p, encoding="utf-8").read()
if "## 245. 端到端复验 v231" not in s:
    s = s.rstrip("\n") + "\n\n" + sec
    io.open(p, "w", encoding="utf-8", newline="\n").write(s)
    print("appended, lines", s.count("\n")+1)
else:
    print("already present")
