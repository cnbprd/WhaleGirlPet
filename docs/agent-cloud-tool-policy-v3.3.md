# F1 云端工具白名单方案（v3.3 observe）

日期：2026-11-30  
状态：**只读方案，不改代码**。  
目标：解决“只读工具被云端模型看到”的边界问题，同时不破坏本地模型的记忆/安全能力。

> 后续：本方案已落地，见 `docs/agent-cloud-allowlist-v3.3.md`。

## 结论

推荐默认策略：**云端只保留 `time_now` + `security_cards`，其余三个工具只给本地模型。**

| 工具 | 本地模型 | 云端模型 | 理由 |
|---|---|---|---|
| `time_now` | 允许 | **允许** | 只暴露本地日期/时间，敏感度最低 |
| `security_cards` | 允许 | **允许** | 静态防守知识卡，不含本机状态 |
| `security_posture` | 允许 | **禁止** | UAC/RDP/SMB1/Guest/Office/日志是本机安全指纹；`secscan.py:10` 明确写“不上传” |
| `memory_facts` | 允许 | **禁止** | 长期事实是个人数据；且当前每轮还会经 `memory_tiers.core` 注入 8 条 |
| `memory_search` | 允许 | **禁止** | 返回用户历史原文；云端普通聊天本来就带最近历史，不能再扩大 |

这不是“工具危险”，是**数据出口**问题。只读工具仍然可以把本机数据读出来发给云端模型。

## 当前路径

1. `build_registry()` 注册 5 个只读工具（`app/agent_bridge.py:77-89`）。
2. `_system_text()` 把工具清单写进 system prompt（`app/main.py:1687-1689`）。
3. `_preflight_block()` 在问模型前直接调用工具（`app/main.py:1841-1852`）。
4. `_agent_try()` 执行模型输出的工具标签（`app/main.py:1918-1945`）。
5. `_agent_answer()` 把 observation 放进 `tail`，再交给 `ChatWorker`（`app/main.py:1947-1984`）。
6. 云端默认端点是智谱 `glm-4-flash`（`app/ai.py:28-29`）；当前账号 `llm_prefer_local=false`，有 API key 时走云端（`app/local_llm.py:197-213`）。

所以只改 prompt 说“不要调用”不够：模型仍可能调用，工具仍会执行，observation 仍会进云端请求。

## 推荐实现：双注册表，按路由选

### 1. 注册表按用途构建

```python
def build_registry(memory=None, *, cloud=False):
    ...
```

- `cloud=False`：注册全部 5 个，本地模型/本地直出使用。
- `cloud=True`：只注册 `time_now`、`security_cards`；不 import `secscan`，不注册 `security_posture` / `memory_*`。

这样“云端看不到工具”是注册表层面的事实，不依赖模型自觉。

### 2. Controller 持有两套

在 `app/main.py:262` 和 `:2301` 附近：

```python
self.agent_registry_local = agent_bridge.build_registry(self.memory, cloud=False)
self.agent_registry_cloud = agent_bridge.build_registry(self.memory, cloud=True)
```

再加一个 helper：

```python
def _agent_registry_for(self, route):
    return self.agent_registry_cloud if route == "cloud" else self.agent_registry_local
```

`route` 用 `local_llm.chat_route(self.config, has_api)` 计算，和实际聊天路由保持同一口径。

### 3. 三个触点都换

- `_system_text()`：按 route 选注册表，再调 `tool_prompt()`；云端 prompt 里不出现 `security_posture` / `memory_*`。
- `_preflight_block()`：按 route 选注册表和 gate；云端只允许 time 预检，不再注入记忆事实。
- `_agent_try()`：按 route 选注册表和 gate；云端收到 `security_posture` 标签时是 unknown tool，不执行、不读注册表。

`_agent_answer()` 第二轮不再执行工具，但仍会调 `_preflight_block()` 和 `_system_text()`；这两个入口也要走同一 route，否则第二轮会把本地工具又带回来。

### 4. 云端用户要查安全时怎么答

默认不做“云端安全问答”。三种可选 UX，按优先级：

1. **本地直出**（推荐）：`security_posture()` 在本机跑，直接把布尔摘要给用户看，不经过云端模型。
2. **切本地模型**：提示“这项只在本机做，切到本地模型再查”；本地模型可用时执行完整 Agent 流程。
3. **显式同意 + 脱敏**：只有用户明确点“允许把脱敏后的安全状态发给云端”才发送；只发布尔值，不发原始注册表/日志细节。这个需要新增确认 UI，不建议第一版做。

不要静默把原始 `security_posture` 发给云端，也不要用“只读”当“可以上传”。

## 备选方案：给 ToolSpec 加 `local_only`

如果不想维护两套注册表，可以：

- `ToolSpec` 增加 `local_only: bool = False`；
- `PermissionGate` 增加 `allow_local_only`；
- `check()` 在 `spec.local_only and not allow_local_only` 时返回 deny；
- `tool_prompt()` 仍要过滤清单，否则云端模型会看到却调不动，体验差。

这个方案改动集中在 runtime，但“prompt 仍广告、调用才拒绝”不如双注册表干净；推荐双注册表。

## 验收标准

| 检查 | 期望 |
|---|---|
| 云端注册表 names | 恰好 `security_cards`、`time_now` |
| 云端 tool_prompt | 不含 `security_posture`、`memory_facts`、`memory_search` |
| 云端收到 `security_posture` 标签 | unknown tool / 拒绝；`secscan` 不被 import，不读注册表 |
| 本地注册表 names | 原有 5 个 |
| 本地 `security_posture` | 仍可执行，结果只进本地模型/本地直出 |
| 云端普通聊天 | 不因工具白名单破坏时间问答、静态安全卡 |
| 24 h 浸泡 | 不受影响；本轮只改 Agent，不重启 3D |

## 与 F2 的关系

即使把 `memory_facts` / `memory_search` 从云端注册表移除，`_system_text()` 仍会通过 `memory_tiers.core(n_facts=8)` 注入 8 条事实（`app/main.py:1670-1682`、`app/memory_tiers.py:128-133`），`_chat_cloud()` 也仍会带最近历史。  
所以：

- F1 解决“工具出口”；
- F2 解决“记忆注入出口”；
- 两者都做完，才能说“云端默认看不到长期事实”。

不要把 F1 当成完整的记忆隐私修复。

## 本轮不做

- 不改 `agent_bridge.py`、`main.py`、`agentic_runtime.py`。
- 不删 `agentic_tools.py` 的旧注册表；它目前只被 `tools/test_agentic_tools.py` 使用，后续统一时再处理。
- 不启动 GUI、不调用云模型、不发 UDP、不重启 `pet_soak.exe`。

## 浸泡

19:42:27 第 120 样本，RSS 59.9 MB，CPU 3.2%，FPS 均值 23.54，`healthy=true`。本轮只读设计，未影响 `soak_24h_payload_iso`。
