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

24 h 尚未完成，不能写 PASS。本轮的关键差异是**父进程是计划任务服务**，不是 agent shell；如果任务仍被外部清理，下一次现场会保留 `status=error` 或 `.beat` 时间。
