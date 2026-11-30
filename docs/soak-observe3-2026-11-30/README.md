# 鲸鱼娘 3D v3.3 24 小时浸泡（Observe3）

## 结论（进行中）

- 任务 `WhaleGirlSoak24hObserve3`，tag `soak_24h_observe3_task`，2026-11-30 17:37:59 启动。
- 模式：`minimized`（窗口最小化，渲染继续，不占用桌面）。
- 时长：86,400 s；预计 2026-12-01 17:37:59 结束。
- 第 5 分钟检查：10 个样本，RSS 89.5 MB，CPU 5.0%，FPS 均值 28.11，`healthy=true`。
- 进程：`whale3d.exe` PID 8872；父链 `python.exe(20984) -> python.exe(10872) -> cmd.exe(28564) -> svchost.exe(2136)`。

## 为什么是第三次尝试

前两次都在启动后约 1–3 分钟以 `psutil.NoSuchProcess` 结束，日志末尾 FPS 仍为 26–29、弹簧仍 4/4 链，未留下 WER 或 crash dump。

旧任务 `WhaleGirlSoak24hObserve2` 还带 `StopOnIdleEnd=true`，用户回到桌面时任务计划可能终止任务；这一点无法从事后日志区分。新任务已显式关闭：

- `StopOnIdleEnd=false`
- `DisallowStartIfOnBatteries=false`
- `StopIfGoingOnBatteries=false`
- `ExecutionTimeLimit=PT0S`

## 定位：离屏模式本身不可用

同一份 `3d\whale3d.exe`、同一组情绪/注视/倾斜包，做了三组隔离对照：

| 模式 | 时长 | 结果 |
| --- | --- | --- |
| `visible` | 180 s | 完成，18 样本，`alive_after_soak=true` |
| `offscreen`（`SetWindowPos(-6000,-6000)`） | 180 s | 约 60 s 死亡，5 样本，`psutil.NoSuchProcess` |
| `minimized`（`ShowWindow(SW_MINIMIZE)`） | 120 s | 完成，12 样本，`alive_after_soak=true`，FPS 23.6–29.0 |
| `minimized` + 24 h | 进行中 | 第 5 分钟健康 |

因此 24 h 浸泡改用最小化模式。离屏模式在约 60 s 被终止的具体原因尚未确认；应用日志没有退出原因，系统日志没有崩溃事件，进程像是被正常关闭或外部终止。该问题保留为 v3.3 已知问题，不影响本次稳定性验收，但不能把“离屏 24 h”写成已通过。

## 资产完整性

`3d\assets\models\whale_girl.wgm`：

- 7,249,597 B
- SHA-256 `A6CFF46C4F28EE99A4AEFD5FF6BA27CDCAA7B49B279D4C4C1C53832245F4CDDD`

2026-11-30 17:21 该文件曾被外部进程改写成 2,988,136 B，并生成 `.wgm.v4.bak` 与 `.tex*.msz` sidecar；已用备份恢复，当前 `git status -- 3d/assets/models` 干净。本目录的 `wgm.sha256` 是浸泡启动前的快照。

## 复现与监控

启动命令（任务计划实际执行）：

```bat
set "WHALE3D_LONGRUN_SECONDS=86400"
set "WHALE3D_LONGRUN_TAG=soak_24h_observe3_task"
set "WHALE3D_LONGRUN_SAMPLE=30"
set "WHALE3D_LONGRUN_OFFSCREEN=0"
set "WHALE3D_LONGRUN_MINIMIZE=1"
set "WHALE3D_EXE=F:\WhaleGirlPet\3d\whale3d.exe"
.venv\Scripts\python.exe 3d\tools\emotion_longrun.py
```

健康检查：

```powershell
3d\tools\check_soak_status.ps1 -TaskName WhaleGirlSoak24hObserve3 -Tag soak_24h_observe3_task -Json
```

当前检查点文件：`3d\longrun_soak_24h_observe3_task.json`；日志：`3d\longrun_soak_24h_observe3_task.log`。

## 本目录证据

- `launch.json`：启动时的 runner 摘要
- `health_0005.json`：第 5 分钟健康检查
- `task.xml`：任务计划完整定义
- `soak_24h_observe3_task.cmd`：实际启动脚本
- `wgm.sha256`：启动前 WGM 字节数与哈希

## 前两次失败证据

- `docs\soak-observe-aborted-2026-11-30\`
- `docs\soak-observe2-aborted-2026-11-30\`
