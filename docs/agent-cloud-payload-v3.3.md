# Agent 云端回填 body 实测（v3.3 observe）

日期：2026-11-30

## 目的

`test_cloud_payload.py` 只覆盖普通聊天 `_chat_cloud`，不覆盖工具回填路径 `_agent_answer`。本轮补一条真正走 `Controller._agent_answer` + 真实 `ChatWorker` + 本地 HTTP mock 的测试，直接检查发出去的 JSON body。

## 测试

`tools/test_agent_cloud_payload.py`

- 使用真实 `main.Controller._system_text`
- 假 `memory_tiers.core` 记录参数并返回 `CORE_TEST`
- 假 `knowledge.context_block` 返回 `SECRET_KB_AGENT_9f3c`
- 假 `memory.context_block` 返回 `LOCAL_CTX_SHOULD_NOT_LEAVE`
- 本地 mock 服务接收 `ChatWorker` 的 POST，返回 `ok`
- 断言 system 含 `CORE_TEST` / `FACT_TEST`，不含 KB / 本地记忆上下文
- 断言 `messages=8`（system + 6 history + 当前回填 user）
- 断言 `memory_tiers.core(n_facts=3, include_blocks=False, include_notes=False, query=当前问句)`

输出：

```text
agent_cloud_payload_ok messages=8 history=6 facts=3 kb=off
```

已加入 `tools/run_agent_regression.ps1`；完整回归结尾仍为 `agent_regression_ok`。

## 边界

这是本地 mock 的 HTTP body 实证，不是真实 `glm-4-flash` 输出质量验证；真实模型仍只有最小连通记录（`docs/cloud-connectivity-v3.3.md`）。
