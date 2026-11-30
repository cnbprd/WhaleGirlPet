# F2 记忆注入范围收口（v3.3 observe）

日期：2026-11-30  
状态：**已实现，离线验证通过**。只改记忆与 system prompt 组装，不启动 GUI、不调用云模型、不碰 3D 浸泡。

> 后续：云端普通历史窗口已在 `docs/agent-history-window-v3.3.md` 收口到最近 6 条。

## 改了什么

### 1. 事实检索从“按权重取前 N 条”改成“按问题取相关”

`app/memory.py:111-139` 新增 `MemoryStore.facts_for(query, n=3)`：

- 用现有的中文 2-gram 分词做重叠打分；
- 对 `用户名 / 所在地 / 年龄 / 生日 / 过敏 / 宠物 / 喜好 / 工作 / 健康` 做少量中文别名匹配；
- key 或 value 直接出现在问题里时加权；
- 没有任何命中就返回空，不拿无关事实凑数；
- `n=0` 明确返回空。

例：`我住哪` → 只命中 `所在地=郑州`；`我叫什么` → 只命中 `用户名=鱼片`；`你好` → 不注入事实。

### 2. `MemoryTiers.core()` 支持 query 和云端裁剪

`app/memory_tiers.py:128-147`：

```python
core(budget=520, n_facts=8, query="", include_blocks=True, include_notes=True)
```

- 传 `query` 时走 `facts_for()`，只取相关事实；
- `include_blocks=False` 时不带“当前在意”；
- `include_notes=False` 时不带“上一件聊过的事”；
- 不传 query 时保持旧行为，老的 `test_memory_tiers.py` 仍通过。

### 3. 云端只注入 3 条相关问题事实

`app/main.py:1672-1692`：

- 云端 `_agent_route() == "cloud"`：
  - `core(budget=420, n_facts=3, query=user_text, include_blocks=False, include_notes=False)`
  - 不再调用 `memory.context_block()` 追加旧对话命中
- 本地仍保持旧行为：
  - `core(budget=420, n_facts=8)`
  - 继续 `memory.context_block()`
  - 保留 blocks/notes

所以云端 system prompt 里的事实从“每轮最多 8 条、与问题无关”变成“最多 3 条、必须和当前问题有匹配”。

## 测试

```powershell
.\.venv\Scripts\python.exe tools\test_memory_scope.py
.\.venv\Scripts\python.exe tools\test_memory_tiers.py
```

输出：

```text
[ok]  住哪只取所在地: ['所在地']
[ok]  n=0 不注入: []
[ok]  名字命中用户名: ['用户名']
[ok]  团子命中宠物: ['宠物']
[ok]  无关问题不注入事实: []
[ok]  云端 core 含郑州: True
[ok]  云端 core 不含银行卡: True
[ok]  云端 core 不含测试块: True
[ok]  云端 core 不含测试笔记: True
[ok]  本地 core 保留 blocks/notes: True
0 项失败
```

`test_memory_tiers.py` 仍全过，说明旧的衰减/归档/压缩/core 预算逻辑没有被改坏。

## 还没解决

- **云端普通聊天历史**：已在 F2b 收口到最近 6 条（`docs/agent-history-window-v3.3.md`）；本文件只负责事实注入范围。
- **云端仍会收到当前用户这句话**，这是聊天必需，不算记忆注入。
- **本地模型仍注入 8 条 top facts + blocks/notes**，这是为了本地连续性；如果也要按问题筛选，需要另做真机手感验证。
- 没有真实 `glm-4-flash` 复验，也没有启动 GUI；本轮只做离线记忆层测试。

## 浸泡

19:47:27 第 130 样本，约 64.5 分钟，RSS 59.9 MB，CPU 4.0%，FPS 均值 23.65，`healthy=true`。本轮未重启 `pet_soak.exe`，未启动第二个 3D。

## 结论

F2 的**事实注入出口**已收口：云端不再每轮拿 8 条无关事实，也不再带 blocks/notes 和额外旧对话命中。  
普通聊天历史已在 F2b 收口到最近 6 条；但本地 `self.history` 仍未清理，不能把“云端少发”写成“本地不存”。
