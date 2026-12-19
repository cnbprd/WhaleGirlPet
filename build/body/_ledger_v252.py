import io
p = r"F:\WhaleGirlPet\docs\b1-v22-audit-20261216\README.md"
sec = r"""## 265. v252 补丁临时壳真实渲染帧 — 交互循环内抓 pat 保持帧与释放帧，手臂抬起/复位可见（2026-12-20）

**目的.** 在节 264 只有日志的基础上，从打过 v248+v251 的临时壳交互循环里直接读回帧缓冲，确认 pat 保持帧确实渲染出“右臂抬到头侧 + 手部屈曲”，释放后回到收臂姿态；仍不改私有仓。

**方法.** 在临时 harness（`build/route_b/shellsrc_v251h/`，仅比发布补丁多 `mainDesc.hidden = true`、`WHALE3D_WAVE_AUTO=1`、以及帧 20/58 的只读 `mainDev.readPixels` 抓帧钩子）中，在 `SDL_GL_SwapWindow` 前抓 `pw×ph` 帧并存 PPM；工具链同前（公开 w64devkit + 私有 stage-0.133.0 只读，Ninja Release，build=0）。运行 `whale3d.exe --duration=2.2 --fixed-dt=1/30 assets/models/whale_girl_b1_maid_v218_relaxedhands.wgm`，日志确认 `Wave: chain RightArm ready target=(-0.284,1.649,0.055)`、`Wave: finger chains 4/4 ready`、`fixed-step: ticks=65 elapsed=2.1667`，exit 0。

**结果（`build/route_b/v252_pat_shell_frames_report.txt`；420×620）.**

| 帧 | 时刻 | 画面 | 与释放帧像素差（RGB 和>12） |
|---|---|---|---|
| `v252_pat_shell_f20.ppm` | ~0.67 s（pat 保持，手指链已淡入完成） | 右臂抬至头侧、手部收拢；其余站姿正常 | 全图 **18,771 px**；左上臂/手区域（x60–200, y100–360）**6,746 px**；下半身 y>360 仅 1,004 px |
| `v252_pat_shell_f58.ppm` | ~1.93 s（释放后） | 双臂回到放松下垂 rest，与常态收臂姿态一致 | — |

**目视（`build/route_b/v252_pat_shell_sheet.png` 两帧并排 420×620×2；`build/route_b/v252_pat_shell_zoom.png` 左上 2× 近景）.** 保持帧手臂从身侧抬到头旁、手部呈收拢形；释放帧恢复原休息位。420×620 下手指仅十余像素宽，单指形状以节 260 的 480×600 探针近景为主；本帧证实的是**实际私有壳渲染路径**也走到了抬臂并正常复位。

**边界.** ① 这是隐藏窗口交互循环的帧缓冲抓取，harness 钩子不属于发布补丁；不是真实鼠标点击触发（auto-wave 直接置 `waveUntil`）。② 私有仓仍只读：前后 `git status --porcelain` 均 29 行；公开仓仅提交两张 PNG 拼图、报告、台账，原始 PPM 与临时副本不入库。③ 发布路径仍需在私有仓应用 v248→v251 后重编并做真实鼠标点头 E2E。下一节号 266。
"""
s = io.open(p, encoding="utf-8").read()
if "## 265. v252 补丁临时壳真实渲染帧" not in s:
    s = s.rstrip("\n") + "\n\n" + sec
    io.open(p, "w", encoding="utf-8", newline="\n").write(s)
    print("appended, lines", s.count("\n")+1)
else:
    print("already present")
