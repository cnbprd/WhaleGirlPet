import io
p = r"F:\WhaleGirlPet\docs\b1-v22-audit-20261216\README.md"
sec = r"""## 247. 候选生产包 v233 — 生产 AppId（WhaleGirlPet3D）3.4.3-maid-v218 本地构建与冒烟（未签名、未发布）（2026-12-19）

**操作.** 在 `installer/build_3d_installers.ps1` 顶部新增条目：`Version='3.4.3', Zip='dist\3d\whale3d-maid-v218-dev.zip', Suffix='-maid-v218', PayloadKey='3.4.3-maid-v218', WgmGate=$true`，不传 `AppId`，按 `whale3d.iss` 默认走生产 AppId `WhaleGirlPet3D`（区别于 dev 的 `WhaleGirlPet3D-Test-MaidV218`）。执行 `.\installer\build_3d_installers.ps1 -Only '3.4.3-maid-v218'`。报告 `build/route_b/v233_prod_candidate_report.txt`。

**构建/冒烟结果.**
| 项 | 结果 |
|---|---|
| WGM gate | `whale_girl.wgm` 3,763,265 B，magic WGM1，SHA256 `0ef77d6a…e52975` |
| 产物 | `dist\3d\WhaleGirlPet-Setup-3.4.3-maid-v218.exe`，12,093,143 B；侧车 SHA256 `2915d341f9a8ffa0aba1c1ed7e98aeb326fc01e3be936a864bfd62aec5e3fe59` |
| 签名状态 | `NotSigned`（未签名） |
| 静默安装（临时目录 `/DIR=%TEMP%\wg_pkg_v233`） | exit=0；安装前 HKCU/HKLM 均无 `WhaleGirlPet3D_is1` 键，安装后出现 |
| 安装后资产/壳哈希 | wgm `0EF77D6A…D4E52975`、exe `2E32C29F…CC5E219F`，与 dev 包/ canonical 一致 |
| 包内 headless（idle，0 号机位） | exit=0；抓帧 vs `v218_0.png`：420×620，**diff>30=0 px，maxabs=1** |
| 静默卸载 | exit=0；生产卸载键已删除（key_after=False）；仅剩运行日志 whale3d.log，已清理 |

**结论/边界.** 生产 AppId 候选包已在本地构建并通过“安装→运行→画面一致→卸载（含注册表键清理）”冒烟；**仍未签名、未上传 GitHub、未对外发布**。是否把它作为正式 Release 产物（改名/版本号、附未签名 SHA256 说明、上传 pre-release、B 类素材核准）仍待用户拍板；`installer/build_3d_installers.ps1` 新增条目已入库，dist 产物不入库。下一节号 248。
"""
s = io.open(p, encoding="utf-8").read()
if "## 247. 候选生产包 v233" not in s:
    s = s.rstrip("\n") + "\n\n" + sec
    io.open(p, "w", encoding="utf-8", newline="\n").write(s)
    print("appended, lines", s.count("\n")+1)
else:
    print("already present")
