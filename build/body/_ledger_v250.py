import io
p = r"F:\WhaleGirlPet\docs\b1-v22-audit-20261216\README.md"
sec = r"""## 263. v250 壳交互循环实跑 — 基线 pat 每帧报“无可用右臂链”，单行补丁后 1 次安装成功（2026-12-20）

**目的.** 在节 262 编译验证基础上，把临时副本真正跑进壳的交互主循环（不是 `--headless` 那个独立循环；wave IK 代码只在交互循环里），对比私有仓原样源码 vs 打 `J_Bip_R_Hand` 单行补丁的壳日志，确认右臂 pat 链确实从“静默失败/刷日志”变成“安装成功”。

**方法.** 均不改私有仓：分别复制 `hosts/win-shell/` 到 `build/route_b/shellsrc_v250base/`（原样 `kRigs` 端名 `RightHand`）和 `build/route_b/shellsrc_v248/`（补丁为 `J_Bip_R_Hand`）；为让隐藏窗口也能自动进入 pat 路径，两份临时 `main.cpp` 只加两处测试钩子：`waveUntil = getenv("WHALE3D_WAVE_AUTO") ? 1.2f : -1.0f;` 与 `mainDesc.hidden = true;`（均只存在于临时副本，不属于发布补丁）。同工具链公开仓 w64devkit + 私有 `stage-0.133.0` 只读前缀构建；从 `F:\WhaleGirlPet\3d` 目录运行：
`whale3d.exe --duration=1.0 --fixed-dt=1/30 assets/models/whale_girl_b1_maid_v218_relaxedhands.wgm`，环境 `WHALE3D_WAVE_AUTO=1`、`WHALE3D_MULTI_INSTANCE=1`、`WHALE3D_LOG=<各自日志>`。

**实测（`build/route_b/v250_shell_wave_runtime_report.txt`，两套均 exit 0）.**

| 壳 | `Wave: no usable right-arm chain on this body` | `Wave: chain RightArm ready ...` |
|---|---|---|
| 基线（原样 `RightHand`） | **30 次**（约每帧一次，1 秒内刷屏） | 0 次 |
| 补丁（`J_Bip_R_Hand`） | **0 次** | **1 次**，`Wave: chain RightArm ready target=(-0.284,1.649,0.055)` |

两套日志均确认 `Cooked model loaded: ... v218_relaxedhands.wgm (119661 triangles, 208 nodes, 15 meshes)`、`Model loaded: ... (188 joints, 570 morph targets)`；基线日志末行 `fixed-step: ticks=29 elapsed=0.9667 step=0.033333`，补丁日志末行相同，均正常退出。补丁运行的 `fps=30.9`、`gl_error=0x0`、`center_alpha=255`（来自交互循环同次日志）。

**边界.** ① 这是隐藏窗口 + 临时 auto-wave 钩子的交互循环日志验证，**不是**真实鼠标点头抓帧；未保存该窗口的帧截图（`--shot` 只属于 headless 循环，headless 不执行 wave 代码）。② 私有仓仍只读：运行前后 `git status --porcelain` 均为 29 行；公开仓仅提交本报告、台账脚本与本节，不提交临时副本/二进制。③ 两个临时测试钩子不属于 `docs/patches/v248-shell-wave-endbone.patch`；发布补丁仍只是单行改名。④ 基线每帧重试并刷错误日志本身也会造成日志噪声，补丁一并消除。下一节号 264。
"""
s = io.open(p, encoding="utf-8").read()
if "## 263. v250 壳交互循环实跑" not in s:
    s = s.rstrip("\n") + "\n\n" + sec
    io.open(p, "w", encoding="utf-8", newline="\n").write(s)
    print("appended, lines", s.count("\n")+1)
else:
    print("already present")
