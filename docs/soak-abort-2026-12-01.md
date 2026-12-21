# 24 h 浸泡中断记录（2026-12-01）

## 事实

- tag：`soak_24h_payload_iso`
- 启动：2026-11-30 18:42:54
- 最后样本：2026-12-01 06:07:27，样本 1,370，`elapsed_s=41070.1`（约 11.4 h）
- 应用日志最后写入：2026-12-01 06:12:24
- `.err.log`：0 B
- `pet_soak.exe` / runner 当前均不存在
- `check_soak_final.py`：`valid=false`、`status=running`（JSON 未收尾）、样本 1,370 < 期望 2,881

## 排查

- Application 日志：06:00–06:20 无 1000/1001/1026 崩溃事件
- Windows Defender：06:01 仅健康报告，无查杀/隔离事件
- System：无重启、关机、睡眠/唤醒事件
- Task Scheduler：当前 24 h 不是由 `WhaleGirlSoak24hPayload` 任务启动；该任务最后运行仍是 11-30 17:54，结果 1，与本轮无关
- 现场没有 runner 的 `NoSuchProcess` traceback；`build\soak_24h_payload_task_launcher.log` 是 11-30 18:03 首次失败留下的旧文件，不是本轮

## 已证实原因

2026-12-01 06:12:24，agent runtime 收到并执行了实例销毁：

```text
06:12:24.678  local_runtime:destroy_instance        task_id=299149
06:12:24.698  file_worker_stopped                   active_count=7
06:12:25.861  local_runtime:instance_group:destroy  task_id=299153
```

应用日志最后一条也停在 `06:12:24`。这说明不是 payload 崩溃，而是承载浸泡进程的 agent runtime 实例组被销毁，`pet_soak.exe`、runner 及其子进程随进程树一起消失。现场没有 WER、Defender、重启/关机事件，也没有 runner 的 `NoSuchProcess` traceback，和“父运行时被整体拆掉”的形态一致。

销毁由 agent runtime 的 `destroy_instance` / `instance_group:destroy` 触发；日志没有记录调用方的人类可读名称，因此不能再往上归因到某个具体按钮或某个外部程序，但“父运行时销毁”这一层已经证实。

## 判定

进程在 11.4 h 左右消失，日志末尾 FPS 正常、无崩溃转储、无错误输出。**根因是 agent runtime 实例被销毁，不是 payload 崩溃。**

**这 11.4 h 数据只能证明 11.4 h 内稳定，不是 24 h PASS。** 必须从零重跑完整 24 h；下一次 runner 要先补进程退出记录，避免再次只留下 `status=running` 的冻结 JSON。24 h 必须脱离 agent runtime 的进程树（计划任务或独立服务），不能从 agent 的 shell 启动。
