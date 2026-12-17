# 3.2.0-sprite → 3.3.0-observe 覆盖升级回归（2026-11-30）

范围：只用独立 AppId `WhaleGirlPet3D-Test-Upgrade` 验证同 AppId 的覆盖升级；不碰真实 `WhaleGirlPet3D` 安装。

## 基线

| 项 | 值 |
|---|---|
| 3.2.0-sprite 安装器 | `WhaleGirlPet-Setup-3.2.0-upgrade-from.exe`，**4,791,239 B**，SHA256 `B68A525751EA291760B9A6622E8DBD06614D86DCFB54BA60F993422A525B8F40` |
| 3.2 安装后 `whale3d.exe` | **1,370,112 B**，`3.2.0.0`，SHA256 `74E685696E6CC398FD9F8AC0420578FD16512921F1654157C7F81B632EF1F893` |
| 3.2 安装后 WGM | 不存在（3.2 直接加载 VRM/GLB） |
| 3.3.0-observe 安装器 | `WhaleGirlPet-Setup-3.3.0-upgrade-to.exe`，**7,041,242 B**，SHA256 `415F850AB5F39113D4BCD38FE76631819BA1717FF2A0A3927FEE11F544A2E805` |

## 步骤

1. 静默安装 3.2 到 `F:\WhaleGirlPetInstallTest\upgrade`，exit **0**；注册表 `WhaleGirlPet3D-Test-Upgrade_is1` 指向该目录，版本 `3.2.0`。
2. 不带 `/DIR` 覆盖安装 3.3：安装器通过已有 AppId 识别到旧目录，仍装回 `F:\WhaleGirlPetInstallTest\upgrade`（没有落到测试默认的 `%LOCALAPPDATA%`），exit **0**。
3. 升级后核对：
   - `whale3d.exe` **1,379,840 B**，`3.3.0.0`，SHA256 `56B42DD3BAB62F41995DB363CD4F6BEA79911DA234BB00F57E0646DCBC1E99BD`
   - `assets/models/whale_girl.wgm` **7,249,597 B**，SHA256 `A6CFF46C4F28EE99A4AEFD5FF6BA27CDCAA7B49B279D4C4C1C53832245F4CDDD`
   - 注册表版本 `3.3.0`
4. 启动核验：
   - `--headless --frames=60 --no-render` exit **0**，`Content manifest: verified package hashes`
   - 真实渲染：`Springs mapped: 4/4 chains`、`Cooked model loaded ... (55126 triangles, 85 joints, 19 meshes)`、`Model loaded ... (55126 triangles, 65 joints, 114 morph targets, 0 animations)`、`Spring bones: 4 chains, vrm=1`；采样 **26.2–28.9 fps**
5. 卸载：`unins000.exe /VERYSILENT /SUPPRESSMSGBOXES /NORESTART`，exit **0**；注册表键删除，payload 清空。
6. 真实安装 `F:\WhaleGirlPetApp` 全程保持 `3.2.0.0`、时间戳 `2026-11-28 14:33:40` 未变。

证据：`install_320.log`、`install_330.log`、`whale3d_upgraded.log`。

## 未覆盖

- 只测了 3.2.0-sprite → 3.3.0-observe，不测降级或跨大版本回滚。
- 安装器仍未签名。
- 没有跑 24 h 浸泡；升级成功不等于长稳通过。
- Python 应用/Agent 不在这个安装包里，升级只覆盖 3D 核心。
