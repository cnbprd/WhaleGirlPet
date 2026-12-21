import io
p = r"F:\WhaleGirlPet\docs\b1-v22-audit-20261216\README.md"
sec = r"""## 233. v219 — 发布侧：v218 资产打进 3D 开发安装包（3.4.3-maid-v218-dev，未签名 + SHA256）（2026-12-19）

**目的.** 接节 232：v218 已把自然微卷烘进 rest 姿态，本轮按节 226/227 同一流程打一个桌面可安装测试包，并在包内实机复验“打包件 0 号机位与源码基线 v218 逐像素一致”。不改模型资产、不动 manifest。

**做法.**
1. canonical cook：`whale3d-cook.exe` 以输出名 `whale_girl.wgm` 重烤 v218 VRM（内嵌 sidecar 名随输出名），产物 `%TEMP%\v218_cook\whale_girl.{wgm,tex0..24.msz}` 26 文件；wgm 3,763,265 B SHA256 `0ef77d6a94819b37616c898c04433c5e0d5c8fbb55c33204804ae773d4e52975`。
2. 组装 `build/3d-installer-stage/3.4.3-maid-v218-dev`：canonical cooked 模型 26 文件 + `win-shell-0130` 运行时（`whale3d.exe` 3,608,207 B / `wg3d.dll` 4,047,598 B / `SDL3.dll` 5,385,103 B，与 v205 包同源）+ README / THIRD_PARTY_NOTICES / `assets/ui/pet.ico`。
3. zip `dist/3d/whale3d-maid-v218-dev.zip`（11,893,878 B）；`installer/build_3d_installers.ps1` 的 `$packages` 顶部新增条目 `3.4.3-maid-v218-dev`（AppId `WhaleGirlPet3D-Test-MaidV218`，WgmGate）；ISCC 编译成功；同名 `.sha256` 已写且与实测一致。

**产物.** `dist/3d/WhaleGirlPet-Setup-3.4.3-maid-v218-dev.exe`：**12,093,148 B**，SHA256 `fce117b38ddf690a9d7f386f348d2cf4bdae3352536994d13dac59ea1ebe8439`；Authenticode = **NotSigned**。

**验收（包内实机，来源：本轮命令输出 + PIL 对比）.**
- WGM gate：zip 内 `assets/models/whale_girl.wgm` 唯一、3,763,265 B、magic `WGM1`、SHA256 与 canonical cook 一致。
- 静默安装（`/VERYSILENT /SUPPRESSMSGBOXES /NORESTART /DIR=%TEMP%\WhalePetV218Test`）exit 0。
- 包内 `whale3d.exe --headless --duration=1.2 --fixed-dt=0.016 --clip=idle --camera=0,1.00,3.35,0,0.88,0` 加载包内 `whale_girl.wgm` exit 0；summary frames=60 fps=33.07 p50=1.98 p95=6.85 p99=8.82 hitch=1 rss=197.3 MB。
- 与 `build/route_b/v218_0.png` 逐像素对比：**diff>30 像素 = 0**；抓帧另存 `build/route_b/v219_pkg_0.png`（与 v218_0 同画面）。
- 静默卸载 exit 0，安装目录已移除（`Test-Path=False`）。

**结论.** v218 资产（自然微卷手型）已可安装分发；开发包仅本地构建产物，不入库（`dist/3d/whale3d-maid-v218-dev.zip`、`dist/3d/WhaleGirlPet-Setup-3.4.3-maid-v218-dev.exe*`、stage/payload 目录均留在工作区，.gitignore 未跟踪）；入库仅 `installer/build_3d_installers.ps1` 条目、`build/route_b/v219_pkg_0.png` 与本台账节。

**遗留.** ⑤ 剩生产包（非 dev）与正式 GitHub pre-release 上传（对外动作待拍板，需附未签名说明 + SHA256）；③手指动态手势/私有仓壳接入、⑥默认 Toon/描边两问、㉙硬约束仍等用户拍板。下一节号 234。
"""
s = io.open(p, encoding="utf-8").read()
if "## 233. v219" not in s:
    s = s.rstrip("\n") + "\n\n" + sec
    io.open(p, "w", encoding="utf-8", newline="\n").write(s)
    print("appended, lines", s.count("\n")+1)
else:
    print("already present")