import io
p = r"F:\WhaleGirlPet\docs\b1-v22-audit-20261216\README.md"
sec = r"""## 276. v263 pat 目标调近头侧 — 从“举手在头外”到“摸到头饰左缘”（2026-12-20）

**动机.** v262 修掉权重重置后手位已精确到旧目标 `(-0.284,1.649,0.055)`，但对照图显示手仍停在头饰左侧约一个头宽，观感更像举手而非摸头。试了 3 个目标：v262 原目标、poseB `(-0.152,1.709,0.075)`（手压进头饰/脸侧过多）、poseC `(-0.200,1.699,0.065)`（手贴头饰左缘，最自然），选 poseC。

**补丁 `docs/patches/v263-shell-pat-target-near-head.patch`（1,181 B，SHA256 `226c9d47fa80136a97ea66f54312671e0f93a1ccd0eb5afb75e6fa703de18269`，增量在 v262 之后）.** 只改 3 个常量：`outX = clamp(reach*0.43, 0.14, 0.30)`（原 0.62, 0.20, 0.44）；`ty = hy + 0.19`（fallback 1.72，原 +0.14/1.70）；`tz = hz + 0.09`（原 +0.08）。`shellbuild_v263` 纯壳构建 0；逐条顺序 v248→v251→v254→v255→v262→v263 临时应用全部 check/apply=0，结果与 `shellsrc_v263` 换行标准化 SHA256 一致 `5BDA6FF7F756DDC300B244AFDE6C17514016831CF13515B09885B0EC37A6A095`。

**2.2 s 实跑（隐藏 harness，`build/route_b/v263_target_report.txt`）.** `Wave: chain RightArm ready target=(-0.200,1.699,0.065)`、`Wave: finger chains 4/4 ready`；帧 20 `trace: wave_left=0.20 hand=1 (-0.288,0.795) pos=1 (-0.200,1.699,0.065) elbow=(-0.298,1.517,0.007)`（手位=目标）；帧 58 释放 `wave_left=-0.80 hand=1 (-0.493,0.138) pos=1 (-0.354,1.026,-0.020)`；exit 0，`ticks=65 elapsed=2.1667`。对照图 `build/route_b/v263_poseBC_cmp.png`（左 v262 / 中 poseB / 右 poseC）。

**合集与索引.** 新增 `docs/patches/whale3d-shell-v248-v263-cumulative.patch`（10,297 B，SHA256 `fd8af19d937d3d6a2bc0535303d70d2059b6cb524afa9d91a8baae4838af5e3b`，1 file changed / 100 insertions / 8 deletions），对私有基线 `git apply --check` = 0；`docs/patches/README.md` 更新到 v248–v263。

**私有仓观察.** 本轮结束 `git status --porcelain` 显示 29 行（28 个 M + 1 个未跟踪 docs 文件），为外部工作区状态；`hosts/win-shell/main.cpp` 未变，本轮只读取未写入。下一节号 277。
"""
s = io.open(p, encoding="utf-8").read()
if "## 276. v263 pat 目标调近头侧" not in s:
    s = s.rstrip("\n") + "\n\n" + sec
    io.open(p, "w", encoding="utf-8", newline="\n").write(s)
    print("appended", s.count("\n")+1)
else: print("already")
