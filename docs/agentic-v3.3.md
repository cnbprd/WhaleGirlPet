# v3.3.x Agentic 薄层（设计 + 当前实现）

日期：2026-11-27  
状态：**只读工具已接进聊天主流程；写操作仍未开放。**

## 用户约束（原话落地）

- 工具按需加载，不打包全套。
- 权限门和循环编排是自研薄层。
- 不引入 LangChain / AutoGen / CrewAI 之类重型 Agent 框架。

## 模块

| 文件 | 职责 |
|---|---|
| `app/agentic_runtime.py` | 工具元数据、懒加载注册表、权限门、有限步循环 |
| `app/agentic_tools.py` | 早期两个只读工具（安全体检/防守知识），保持懒加载 |
| `app/agent_bridge.py` | 模型输出 → `ToolCall` 解析、只读工具注册（时间/记忆检索/安全）、观察结果回填 |
| `tools/test_agentic_runtime.py` | 懒加载计数、读/写/危险三态、循环停止条件 |
| `tools/test_agentic_tools.py` | `describe()` 不加载业务模块，`call()` 才加载 |
| `tools/test_agent_bridge.py` | 标签解析、坏 JSON、未知工具、写工具被权限门拒绝 |
| `tools/test_agent_chat_flow.py` | 不启动 GUI，验 `Controller._agent_try` 的接管/回填/失败兜底 |

## 懒加载

`ToolRegistry` 只存 `ToolSpec(name, loader, permission, description)`；`describe()` 只返回元数据，`load()` 第一次被调用时才执行 loader，之后缓存 handler。

实测：

```text
agentic_runtime_ok loads {'read': 1, 'write': 1, 'danger': 0} steps 2 stop max_steps
agentic_tools_ok 14 cards lazy_ok
```

第二项验证的是：`agentic_tools.build_registry()` 之后 `security_cards` 和 `secscan` 都不在 `sys.modules`，调用 `security_cards` 后才出现。说明不是“注册即全套加载”。

## 权限门

| 权限 | 默认行为 | 说明 |
|---|---|---|
| `read` | 放行 | 只读查询、状态读取 |
| `write` | 拒绝，返回 `needs_approval` | 必须 `approved=True` 或预先 `grant(name)` |
| `dangerous` | 一律拒绝 | 不注册、不放行；避免把高风险动作藏进工具表 |

权限门是**进程内门**，不是操作系统权限；它不能替代 UAC、文件 ACL 或签名校验。现有 `app/skills.py` 的 mock 白名单仍独立，未做替换。

## 循环编排

`AgentLoop(next_call, max_steps=6)`：

1. 调 `next_call(trace)` 拿下一步 `ToolCall`；
2. 没下一步 → `no_more_tools`；
3. 权限门拒绝 → `permission_denied`，立即停；
4. 工具异常 → `tool_error`，立即停；
5. 步数用尽 → `max_steps`。

只做“取下一步 → 过门 → 调用 → 记录”，不接管模型、提示词、记忆和 UI；换模型不需要改这个类。

## 接进聊天（v3.3，2026-11-30）

`Controller.__init__` 建一份 `agent_bridge.build_registry(self.memory)` 与 `PermissionGate()`；`_system_text()` 在 `agent_tools` 开着时把 `tool_prompt()` 追加进系统提示。提示只列 5 个只读工具（`time_now`、`memory_search`、`memory_facts`、`security_posture`、`security_cards`），并要求模型用固定格式：

```text
<tool name="memory_search">{"query": "芒果"}</tool>
```

流程：

1. `_chat_plain` 记下本轮 `_agent_ctx={text, rounds:0}`；
2. 模型回复进 `_finish_reply`，先过 `_agent_try`；没有标签就照旧显示；
3. 有标签 → `agent_bridge.run_text` 解析并过权限门执行（最多 2 步）；
4. 至少一步成功 → `_agent_answer` 把 `【工具结果】` 回填，再问一次模型，`rounds=1`；
5. 第二次回复不再接管，剥掉残留标签后正常显示；
6. 工具全失败 → 不把标签甩给用户，走「没查成」兜底。

离线实测：

