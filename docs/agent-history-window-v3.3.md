# F2b 云端历史窗口收口（v3.3 observe）

日期：2026-11-30  
状态：**已实现，离线 + 本地 HTTP mock 验证通过**。只改云端请求携带的历史，不清理本地 `self.history`，不改本地记忆，不启动 GUI、不碰 3D 浸泡。
## 改了什么

### 1. 云端普通聊天最多带最近 6 条历史

`app/main.py:170` 新增：

```python
class Controller:
    CLOUD_HISTORY_LIMIT = 6
```

`app/main.py:1923-1931` 新增 `_cloud_history()`：

- 先复制 `self.history`；
- 如果最后一条正好是当前用户话，先去掉，避免 `ChatWorker` 再拼一次；
- 走原有的 `_history_clean()`；
- 最后只取 `hist[-6:]`。

`_chat_cloud()` 改用 `hist = self._cloud_history(text, facts)`（`app/main.py:1933-1955`），不再 `list(self.history)` 全量发。

### 2. 工具回填也限制 6 条

`_agent_answer()` 云端回填路径：

```python
limit = getattr(self, "CLOUD_HISTORY_LIMIT", 6)
recent = self.memory.recent(max(0, limit - 1))
hist = recent + [{"role": "assistant", "content": clean_reply or "（我查一下）"}]
hist = hist[-limit:]
```

即 `memory.recent(5)` + 1 条 assistant，再硬截到 6 条（`app/main.py:2017-2020`）。

### 3. 联网学习后的云端复述也限制 6 条

`_after_web_relearn()` 原来直接 `history=self.history`，是第三个云端历史出口。现在改为：

```python
history=self._cloud_history(question, "")
```

即联网检索完成后，交给云端复述时也只带最近 6 条历史，不把整段对话带上去（`app/main.py:2187-2190`）。

### 4. 本地不变

- `self.history` 仍然保留完整对话，供本地模型、面板和记忆写入使用；
- 本地 `_build_messages()` 不受影响；
- 只改“发给云端 `ChatWorker` 的 history 副本”。

## 测试

```powershell
.\.venv\Scripts\python.exe tools\test_agent_chat_flow.py
.\.venv\Scripts\python.exe tools\test_cloud_payload.py
```

`test_agent_chat_flow.py` 输出：

```text
agent_chat_flow_ok tool_round observation 99
agent_chat_flow_ok cloud_min_tools local_only_denied
agent_chat_flow_ok local_only_no_cloud_fallback
agent_chat_flow_ok cloud_history_6
agent_chat_flow_ok no_tool_passthrough unknown_tool_fallback
agent_chat_flow_ok web_relearn_history_6
agent_chat_flow_ok followup_message_order rounds=1 history=6
```

`test_cloud_payload.py` 用本地 HTTP mock 接住真实 `ChatWorker` 请求，输出：

```text
cloud_payload_ok messages=8 history=6
```

验证的是实际 POST body：`system` + `h4..h9` 六条历史 + 当前问句，共 8 条；`h0..h3` 没有发出，当前问句只出现一次。

新增断言：

- 12 条 history + 当前问句，`_cloud_history()` 只返回最近 6 条，且最后一条是 `m9`，不是当前问句；
- `_agent_answer()` 的 `ChatWorker.history` 长度恰好 6，最后一条是 assistant；
- `_after_web_relearn()` 交给 `ChatWorker` 的 history 为 6 条，最后一条是旧 assistant `w9`，当前问句只作为 `user_text`；
- 普通云端聊天实际发出的 HTTP body 只有 8 条 message；
- 原有工具接管、云端最小工具集、local-only 不回落云端、追问顺序断言全部保留。

## 还没解决

- 云端仍会收到当前用户这句话，这是聊天必需；
- `_chat_cloud()` 仍会发送 `system_prompt`（含 3 条相关事实，F2 已收口）；
- 本地 `self.history` 没有上限，长时间运行仍会增长；这次只限制云端副本，不清理本地状态；
- 已用合成最小请求验证真实 `glm-4-flash` 连通（`docs/cloud-connectivity-v3.3.md`），但未做完整 Agent/GUI 真实回归；本文件的 6 条窗口由离线测试和本地 HTTP mock 证明。

## 浸泡

19:52:27 第 140 样本，约 69.5 分钟，RSS 59.9 MB，CPU 3.7%，FPS 均值 23.81，`healthy=true`。本轮未重启 `pet_soak.exe`，未启动第二个 3D。

## 结论

F2b 的**云端历史出口**已收口：普通聊天、工具回填、联网学习复述都不再发送全量 `self.history`，最多 6 条。
配合 F1（工具白名单）和 F2（事实相关性），云端现在只剩“当前问句 + 最近 6 条历史 + 最多 3 条相关事实 + 静态安全卡/时间”这几类输入。
