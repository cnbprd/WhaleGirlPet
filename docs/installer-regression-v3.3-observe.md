# v3.3.0-observe 3D 测试安装器回归（2026-11-30）

范围：只验证 3D 核心包（`whale3d.exe` + 资产 + SDL3）；Python 应用、聊天 Agent、记忆库不在这个安装包里。

## 输入

| 项 | 值 |
|---|---|
| 来源 CI | run `46384981423`（commit `0cdfc60`），全绿 |
| payload ZIP | `whale3d-whale-girl-v3.3-observe.zip`，**6,552,202 B**，SHA256 `20DFDC8B5F8701393371446BCEE783465E1F9DFC98C7DC4AFEEA9B18B1C7028D` |
| ZIP 内 `whale_girl.wgm` | **7,249,597 B**，SHA256 `A6CFF46C4F28EE99A4AEFD5FF6BA27CDCAA7B49B279D4C4C1C53832245F4CDDD` |
| ZIP 内 `whale3d.exe` | **1,379,840 B**，SHA256 `56B42DD3BAB62F41995DB363CD4F6BEA79911DA234BB00F57E0646DCBC1E99BD` |

## 安装器

- 构建命令：`.\installer\build_3d_installers.ps1 -Only 3.3.0-observe`
- 隔离 AppId：`WhaleGirlPet3D-Test-Observe`，不碰真实 `WhaleGirlPet3D`（`F:\WhaleGirlPetApp`，3.2.0）
- 输出：`dist\3d\WhaleGirlPet-Setup-3.3.0-observe.exe`，**7,041,236 B**
- SHA256：`108A644FC82B2EC572FC088BAC07ADAD0D5CB50E73FECD48E4AEC5F4C6AE135D`
- 安全默认目录：`BuildSuffix` 非空（测试构建）时默认落到 `%LOCALAPPDATA%\{AppId}`，不再用 `F:\WhaleGirlPetApp`；生产构建仍保持 F 盘默认。实测安装前后真实安装的 `whale3d.exe` 时间戳不变（`2026-11-28 14:33:40`）。

## 实测

1. **静默安装（最终构建，不带 `/DIR`）**：`/VERYSILENT /SUPPRESSMSGBOXES /NORESTART`，exit **0**；落到 `C:\Users\<user>\AppData\Local\WhaleGirlPet3D-Test-Observe`，未触碰真实安装。
2. **安装内容**：`whale3d.exe`、`SDL3.dll`、`assets/models`、`assets/2d_bridge`、`assets/ui`、`README.md`、`content.json`、`LICENSE`、`THIRD_PARTY_NOTICES.txt` 均在；`whale3d.exe` 与 `whale_girl.wgm` 哈希与 payload 一致。
3. **包内 manifest**：安装版 `whale3d.exe --headless --frames=60 --no-render` exit **0**，日志 `Content manifest: verified package hashes`。
4. **真实渲染启动**：同一 exe payload 在显式 `/DIR` 的上一轮安装上实测（payload 哈希与最终包一致，最终包只改了安装器 Code 段）：`Cooked model loaded: assets/models/whale_girl.wgm (55126 triangles, 85 joints, 19 meshes)`；`Model loaded: ... (55126 triangles, 65 joints, 114 morph targets, 0 animations)`；`Springs mapped: 4/4 chains (noRoot=0, noSelf=0)`；`Spring bones: 4 chains, vrm=1`；运行 9 s 采样 **28.6–29.5 fps**。
5. **卸载**：`unins000.exe /VERYSILENT /SUPPRESSMSGBOXES /NORESTART`，exit **0**；注册表 `WhaleGirlPet3D-Test-Observe_is1` 已删除；payload 清空。

证据：`docs/installer-regression-v3.3-observe/install_observe.log`（最终构建安装）、`whale3d_default.log`（最终构建 60 帧）、`whale3d.log` 与 `install_smoke.json`（显式 `/DIR` 那轮的真实启动）、`setup.sha256`。

## 未覆盖

- 没有从真实 `WhaleGirlPet3D` 安装做覆盖升级；独立 AppId 的 3.2→3.3 覆盖升级已另测，见 `docs/upgrade-regression-v3.2-to-v3.3.md`。
- 安装器仍未签名，Windows SmartScreen 仍会提示未知发布者。
- 没有跑 24 h 浸泡；安装器回归不等于长稳通过。
- Python 应用/Agent 没有进安装包，真机聊天验收是源码运行，不是安装版。
