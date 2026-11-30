# 鲸鱼娘 3D v3.3 24 小时浸泡（payload）

## 结论（进行中）

- 正式浸泡任务：`WhaleGirlSoak24hPayload`，tag `soak_24h_payload_task`。
- 启动时间：2026-11-30 17:54:18；预计结束 2026-12-01 17:54:18。
- 被测对象不是源码目录的 `3d\whale3d.exe`，而是**测试安装器安装后的 payload**：
  - 安装器 `dist\3d\WhaleGirlPet-Setup-3.3.0-observe.exe`
  - 安装目录 `F:\WhaleGirlPetInstallTest\soakpayload`
  - `whale3d.exe` 1,379,840 B / SHA-256 `56B42DD3BAB62F41995DB363CD4F6BEA79911DA234BB00F57E0646DCBC1E99BD`
  - `whale_girl.wgm` 7,249,597 B / SHA-256 `A6CFF46C…4CDDD`
- 启动日志确认：`Content manifest: verified package hashes`、55,126 triangles、65 joints、4/4 spring chains。
- 模式：`minimized`（窗口最小化，渲染继续，不占用桌面）。

## 为什么先跑了 20 分钟源码构建

源码目录的 `3d\whale3d.exe` 是 15:14 的本地构建，1,397,760 B / SHA-256 `0A600608…`，与安装器 payload `56B42DD3…` 不同。用它跑 20 分钟只能证明源码树稳定，不能代表发布候选。

源码构建预跑 `WhaleGirlSoak24hObserve3` 在 17:37:59–17:54 跑了 30 个样本：

- RSS 50.9 MB，CPU 5.1%，FPS 均值 28.08，`healthy=true`
- 证据：`source-build-20min.json`、`source-build-20min.log`、`health_0020.json`

随后停止该预跑，改装 payload 并重新计时。`source-build-20min.*` 仅作诊断，不计入最终 24 h。

## 为什么是第三次尝试

前两次都在启动后约 1–3 分钟以 `psutil.NoSuchProcess` 结束，日志末尾 FPS 仍为 26–29、弹簧仍 4/4 链，未留下 WER 或 crash dump。

旧任务 `WhaleGirlSoak24hObserve2` 带 `StopOnIdleEnd=true`，用户回到桌面时任务计划可能终止任务；这一点无法从事后日志区分。新任务已显式关闭：

- `StopOnIdleEnd=false`
- `DisallowStartIfOnBatteries=false`
- `StopIfGoingOnBatteries=false`
- `ExecutionTimeLimit=PT0S`

## 定位：离屏模式本身不可用

同一份二进制、同一组情绪/注视/倾斜包，做了三组隔离对照：

| 模式 | 时长 | 结果 |
| --- | --- | --- |
| `visible` | 180 s | 完成，18 样本，`alive_after_soak=true` |
| `offscreen`（`SetWindowPos(-6000,-6000)`） | 180 s | 约 60 s 死亡，5 样本，`psutil.NoSuchProcess` |
| `minimized`（`ShowWindow(SW_MINIMIZE)`） | 120 s | 完成，12 样本，`alive_after_soak=true`，FPS 23.6–29.0 |
| `minimized` + payload 24 h | 进行中 | 启动 manifest 校验通过 |

因此 24 h 浸泡改用最小化模式。离屏模式在约 60 s 被终止的具体原因尚未确认；应用日志没有退出原因，系统日志没有崩溃事件，进程像是被正常关闭或外部终止。该问题保留为 v3.3 已知问题，不影响本次稳定性验收，但不能把“离屏 24 h”写成已通过。

## 资产完整性

`3d\assets\models\whale_girl.wgm` 与安装 payload 均为：

- 7,249,597 B
- SHA-256 `A6CFF46C4F28EE99A4AEFD5FF6BA27CDCAA7B49B279D4C4C1C53832245F4CDDD`

2026-11-30 17:21 仓库该文件曾被外部进程改写成 2,988,136 B，并生成 `.wgm.v4.bak` 与 `.tex*.msz` sidecar；已用备份恢复，当前 `git status -- 3d/assets/models` 干净。本目录的 `wgm.sha256` 是启动前快照。

## 复现与监控

任务计划实际执行 `3d\tools\soak_24h_payload_task.cmd`：

```bat
set "WHALE3D_LONGRUN_SECONDS=86400"
set "WHALE3D_LONGRUN_TAG=soak_24h_payload_task"
set "WHALE3D_LONGRUN_SAMPLE=30"
set "WHALE3D_LONGRUN_OFFSCREEN=0"
set "WHALE3D_LONGRUN_MINIMIZE=1"
set "WHALE3D_EXE=F:\WhaleGirlPetInstallTest\soakpayload\whale3d.exe"
.venv\Scripts\python.exe 3d\tools\emotion_longrun.py
```

健康检查：

```powershell
3d\tools\check_soak_status.ps1 -TaskName WhaleGirlSoak24hPayload -Tag soak_24h_payload_task -Json
```

当前检查点：`3d\longrun_soak_24h_payload_task.json`；日志：`3d\longrun_soak_24h_payload_task.log`。

## 本目录证据

- `launch.json`、`health_0005.json`：源码预跑启动与第 5 分钟
- `source-build-20min.json/.log`、`health_0020.json`：源码预跑 20 分钟
- `task.xml`、`soak_24h_observe3_task.cmd`：源码预跑任务
- `wgm.sha256`：启动前 WGM 快照
- payload 任务的证据在 `docs\soak-payload-v3.3-observe-2026-11-30\`

## 前两次失败证据

- `docs\soak-observe-aborted-2026-11-30\`
- `docs\soak-observe2-aborted-2026-11-30\`
