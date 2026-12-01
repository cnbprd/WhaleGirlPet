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

## 判定

进程在 11.4 h 左右消失，日志末尾 FPS 正常、无崩溃转储、无错误输出。**无法区分“外部终止”与“静默退出”**；同机曾发生过按进程名清理的 decouple 自动化，但这次没有抓到命令行，不能写成已证实。

**这 11.4 h 数据只能证明 11.4 h 内稳定，不是 24 h PASS。** 必须从零重跑完整 24 h；下一次 runner 要先补进程退出记录，避免再次只留下 `status=running` 的冻结 JSON。
