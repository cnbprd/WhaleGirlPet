import io
p = r"F:\WhaleGirlPet\docs\b1-v22-audit-20261216\README.md"
sec = r"""## 226. v212 — 发布侧：v205 资产打进 3D 开发安装包（3.4.2-maid-v205-dev，未签名 + SHA256）（2026-12-19）

**目的.** 台账 219 遗留 ⑤「发布侧收尾」，先做当前基线 v205 的可安装测试包（不改模型资产、不动 manifest）。

**做法.** ① 用 `whale3d-cook.exe` 以规范文件名 `whale_girl.wgm` 重新 cook v205 VRM（cook 会把 25 个 sidecar 文件名写进 wgm 头部，直接改名 v205 旧 wgm 会让引擎报 `cooked: truncated file`——首次打包踩坑并复测确认）；② 组装 payload：canonical cooked 模型（wgm 3,763,265 B + tex0..24.msz，共 26 文件）+ `win-shell-0130` 运行时（whale3d.exe 3,608,207 B / wg3d.dll 4,047,598 B = 0.130.0 / SDL3.dll 5,385,103 B）+ README/LICENSE/THIRD_PARTY；③ `installer/build_3d_installers.ps1` 的 `$packages` 顶部新增条目 `3.4.2-maid-v205-dev`（AppId `WhaleGirlPet3D-Test-MaidV205`，WgmGate）；④ zip → `dist/3d/whale3d-maid-v205-dev.zip`（11,893,263 B）→ ISCC 编译。

**产物.** `dist/3d/WhaleGirlPet-Setup-3.4.2-maid-v205-dev.exe`：12,100,850 B，SHA256 `7b4912fe245210234f9a96f9944bfe98685012d729dabbfa401ae210c540ae87`，同名 `.sha256` 已写；Authenticode = **NotSigned**。

**验收.** 静默安装（`/VERYSILENT /DIR=%TEMP%\WhalePetV205Test`）exit 0；安装后 `whale3d.exe --headless --duration=0.8 --clip=idle` 加载包内 `whale_girl.wgm` exit 0、summary frames=60 fps=59.05 p50=1.67 p95=4.02 p99=9.45 rss=195.2MB；卸载并清理成功。包内 wgm 与 canonical cook 产物 SHA256 一致（`b3d84bda…fe3ae`）。

**遗留.** ⑤ 剩生产包（非 dev）与正式 pre-release 上传未做（test release 需用户拍板，且公开仓需维持 SIGNS：未签名逐条说明 + SHA256）；③手指刚体、⑧手部 UV、⑭鞋尖小舌（已接受）不动；⑥两问、㉙硬约束仍等用户拍板。

**备注.** 打包中间物 `build/3d-installer-stage/`、`dist/3d/whale3d-maid-v205-dev.zip`、`dist/3d/WhaleGirlPet-Setup-3.4.2-maid-v205-dev.exe*` 为构建产物不入库；入库仅脚本条目与本台账。
"""
s = io.open(p, encoding="utf-8").read()
if "## 226. v212" not in s:
    s = s.rstrip("\n") + "\n\n" + sec
    io.open(p, "w", encoding="utf-8", newline="\n").write(s)
    print("appended, lines", s.count("\n")+1)
else:
    print("already present")