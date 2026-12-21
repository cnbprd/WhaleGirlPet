import io
p = r"F:\WhaleGirlPet\docs\b1-v22-audit-20261216\README.md"
sec = r"""## 295. v282 发现并修正 v270 兜底椭圆误触 — chibi 胸/围裙 y=205 改判无命中；adult 头饰热区保持不变（2026-12-20）

**发现.** 在 chibi v47 上补扫 `x=210, y=205..250` 时发现：`y=205` 处于 `Head` 关节球与 `Chest` 关节球之间的漏命中缝隙，落在 v270 原对称椭圆（中心 Head NDC y=0.476，ry=0.26）内，被判 `Head(proximity) kind=head` 并触发摸头（视觉位置已是胸/围裙上部，属误触）；`y=210` 起命中 `Chest` 判 body。

**修正.** 将 v270 兜底椭圆改为非对称：横向 `rx=0.30` 不变；`ny >= headNdcY` 时向上 `ry=0.26`（继续覆盖 adult 头饰顶 y=50–70）；`ny < headNdcY` 时向下 `ry=0.10`（收紧下缘，挡住胸/围裙缝隙）。重写 `docs/patches/v270-shell-head-click-fallback.patch`（2,730 B，SHA256 `ade08f181a223f1c4a18ab8ab11af84fbb73a9cd6bc17a192f5d92deedaf5cc7`，19 insertions / 4 deletions）与合集 `whale3d-shell-v248-v270-cumulative.patch`（12,696 B，SHA256 `543a13851844ef350966041ead1ae50cb2bbe2a0f0d0715784cfb66f28b7d4d2`，119 insertions / 12 deletions）。因 v270 尚未应用到私有仓，本次直接替换公开补丁文件，旧哈希 `c02741b8…` / `7194dc21…` 作废（仅历史台账保留）。

**补丁校验.** 纯 `shellsrc_v270` / `shellbuild_v270` 及 `fallbackh` / `fallbackrep` 重编 0。全新基线：直接应用新合集 `apply=0`；逐条 v248→…→v270 全部 `rc=0`；两者结果 SHA256 均为 `88CA5F9A4330910C1BA36020070A444E438D681C9F4740768C9156B1B02B7396`（identical=True）；对私有仓只读 `git apply --check` 新合集返回 0，`hosts/win-shell/main.cpp` 仍未改。

**回归.** adult v218 `x=210`：y=20/40 不触发；y=50/60/70 `Head(proximity)` 触发；y=75/84 Hair1、y=135 Hair3_03_end 触发；y=150/170/190/205/210 body 不触发；y=300 无命中。`y=60` 横向仍 `x=170–240` 有效（x=160/250 不触发）。chibi v47 `x=210`：y=80 不触发；y=88/90/100/120 `Head(proximity)` 触发；y=160 Head、y=180/200 Neck（head）触发；**y=205 无命中不触发（已修复）**；y=208/210/220 Chest、y=250 Spine 判 body。长跑：adult y=60 与 chibi y=100 各 16.5 s 每 1.6 s 点击，均 10 次全部触发（adult `RightArm ready`/`finger chains 4/4` 各 10，末段 trace `wave_left=0.74 pos=1 (-0.201,1.697,0.050)`；chibi `UpperArm.R ready` 10、`finger frame unavailable` 每轮一条）。报告 `build/route_b/v282_asym_report.txt`，原始日志 `v282_*.log` 未入库。下一节号 296。
"""
s = io.open(p, encoding="utf-8").read()
if "## 295. v282" not in s:
    s = s.rstrip("\n") + "\n\n" + sec
    io.open(p, "w", encoding="utf-8", newline="\n").write(s)
    print("appended", s.count("\n")+1)
else: print("already")
