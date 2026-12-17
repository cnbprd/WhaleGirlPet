# 24 h 浸泡重跑 #2（2026-12-01 15:09）

首轮 `soak_24h_payload_iso` 在 11.4 h 中断，已证实为 agent runtime `destroy_instance` / `instance_group:destroy`，不是 payload 崩溃，见 `docs/soak-abort-2026-12-01.md`。本轮从零重跑，**不复用首轮数据**。

## 现场

- tag：`soak_24h_payload_iso2`
- 启动：2026-12-01 15:09:01
- 应用：`F:\WhaleGirlPetInstallTest\soakpayload_iso\pet_soak.exe`
- app PID：31452
- runner PID：2668
- 模式：`minimized`；标题 `WhaleSoakIso2_20261201`
- 采样间隔：30 s；duration：86,400 s
- 预计结束：2026-12-02 15:09:01
- 监控：`3d\tools\soak_process_monitor.ps1`，日志 `3d\longrun_soak_24h_payload_iso2.monitor.log`

## runner 改动

`3d\tools\emotion_longrun.py` 新增：

- 每样本 `.beat` 心跳（不依赖 5 分钟 checkpoint）
- `psutil.NoSuchProcess` 转为明确的 `status=error`
- 错误摘要含 `error_type`、`last_elapsed_s`、`returncode`、`finished_at`

受控短测（20 s 后强制结束 app）：

```text
status=error
error_type=RuntimeError
error=RuntimeError('app process disappeared at 15.2s')
last_elapsed_s=10.0
returncode=4294967295
```

说明退出捕获生效；这不是 24 h 结论。

## 当前

15:09:34 首个心跳：`elapsed_s=30.1`，RSS 99.6 MB；监控 15:09:54 记录 `alive`、`runner_alive=True`。

15:13:34 首个 checkpoint：10 样本、`elapsed_s=270.2`、RSS 94.8 MB、CPU 24.4%、FPS 18.7、`healthy=true`；app 31452 / runner 2668 均存活。

**15:41 本轮中断**：最后 JSON 15:38:34（60 样本 / 1,770 s），监控最后 15:40:56 仍是 `alive`，app/runner/cmd/monitor 同时消失；无 `app_gone`、无 WER、无错误输出。已证实为豆包客户端更新重启清理 agent 进程树，见 `docs/soak-abort-2-2026-12-01.md`。24 h 未完成，不能写 PASS。
