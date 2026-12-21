import io
p = r"F:\WhaleGirlPet\docs\b1-v22-audit-20261216\README.md"
sec = r"""## 275. v262 pat IK 权重只启动一次 — 手位从 y=1.507 修正到精确目标 y=1.649（2026-12-20）

**发现（读引擎 `model.cpp` `setTwoBoneIKWeight`）.** 壳在 pat 期间每帧调用 `aimModel->setTwoBoneIKWeight("wave", 1.0f, 0.25f)`；引擎每次调用都会把 `fadeStartWeight=当前weight`、`fadeDurationMs=250`、`fadeElapsedMs=0` 重置，结果权重不是 0.25 s 内淡入到 1，而是每帧从当前值再爬约 5%。因此 v251 修复后手仍到不了目标：trace `pos=1 (-0.300,1.507,0.036)`，距目标 y=1.649 差约 142 mm。

**补丁 `docs/patches/v262-shell-wave-weight-once.patch`（1,785 B，SHA256 `d8af00f4cb33c9751490b1136b3bb0840a7ab742fe893581a55a64c57869e6d0`，增量在 v255 之后）.** 4 处：新增 `bool waveWeightStarted=false;`；安装时与释放时重置 false；`if (waveChainOk)` 内改为 `if (!waveWeightStarted) { aimModel->setTwoBoneIKWeight("wave",1.0f,0.25f); waveWeightStarted=true; }`。逐条顺序 v248→v251→v254→v255→v262 临时应用全部 check/apply=0，最终文件与 `shellsrc_v262` 换行标准化后 SHA256 一致 `CD79D45F5B681ADFBE1FEC9DA929F79BA9D3CCBA10F97A3372D3800F2FC24892`；纯壳 `shellbuild_v262` 构建 0。

**2.2 s 实跑对照（隐藏 harness，420×620，`build/route_b/v262_wfix_report.txt`）.**

| 时刻 | 修复前（v251–v255） | 修复后（v262） |
|---|---|---|
| 帧 20 pat（trace） | `wave_left=0.23 hand=1 (-0.427,0.602) pos=1 (-0.300,1.507,0.036) elbow=(-0.313,1.295,0.006)` | `wave_left=0.23 hand=1 (-0.407,0.744) pos=1 (-0.284,1.649,0.055) elbow=(-0.330,1.446,0.006)`（与目标完全一致） |
| 帧 58 释放后 | `pos=1 (-0.354,1.026,-0.020)` | `pos=1 (-0.354,1.026,-0.019)` |

像素差（RGB 和>12）：修复前/后 pat 帧 4,386 px；修复后 pat vs 释放 21,015 px，bbox (62,12)-(335,386)。对照图 `build/route_b/v262_before_after.png`、`v262_before_after_zoom.png`：修复前右臂仅抬到肩/领口高度，修复后右臂抬至头侧上方、右手四指收拢。

**20 s 重复 pat 长跑（v262 + repeat 钩子，`build/route_b/v262_soak.log` 未入库）.** exit 0，`ticks=599 elapsed=19.9667`；`RightArm ready` ×10、`finger chains 4/4 ready` ×10；`no usable` 0、`finger frame unavailable` 0；第 1 轮 `pos=(-0.284,1.649,0.055)`、第 2 轮 `(-0.285,1.648,0.044)`，每轮释放回 `(-0.354,1.030,-0.028)`。

**合集与索引.** 新增 `docs/patches/whale3d-shell-v248-v262-cumulative.patch`（9,277 B，SHA256 `09ccd52a21f71e74def5001d075e21f8ccf14ed07ded46ba4bc97695d86e310f`，1 file changed / 97 insertions / 5 deletions），对私有基线的 `git apply --check` = 0；`docs/patches/README.md` 更新到 v248–v262 并写入前后 trace/像素差/20 s 长跑证据。

**私有仓观察.** 本轮 `git status --porcelain` 显示 2 行外部改动（`M tests/test_preview_operator.py`、`M tools/whalepreview.py`），且 HEAD 为 `4558a5e`；`hosts/win-shell/main.cpp` 未变，本轮只读取未写入。下一节号 276。
"""
s = io.open(p, encoding="utf-8").read()
if "## 275. v262 pat IK 权重只启动一次" not in s:
    s = s.rstrip("\n") + "\n\n" + sec
    io.open(p, "w", encoding="utf-8", newline="\n").write(s)
    print("appended", s.count("\n")+1)
else: print("already")
