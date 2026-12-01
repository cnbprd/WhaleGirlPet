# v3.3 observe 24 h 浸泡收尾清单

用途：`soak_24h_payload_iso3` 结束后，按顺序判定、归档、更新门禁。**24 h 未结束前不要执行判定，也不要把门禁写成 PASS。**

## 1. 判定

```powershell
Set-Location 'F:\WhaleGirlPet'
& .\.venv\Scripts\python.exe 3d\tools\check_soak_final.py --tag soak_24h_payload_iso3 --json
```

必须全部满足才可写“24 h 通过”：

- `exit 0`、`valid=true`
- `status=done`
- `alive_after_soak=true`
- `samples >= 2879`（30 s 采样，24 h 期望约 2881）
- 最后样本的 elapsed 接近 86400 s
- 无 `error`，`.err.log` 为空
- RSS 无明显单调爬升；FPS 长段仍在正常区间

任一项不满足，只写“未完成/无效”，不要用新进程覆盖现场。

## 2. 归档

```powershell
$d = 'docs\soak-payload-v3.3-observe-2026-12-01'
New-Item -ItemType Directory -Force $d | Out-Null
Copy-Item 3d\longrun_soak_24h_payload_iso3.json "$d\final.json" -Force
Copy-Item 3d\longrun_soak_24h_payload_iso3.log "$d\final.log" -Force
Copy-Item 3d\longrun_soak_24h_payload_iso3.err.log "$d\final.err.log" -Force
Copy-Item 3d\longrun_soak_24h_payload_iso3.beat "$d\final.beat" -Force
```

同时保存 `check_soak_final.py --json` 的完整输出为 `final-check.json`，并把 `final.json` 的 `samples` 长度、首末 RSS、FPS min/max/avg 写进 `README.md`。

## 3. 门禁

- 通过：把 `docs/release-gate-v3.3-observe.md` 的“24 h 长稳”改为 **PASS**，证据指向 `final.json`、`final.log`、`final-check.json`。
- 未通过：改为 **FAIL / 未完成**，写清死亡时间、退出码、最后样本、是否 `alive_after_soak`；不要删除现场。
- 无论通过与否，都保持“无 tag、无 Release”。

## 4. 口径

- 本轮只覆盖测试安装器 `WhaleGirlPet-Setup-3.3.0-observe.exe` 的 payload（`0cdfc60`，exe `56B42DD3…`，WGM `A6CFF46C…`）。
- 分支已含外部 engine v0.37.0 / `daf7b2c` 等更新；**不能**把本轮结果外推到 v0.37.0。若要把 v0.37.0 当发布候选，需重出 payload、重跑安装/升级回归和新的 24 h 浸泡。
- 更早的 `WhaleGirlSoak24hPayload` 在 40 s–540 s 随机退出，是并行 decouple 自动化按 `whale3d.exe` 清进程导致的假失败；后续用隔离副本 `pet_soak.exe` 解决。**它不是 11.4 h 的 `soak_24h_payload_iso`。**
- 11.4 h 的 `soak_24h_payload_iso` 已证实为 agent runtime `destroy_instance` / `instance_group:destroy`；#2 已证实为豆包客户端更新重启清理 agent 进程树。两者都不是 payload 崩溃。
- #3 `soak_24h_payload_iso3` 由 Windows 计划任务启动，父链脱离 agent shell；前两轮数据不能复用，最终只认 #3 的 24 h 结果。
