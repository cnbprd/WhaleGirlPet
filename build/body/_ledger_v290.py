import io
p=r"F:\WhaleGirlPet\docs\b1-v22-audit-20261216\README.md"
sec=r"""## 303. v290 干净构建验证 — 从未改动私有基线完整复制 win-shell，应用最新合集后全新 CMake/Ninja 编译通过并隐藏运行 exit 0（2026-12-20）

在公开仓临时目录 `build/route_b/v290_clean` 完整复制 `F:\whale3d\WhaleGirl3DEngine\hosts\win-shell`（不含 build 目录，未写私有仓），`git init` 后对最新合集 `whale3d-shell-v248-v270-cumulative.patch`：`git apply --check=0`、`apply=0`，结果 `main.cpp` SHA256 `88CA5F9A4330910C1BA36020070A444E438D681C9F4740768C9156B1B02B7396`。用副本自带 `build.ps1` + 公开 w64devkit + 只读 SDK `stage-0.133.0` 在 `build/route_b/v290_build` 全新配置编译（10 个 target，含 RC 对象/全部 shell cpp/main.cpp 链接）：`build_exit=0`，生成 `whale3d.exe` 3,610,895 B SHA256 `E86551B0464DD4BAB23AD1D8E4BD9F82226402B39D0D9965F68D7B5238C74C7B`，并复制 `wg3d.dll`/`SDL3.dll`。用 `--headless --duration=1.0 --fixed-dt=1/30`（`headless=true` 时主窗口 `hidden`，不弹可见窗口）加载 adult v218：exit 0，`summary mode=headless frames=60 gl_error=0x0 center_alpha=255`。日志 `build/route_b/v290_clean_build.log`、`v290_clean_headless.log`。说明：这是干净编译与隐藏加载验证，不等于真实可见桌面窗口交互 E2E；产品壳应用补丁仍待明确授权。
"""
s=io.open(p,encoding="utf-8").read()
if "## 303. v290" not in s:
    io.open(p,"w",encoding="utf-8",newline="\n").write(s.rstrip("\n")+"\n\n"+sec)
    print("ledger appended")
else: print("already")
