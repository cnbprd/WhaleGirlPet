# v3.3 observe payload 24 小时浸泡

## 结论（进行中）

- 任务：`WhaleGirlSoak24hPayload`
- tag：`soak_24h_payload_task`
- 启动：2026-11-30 17:54:18
- 预计结束：2026-12-01 17:54:18
- 模式：`minimized`（窗口最小化，渲染继续）
- 第 5 分钟：10 个样本，RSS 91.4 MB，CPU 4.7%，FPS 均值 27.66，`healthy=true`

## 被测对象

不是源码目录的 `3d\whale3d.exe`，而是测试安装器安装后的真实 payload：

- 安装器：`dist\3d\WhaleGirlPet-Setup-3.3.0-observe.exe`
- 安装目录：`F:\WhaleGirlPetInstallTest\soakpayload`
- `whale3d.exe`：1,379,840 B / SHA-256 `56B42DD3BAB62F41995DB363CD4F6BEA79911DA234BB00F57E0646DCBC1E99BD`
- `whale_girl.wgm`：7,249,597 B / SHA-256 `A6CFF46C4F28EE99A4AEFD5FF6BA27CDCAA7B49B279D4C4C1C53832245F4CDDD`

启动日志已确认：

```text
Content manifest: verified package hashes
Cooked model loaded: assets/models/whale_girl.wgm (55126 triangles, 85 joints, 19 meshes)
Model loaded: assets/models/whale_girl.wgm (55126 triangles, 65 joints, 114 morph targets, 0 animations)
Springs mapped: 4/4 chains (noRoot=0, noSelf=0)
```

## 任务设置

- `StopOnIdleEnd=false`
- `DisallowStartIfOnBatteries=false`
- `StopIfGoingOnBatteries=false`
- `ExecutionTimeLimit=PT0S`
- `MultipleInstancesPolicy=IgnoreNew`
- 触发：2026-12-31 23:59（一次性，避免 24 h 内重复启动）

## 监控

```powershell
3d\tools\check_soak_status.ps1 -TaskName WhaleGirlSoak24hPayload -Tag soak_24h_payload_task -Json
```

检查点：`3d\longrun_soak_24h_payload_task.json`
日志：`3d\longrun_soak_24h_payload_task.log`

## 本目录证据

- `launch.json`：启动摘要
- `health_0005.json`：第 5 分钟健康检查
- `task.xml`：任务计划完整定义
- `soak_24h_payload_task.cmd`：实际启动脚本
- `exe.sha256`、`wgm.sha256`：payload 哈希

## 关联

- 源码构建 20 分钟预跑与离屏问题：`docs\soak-observe3-2026-11-30\`
- 前两次失败：`docs\soak-observe-aborted-2026-11-30\`、`docs\soak-observe2-aborted-2026-11-30\`
- 发布门禁：`docs\release-gate-v3.3-observe.md`
