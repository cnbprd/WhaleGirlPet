# 24 h 浸泡重跑 #3（计划任务）

前两轮都在进程树被整体清理时中断。本轮改由 Windows Task Scheduler 启动，不再挂在 agent 的 PowerShell 下。

## 现场

- 计划任务：`WhaleGirlSoak24hPayload2`
- 启动：2026-12-01 19:43:19（任务），应用 19:43:22
- tag：`soak_24h_payload_iso3`
- 脚本：`3d\tools\soak_24h_payload_iso3_task.cmd`
- app PID：31828
- 父链：`svchost.exe (Task Scheduler) -> cmd.exe -> python.exe -> pet_soak.exe`
- 模式：`minimized`；标题 `WhaleSoakIso3_20261201`
- 预计结束：2026-12-02 19:43:22
- 心跳：19:43:54，`elapsed_s=30.0`，RSS 97.7 MB
- 首个 checkpoint：19:47:55，10 样本、`elapsed_s=270.1`，app 31828 存活
- 19:49:54 心跳：`elapsed_s=390.1`，RSS 77.9 MB
- 19:56:05 现场：app 31828 存活，20 样本、`elapsed_s=750.0`，RSS 55.7 MB，CPU 30%；日志最后 19:56:06，`.beat` 19:55:54
- 19:50 的定时触发未产生第二个实例；`Get-ScheduledTaskInfo` 的 `LastTaskResult=2147946720` 来自这次被 `IgnoreNew` 拒绝的重复触发，不是 app 退出码。任务状态仍是 `Running`，原实例从 19:43:22 持续运行。

## 判定

已结束并通过：

- 结束：2026-12-02 19:43:29 +08:00
- `status=done`、`valid=true`、`issues=[]`、`alive_after_soak=true`
- 样本：2,880（要求 ≥2,879；最后样本 elapsed 86,370.1 s）
- RSS：89.2 → 23.5 MB（Δ −65.7 MB）
- FPS：min 0.3 / max 28.7 / avg 20.86 / last 21.1
- `final.err.log`：0 行

证据归档：`docs\soak-payload-v3.3-observe-2026-12-01\`（`final.json`、`final.log`、`final.err.log`、`final.beat`、`final-check.json`、`README.md`）。

本轮只覆盖测试安装器 `0cdfc60` payload；任何新模型或新 payload 都需要重跑 24 h。