```text
agent_bridge_ok 7 tools_prompt 1 hit steps_gate_ok
agent_chat_flow_ok tool_round observation 74
agent_chat_flow_ok no_tool_passthrough unknown_tool_fallback
```

`memory_search` 的观察结果来自真实 `MemoryStore`（临时库写入「我对芒果过敏」后能检索到）。

### 模型实际会写歪

glm-4-flash 并不会稳定照抄尖括号格式，同一条提示下实测出现过四种：

```text
<tool name="memory_search">{"query":"过敏"}</tool>
tool name="memory_search"{"query":"过敏"}
<memory_search>{"query":"过敏"}</memory_search>
<time_now></time_now>
time_now
{"time": "now"}
```

解析器只对**已知工具名**放宽：漏尖括号、省 `tool name=`、零参自闭合、名字与 JSON 分两行都接；不在工具表里的 XML/裸名一律当正文，避免误吃。

真实模型两轮直连（不在 GUI 里）：

```text
问 现在几点了？
 R1 <time_now></time_now>
 OBS time_now => {"local": "2026-11-30 15:46", "weekday": "周一"}
 R2 现在下午三点四十六分，是周一哦。

问 帮我翻一下以前的聊天，我对什么过敏？
 R1 <memory_search>{"query":"过敏"}</memory_search>
 OBS memory_search => [{"role":"user","content":"我对芒果过敏，上次吃了起疹子"}]
 R2 哦，你之前说过你对芒果过敏，吃了会起疹子。
```

## 真机验收与修复（2026-11-30）

真实窗口（`app/main.py` + venv）跑通：双击桌宠开面板、单击摸头气泡、拖拽位移 +75/−30 px、聊天输入中文并收到回复。

真机暴露并修掉四个问题：

1. **glm-4-flash 不主动调工具**：问「现在几点」直接编出「下午两点四十五分，星期三」。加 `preflight()`：命中时间/旧事关键词时先执行 `time_now` / `memory_search` / `memory_facts`，把结果作为「已知事实」塞进系统提示；模型不再需要自己想起来写标签。
2. **历史复读**：上一轮的错误自答留在 `history`/`memory.recent()` 里，模型原样复读。`_history_clean()` 在问时间时剔除旧的「几点/星期」自答，在问旧事时剔除旧的地址/生日/过敏类自答。
3. **同一句话问两遍**：`send_chat` 已把用户话写进 `history`/`memory`，`ChatWorker` 和 `_build_messages()` 又各拼一次；现在只在末尾确实等于本轮输入时去掉重复。
4. **工具名漏进正文**：`time_now 现在是…` 这类输出在 `_polish_reply()` 里按已知工具名剥掉。

记忆没查到时不编：`memory_search` 只回用户原话（助手旧话不算事实），查空返回「未查到（不要编造）」。真机问「我住在哪里？」，库里没有这条，回答从「XX 路 XX 号」改为「真的不记得」。

面板侧另修：聊天页切回/恢复时补滚到底，最小化期间到达的气泡在恢复后补画（`changeEvent` + `_pending_chat`）。

## 未接的部分

- 写工具（记住一条事实、改设置、动文件）没有注册，也没有审批弹窗；模型编出写工具名只会得到 `unknown tool`。
- 没有异步/流式/取消；回填只做一轮，长任务不适用。
- 没有持久化 trace；只在内存里返回。
- 没有把 `guard_core` 的写操作接进来。

## 验收

```powershell
.\.venv\Scripts\python.exe -m py_compile app\agentic_runtime.py app\agentic_tools.py app\agent_bridge.py
.\.venv\Scripts\python.exe tools\test_agentic_runtime.py
.\.venv\Scripts\python.exe tools\test_agentic_tools.py
.\.venv\Scripts\python.exe tools\test_agent_bridge.py
.\.venv\Scripts\python.exe tools\test_agent_chat_flow.py
```

预期：`agentic_runtime_ok`、`agentic_tools_ok`、`agent_bridge_ok`、`agent_chat_flow_ok`，exit 0。CI 的 `Agentic bridge tests` 步骤跑前四项（不依赖 PySide6）。
