# F1 云端最小工具集落地（v3.3 observe）

日期：2026-11-30  
状态：**已实现，离线验证通过**。只改 Agent 纯 Python 层；没有启动 GUI、没有调用云模型、没有碰 3D 浸泡。

## 改了什么

### 1. `build_registry(..., cloud=True)` 只注册云端安全工具

`app/agent_bridge.py:79-93`：

- 本地 `cloud=False`：`time_now`、`memory_search`、`memory_facts`、`security_posture`、`security_cards`
- 云端 `cloud=True`：只注册 `time_now`、`security_cards`
- 新增 `LOCAL_ONLY_TOOLS = {"memory_search", "memory_facts", "security_posture"}`（`app/agent_bridge.py:31`）

云端构建时不会 import `secscan`，也不会创建记忆工具闭包。

### 2. 工具提示按注册表生成示例

`tool_prompt()` 不再固定举例 `memory_search`：

- 本地有 `memory_search` 时，示例仍是 `memory_search`；
- 云端没有记忆工具时，示例改成 `time_now`，提示语也只说“问到当前时间”，不再说“过去聊天/记住的事”（`app/agent_bridge.py:96-118`）。

### 3. Controller 持有两套注册表

`app/main.py:262-265` 与 `:2338-2341`：

```python
self.agent_registry_local = build_registry(self.memory, cloud=False)
self.agent_registry_cloud = build_registry(self.memory, cloud=True)
self.agent_registry = self.agent_registry_local  # 兼容旧引用
```

新增 `_agent_route()` 和 `_agent_registry_for(route)`（`app/main.py:1845-1863`）：

- 用和 `_chat_plain` / `_chat_cloud` 相同的 `local_llm.chat_route()` 判断；
- 云端返回 `agent_registry_cloud`，本地/未知返回 `agent_registry_local`。

### 4. 四个入口统一走路由

- `_system_text()`：按路由选注册表再生成工具提示（`app/main.py:1689-1695`）
- `_preflight_block()`：按路由选注册表；云端不会预检记忆（`app/main.py:1864-1875`）
- `_agent_try()`：按路由选注册表和 gate（`app/main.py:1941-1971`）
- `_finish_reply()`：按路由选注册表清洗残留工具标签（`app/main.py:2083-2086`）

### 5. 本机只读结果禁止回落到云端

`_agent_try()` 记录本轮是否用过 `LOCAL_ONLY_TOOLS`，传给 `_agent_answer(local_only=...)`（`app/main.py:1963-1968`）。

`_agent_answer()`：

- `local_only=True` 时，即使 `has_api` 为真也不走 `ChatWorker` 云端回填（`app/main.py:1998`）；
- 本地模型失败时，`_on_local_failed()` 检测 `_agent_ctx["local_only"]`，直接回“这项只在本机查，本地模型没答上来；结果没有发到云端”，不再 `_chat_cloud()`（`app/main.py:2028-2034`）。

这是防止“本地工具读出了安全状态，本地模型失败后转手发给云端”的旁路。

## 测试

```powershell
python tools\test_agent_bridge.py
.\.venv\Scripts\python.exe tools\test_agent_chat_flow.py
.\.venv\Scripts\python.exe tools\test_agentic_tools.py
```

输出：

```text
agent_bridge_ok 7 tools_prompt 1 hit steps_gate_ok preflight_ok
agent_chat_flow_ok tool_round observation 99
agent_chat_flow_ok cloud_min_tools local_only_denied
agent_chat_flow_ok local_only_no_cloud_fallback
agent_chat_flow_ok no_tool_passthrough unknown_tool_fallback
agent_chat_flow_ok followup_message_order rounds=1
agentic_tools_ok 14 cards lazy_ok
```

新增断言：

- 云端注册表 names 恰好 `security_cards`、`time_now`；权限全是 `read`。
- 云端 `tool_prompt` 不含 `security_posture`、`memory_facts`、`memory_search`，也不含“过去聊天/记住的事”。
- 云端 `_agent_try` 收到 `security_posture` 标签只回“没查成”，不会走 `_agent_answer`，不会执行安全体检。
- 本地 `memory_search` 仍被执行，且 `local_only=True`。
- 本地模型失败时 `local_only` 结果不回落云端。

## 还没解决

- **F2 事实注入已收口**：云端 system prompt 只取与当前问题相关的 3 条事实，不带 blocks/notes；见 `docs/agent-memory-scope-v3.3.md`。`_chat_cloud()` 的全量历史也已在 F2b 收口到最近 6 条，见 `docs/agent-history-window-v3.3.md`。
- **本地模型不可用时的安全问答**：云端不再执行 `security_posture`；如果本地模型也没起来，用户只会收到“这项只在本机查”的提示，拿不到完整安全摘要。后续可做本机直出，不走模型。
- **未做真实云端复验**：本轮只做离线 fake；没有调用 `glm-4-flash`，避免在浸泡期间引入网络/进程变量。
- `agentic_tools.py` 的旧注册表未合并；它只被 `tools/test_agentic_tools.py` 使用。

## 浸泡

19:47:27 第 130 样本，约 64.5 分钟，RSS 59.9 MB，CPU 4.0%，FPS 均值 23.62，`healthy=true`。本次未重启 `pet_soak.exe`，未启动第二个 3D。

## 结论

F1 的**工具出口**已收口：云端注册表只有 `time_now` / `security_cards`，本机安全/记忆工具只给本地模型。  
但不能把 Agent 云端隐私写成“全部解决”：F2/F2b 收口了事实和历史窗口，system prompt 仍有人格、情绪、当前问句等正常聊天内容。
