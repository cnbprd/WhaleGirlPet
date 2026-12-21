# GUI Agent 干净数据目录验证（v3.3 observe）

日期：2026-11-30 21:34

## 目的

上一轮默认账号 GUI 测试可能把 16:38–16:45 的旧聊天带进云端 6 条历史窗口。本轮用干净的 `APPDATA` 重跑，确认空历史下的 GUI Agent 行为，不改真实账号数据。

## 方法

- 启动前把子进程 `APPDATA` 指向空目录 `F:\WhaleGirlPet\build\gui_clean_data`
- `WHALE3D_PET=off`，工作目录 `F:\WhaleGirlPet\app`
- 真实应用父 PID 25768，GUI 子进程 PID 27060
- 聊天页初始为空；无真实账号 `chat_log.jsonl`、`memory.db`、历史记忆
- 合成问句：`现在几点`
- 测试后停止进程并删除干净目录

## 结果

```text
我：现在几点
暝月：现在21:34，暝月给你报个时间，巴适得很哦！
状态：云端
```

![GUI Agent 干净目录验证](gui-agent-clean-v3.3-observe.png)

## 隔离

- 真实账号 `F:\WhaleGirlPetApp\accounts\default\chat_log.jsonl` 最后两条仍是 21:28 的旧合成问答，本轮没有写入
- 干净目录已删除
- 截图只保留本轮合成问答

## 边界

这是空历史下单轮 GUI Agent 验证；多轮记忆、输出质量和 C++ 运行时 WGM 哈希仍未覆盖。
