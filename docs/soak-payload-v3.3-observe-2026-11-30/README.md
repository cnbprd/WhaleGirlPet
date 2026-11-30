# v3.3 observe payload 24 小时浸泡

## 结论（24 h 进行中）

- 第一轮 `WhaleGirlSoak24hPayload`（17:54:18 启动，tag `soak_24h_payload_task`）已判定为**外部干扰导致的假失败**，不是 payload 自身崩溃。
- 现场：同一仓库的并行 decouple 自动化在 18:05–18:18 连续构建 `build\decouple\whale3d-step59..62.exe`；payload 进程在 40 s / 62 s / 100 s / 130 s / 540 s 随机消失，退出码 `-1`，日志末尾 FPS 仍正常，无 WER、无 crash dump。
- 隔离对照：把安装后的 payload 复制到 `F:\WhaleGirlPetInstallTest\soakpayload_iso`，只把 `whale3d.exe` 改名为 `pet_soak.exe`（字节与哈希不变），`minimized` 跑 10 分钟通过：20 个样本，RSS 145.4–146.5 MB，FPS 19.4–29.1 / 均值 28.14，`alive_after_soak=true`。证据见 `probe_iso10.json`、`probe_iso10.log`。
- 当前正式长稳：`soak_24h_payload_iso`，2026-11-30 18:42:54 启动，预计 2026-12-01 18:42:54 结束；runner PID 8184，app PID 28384（`pet_soak.exe`），模式 `minimized`。
- 18:57:27 第 30 个样本：RSS 93.6 MB，CPU 5.6%，FPS 26.3–29.0，进程 `Responding=true`；窗口标题已在运行中改为 `WhaleSoakIso_20261130`，避开外部按「鲸鱼娘」标题清理。
- 19:02:27 第 40 个样本：RSS 93.6 MB，CPU 6.2%，进程仍存活。
- 19:12:27 第 60 个样本：RSS 89.3 MB，CPU 5.7%，FPS 均值 28.32，`check_soak_status.ps1 -Detached` 返回 `healthy=true`，已连续 30 分钟。
- 18:57 起 runner 已改为按 PID 找窗口（`find_window(pid)`），不再依赖窗口标题；该改动已提交，但当前 24 h 进程启动时加载的是旧代码，标题已在外部改好。

## 被测对象

不是源码目录的 `3d\whale3d.exe`，而是测试安装器安装后的真实 payload：

- 安装器：`dist\3d\WhaleGirlPet-Setup-3.3.0-observe.exe`
- 原始安装目录：`F:\WhaleGirlPetInstallTest\soakpayload`
- 隔离副本：`F:\WhaleGirlPetInstallTest\soakpayload_iso`
- `whale3d.exe` → 副本内改名 `pet_soak.exe`：1,379,840 B / SHA-256 `56B42DD3BAB62F41995DB363CD4F6BEA79911DA234BB00F57E0646DCBC1E99BD`
- `whale_girl.wgm`：7,249,597 B / SHA-256 `A6CFF46C4F28EE99A4AEFD5FF6BA27CDCAA7B49B279D4C4C1C53832245F4CDDD`

启动日志已确认：

```text
Content manifest: verified package hashes
Cooked model loaded: assets/models/whale_girl.wgm (55126 triangles, 85 joints, 19 meshes)
Model loaded: assets/models/whale_girl.wgm (55126 triangles, 65 joints, 114 morph targets, 0 animations)
Springs mapped: 4/4 chains (noRoot=0, noSelf=0)
```

## 为什么改名

同一台机器、同一个 `F:\WhaleGirlPet` 仓库里有另一条 decouple 自动化在工作：

- `build\decouple\whale3d-step50..62.exe` 在 17:17–18:18 连续构建；
- `build\decouple\whale3d.log` 显示它在跑 headless 截图和 scene 实验；
- 它很可能用 `taskkill /IM whale3d.exe` 或按窗口名清理进程，正好杀到并行浸泡的 payload。

改名 `pet_soak.exe` 后 10 分钟无异常；24 h 继续用这个隔离副本。**不要**把它当成 payload 内容变化：文件字节和哈希完全一致，只是文件名不同。

## 24 h 任务设置

- `WHALE3D_LONGRUN_SECONDS=86400`
- `WHALE3D_LONGRUN_TAG=soak_24h_payload_iso`
- `WHALE3D_LONGRUN_SAMPLE=30`
- `WHALE3D_LONGRUN_OFFSCREEN=0`
- `WHALE3D_LONGRUN_MINIMIZE=1`
- `WHALE3D_EXE=F:\WhaleGirlPetInstallTest\soakpayload_iso\pet_soak.exe`

启动脚本：`3d\tools\soak_24h_payload_task.cmd`（已改为隔离副本路径）。

## 监控

```powershell
& .\3d\tools\check_soak_status.ps1 -TaskName WhaleGirlSoak24hPayload -Tag soak_24h_payload_iso -ProcessName pet_soak -Detached -Json
Get-Content F:\WhaleGirlPet\3d\longrun_soak_24h_payload_iso.json -Raw
Get-Process pet_soak | Select-Object Id,StartTime,Responding
Get-Content F:\WhaleGirlPet\3d\longrun_soak_24h_payload_iso.log -Tail 5
```

`check_soak_status.ps1` 新增 `-ProcessName` 与 `-Detached`：隔离副本不是计划任务启动、进程名也不是 `whale3d`，旧检查器会把 `healthy` 误判为 false；现在按指定进程名和 checkpoint PID 判定。

检查点文件每 10 个样本（300 s）落盘一次；最终 JSON 在 24 h 结束后写入 `status=done` 与 RSS/FPS 汇总。

## 本目录证据

- `launch.json`：第一轮启动摘要
- `health_0005.json`：第一轮第 5 分钟健康检查
- `task.xml`：第一轮计划任务定义
- `soak_24h_payload_task.cmd`：当前启动脚本（已指向隔离副本）
- `exe.sha256`、`wgm.sha256`：payload 哈希
- `probe_iso10.json`、`probe_iso10.log`：改名隔离副本 10 分钟通过证据

## 关联

- 源码构建 20 分钟预跑与离屏问题：`docs\soak-observe3-2026-11-30\`
- 前两次失败：`docs\soak-observe-aborted-2026-11-30\`、`docs\soak-observe2-aborted-2026-11-30\`
- 发布门禁：`docs\release-gate-v3.3-observe.md`
