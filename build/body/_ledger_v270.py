import io
p = r"F:\WhaleGirlPet\docs\b1-v22-audit-20261216\README.md"
sec = r"""## 283. v270 头饰顶部点击兜底热区补丁 — Head 投影椭圆判 head，y=50–70 由无命中变为触发摸头（2026-12-20）

**动机与改动.** v269 命中图暴露 `x=210, y=50/60/70`（头饰顶部、高于头发关节球）`pickJoint` 返回 false。新增 `docs/patches/v270-shell-head-click-fallback.patch`（2,500 B，SHA256 `c02741b83baea983e435f3d02c7fddce7504c67f919f30c1df06f0ea4aa4b02e`，增量在 v248–v263 合集之后，1 file changed / 16 insertions / 4 deletions）：左键点击若 `pickJoint` 未命中，则用 `projectJoint("Head")` 的 NDC 做椭圆判定 `(dx/0.30)^2 + (dy/0.26)^2 <= 1`，命中记 `Head(proximity)`，照常撒 head 爱心并触发 1.5 s pat；原有关节命中路径不变。新合集 `docs/patches/whale3d-shell-v248-v270-cumulative.patch`（12,428 B，SHA256 `7194dc21a54a82b5650877e8c9a3b7fe840be50fbd62e1df6a24fb4581eea229`，116 insertions / 12 deletions）。

**构建与补丁校验.** 纯 v270 源码 `shellsrc_v270` / `shellbuild_v270` 构建 0。对私有基线 `main.cpp`：先应用 v248–v263 合集再应用 v270 返回 0；直接应用 v248–v270 新合集返回 0；旧 v263 合集落在 v270 结果上返回 1（已包含）。私有仓未写入。

**隐藏 harness 16 点复测（x=210，clickAt=0.6，`--duration=1.7`，Head 投影 NDC `(-0.017,0.599)`）.** `y=20/30/40` 不命中不触发；`y=50/60/70` 全部 `pick: joint=Head(proximity) kind=head` 且 `triggered by head pat` 1 次；`y=75/84` Hair1、`95/105` Hair2、`115/125` Head、`135` Hair3_03_end 仍走原关节命中并触发；`y=150/170/190/210` 分别命中 CollarRibbon/CollarRibbon_03/UpperChest/Chest，均 kind=body 不触发；`y=300` 不命中。v269 的顶部缺口已闭合。

**连续点击回归（y=60，16.5 s，每 1.6 s 一次）.** `shellbuild_fallbackrep` 实跑 exit 0，`ticks=494 elapsed=16.4667`；10 次点击全部 `Head(proximity)` → `kind=head` → `triggered by head pat` → `RightArm ready` → `finger chains 4/4 ready` 10/10，`no usable` 0；末段 trace `wave_left=0.03 pos=1 (-0.201,1.701,0.081)`、`wave_left=0.63 pos=1 (-0.201,1.697,0.050)` 手位到目标；抓帧 `build/route_b/v270_click60_f58.png` 可见右臂抬起摸头。报告 `build/route_b/v270_fallback_report.txt`，原始日志 `v270_y*.log` / `v270_rep_y60.log` / `v270_click60.log` 未入库。**边界不变**：仍是隐藏窗口合成 SDL 事件，不是真实桌面可见窗口 OS 级鼠标 E2E。下一节号 284。
"""
s = io.open(p, encoding="utf-8").read()
if "## 283. v270" not in s:
    s = s.rstrip("\n") + "\n\n" + sec
    io.open(p, "w", encoding="utf-8", newline="\n").write(s)
    print("appended", s.count("\n")+1)
else: print("already")
