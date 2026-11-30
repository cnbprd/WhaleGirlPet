# F6：本地知识库摘录会上云（v3.3 observe 边界审计）

日期：2026-11-30  
状态：**OPEN，未改代码**。

## 现象

`Controller._system_text()` 里，知识库注入不受路由限制：

```python
if self.config.get("kb_on", True):
    ctx = self.kb.context_block(user_text, k=2)
    if ctx:
        parts.append(ctx)
```

`kb_on` 默认 `True`（`app/main.py:133`）。因此在云端路由下，`glm-4-flash` 的 system prompt 会包含：

```text
【本地知识库摘录】[文档名] 文档正文最多 700 字
```

`knowledge.py` 的实现是本地 SQLite + BM25，检索确实在本机完成；但检索结果会被拼进云端 system prompt，实际内容离开本机。

## 验证

用真实 `Controller._system_text`（不启动 GUI）和假 KB 验证：

```text
cloud_has_kb= True
cloud_has_local_ctx= False
```

即：

- 云端 system prompt 会带本地知识库摘录；
- 本地记忆 `memory.context_block()` 已被路由限制，不会上云；
- 知识库没有被 F1/F2/F2b 的边界覆盖。

## 影响

- 如果用户导入的是公开资料，影响小；
- 如果导入的是个人文档、合同、病历、地址、工作资料，摘要会发给云端模型；
- 每轮最多 2 条、700 字，但仍可能包含敏感片段和文档名；
- 当前设置页没有“知识库是否允许上云”的开关。

## 建议方案（需要产品拍板）

A. **隐私优先**：新增 `kb_cloud` 配置，默认 `False`；云端路由不注入 KB，本地路由继续注入。设置页加一个“允许知识库摘录发给云端模型”的开关，默认关。

B. **功能优先**：保留默认上云，但在设置页明确写“知识库摘录会发给云端模型”，并提供关闭开关。

C. **折中**：云端只注入文档标题/摘要的前 N 字，不注入正文；但标题也可能敏感，且回答质量下降。

## 当前判定

- 运行时知识库上云边界：**OPEN**
- 发布门禁不能把“隐私边界”标成全部 PASS
- 不影响当前 24 h 浸泡；不改代码，避免干扰 payload
