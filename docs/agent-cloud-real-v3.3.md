# 真实 glm-4-flash Agent 回填（单次合成，v3.3 observe）

日期：2026-11-30 21:22

## 目的

之前只验证了 `ChatWorker` 最小连通（合成 prompt 返回「连通」），没有走工具回填 `_agent_answer`。本轮用真实 `glm-4-flash` 跑一次合成 Agent 回填。

## 方法

- 真实 `main.Controller._agent_answer`
- 真实 `ChatWorker` → `https://open.bigmodel.cn/api/paas/v4/chat/completions` / `glm-4-flash`
- 合成问句：`现在几点`
- 合成 observation：`【工具结果】time_now => 2026-11-30 21:22 (Asia/Shanghai)`
- 假 memory 为空、KB 关闭、无用户数据、无真实 chat_log 写入
- 等待 Qt 事件循环接收 `reply_ready`

## 结果

```text
final_source cloud
reply 现在都晚上九点多了，我看看手机上的时间哈。哦，对了，现在2026年11月30日21:22呢。
```

## 边界

- 单次合成样本，不是 GUI 完整聊天，也不是输出质量回归
- 没有用户数据或真实记忆进入请求
- 只能说明真实云端 Agent 回填链路能跑通；F1/F2/F2b/KB 的完整性仍由 `tools/test_agent_cloud_payload.py` 的 body 断言保证
