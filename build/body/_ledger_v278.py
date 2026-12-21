import io
p = r"F:\WhaleGirlPet\docs\b1-v22-audit-20261216\README.md"
sec = r"""## 291. v278 Win32 PostMessage 对隐藏窗口无效 — OS 消息注入不能替代真实可见窗口 E2E（2026-12-20）

**目的.** 试探不弹真实窗口的前提下，用 Win32 `PostMessage` 向隐藏 SDL 窗口投递鼠标消息，能否替代 `SDL_PushEvent` 覆盖 OS 消息泵层。

**做法与结果.** `Start-Process` 启动 `shellbuild_fallbackh`（`hidden=true`，adult v218，`--duration=5.0 --fixed-dt=1/30`，`WHALE3D_WAVE_TRACE=1`）；1.8 s 后按 PID `EnumWindows` 找到带标题的窗口句柄 `254937562`，依次 `PostMessage`：`WM_MOUSEMOVE(0x0200)`、`WM_LBUTTONDOWN(0x0201, wParam=1)`、`WM_LBUTTONUP(0x0202)`，坐标 `(210,84)`。进程 exit 0、`fixed-step ticks=144 elapsed=4.8000`，但日志 `build/route_b/v278_winmsg.log` 中没有 `pick:` / `Wave: triggered` / `RightArm ready` 任何一行——隐藏窗口不会把投递的 Win32 鼠标消息转成壳层点击事件（SDL 对隐藏/无鼠标焦点窗口的丢弃）。

**结论.** `PostMessage` 不能在不弹真实窗口的条件下替代可见桌面窗口 E2E；逻辑级回归继续用隐藏 harness 的 `SDL_PushEvent`（v266–v277），真实 OS 级鼠标 E2E 仍需可见窗口与明确授权。报告 `build/route_b/v278_winmsg_report.txt`，日志未入库。无代码改动，私有仓未动。下一节号 292。
"""
s = io.open(p, encoding="utf-8").read()
if "## 291. v278" not in s:
    s = s.rstrip("\n") + "\n\n" + sec
    io.open(p, "w", encoding="utf-8", newline="\n").write(s)
    print("appended", s.count("\n")+1)
else: print("already")
