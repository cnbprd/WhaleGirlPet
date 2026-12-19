import io
p = r"F:\WhaleGirlPet\docs\b1-v22-audit-20261216\README.md"
sec = r"""## 262. v248 补丁临时副本编译验证 — 与私有仓 0.133 SDK 同工具链构建通过，基线可复现（2026-12-20）

**目的.** 在不改私有仓的前提下，验证节 261 的 `docs/patches/v248-shell-wave-endbone.patch` 不只是文本可 `apply --check`，还能在私有仓同款 SDK/工具链下编译并产出可用壳。**私有仓仍只读，未应用补丁、未重编其工作区。**

**方法.** 把私有仓 `hosts/win-shell/` 整目录复制到公开仓被忽略的 `build/route_b/shellsrc_v248/`；CMake 指向私有仓只读安装前缀 `build/dist/stage-0.133.0`，`CMAKE_CXX_COMPILER` 用公开仓 w64devkit g++，构建目录 `build/route_b/shellbuild_v248/`（Ninja、Release）。先对复制的 `main.cpp` 做与补丁相同的单行替换：`kRigs` 第一条 `{"RightArm","RightForeArm","RightHand"}` → `{"RightArm","RightForeArm","J_Bip_R_Hand"}`（Python 确认原串只出现 1 次；注：该文件其他 1745/2303/2306 行也有 `RightHand` 字符串，均属别的链/日志，不属于本补丁）。

**结果.**

| 项 | 结果 |
|---|---|
| CMake configure / Ninja build | **0 / 0**；`whale3d.exe` 重新链接成功 |
| 补丁后壳 | 3,608,207 B，SHA256 `478b0175cfd11d4f4ea662cdec4051bd82cb676eaf77ec5e5dbb782012744935` |
| 基线对照（未改源码原样复制编译） | 3,608,207 B，SHA256 `2e32c29f9ca8cf3fc710dfccc57ab28817bf3c17341530ee2bd86818cc5e219f`，与私有仓 `build/win-shell-0131/whale3d.exe`、`build/win-shell-0133/whale3d.exe` **三处同哈希** |
| 预检前后私有仓 `git status --porcelain` | 均为 **29 行**，工作区未变 |

**说明与边界.** ① 基线源码可复现私有仓现成 exe 的同哈希，说明临时复制 + 公开 w64devkit + 私有 stage-0.133.0 的构建路径可信；补丁后哈希变化且链接成功，证明该单行改动可编译。② 仅编译验证，未在临时壳上跑真实窗口 pat 抓帧，也未运行 patched shell；`WHALE3D_WAVE` 在无头/无点击下不会自动触发，需要窗口点击头部，留待应用补丁到私有仓并获准运行后做 E2E。③ 临时目录均在 `build/route_b/`（gitignore），不入库；私有仓仍未触碰。下一节号 263。
"""
s = io.open(p, encoding="utf-8").read()
if "## 262. v248 补丁临时副本编译验证" not in s:
    s = s.rstrip("\n") + "\n\n" + sec
    io.open(p, "w", encoding="utf-8", newline="\n").write(s)
    print("appended, lines", s.count("\n")+1)
else:
    print("already present")
