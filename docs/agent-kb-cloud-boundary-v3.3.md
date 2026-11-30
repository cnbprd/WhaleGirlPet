# F6：本地知识库摘录会上云（v3.3 observe 边界审计）

日期：2026-11-30  
状态：**FIXED（observe 默认关闭，显式 `kb_cloud=true` 才放行）**。

## 现象

`Controller._system_text()` 里，知识库注入原来不受路由限制：

```python
if self.config.get("kb_on", True):
    ctx = self.kb.context_block(user_text, k=2)
    if ctx:
        parts.append(ctx)
```

现在改为：

```python
if self.config.get("kb_on", True) and (not cloud or self.config.get("kb_cloud", False)):
    ctx = self.kb.context_block(user_text, k=2)
    if ctx:
        parts.append(ctx)
```

`kb_cloud` 默认 `False`（`app/main.py:133`）。因此在云端路由下，`glm-4-flash` 的 system prompt 默认不再包含本地知识库摘录；要显式在账号 `config.json` 里设置 `"kb_cloud": true` 才允许上云。

## 验证

修复前用真实 `Controller._system_text`（不启动 GUI）和假 KB 验证：

```text
cloud_has_kb= True
cloud_has_local_ctx= False
```

即：

- 修复前云端 system prompt 会带本地知识库摘录；
- 本地记忆 `memory.context_block()` 已被路由限制，不会上云；
- 知识库没有被 F1/F2/F2b 的边界覆盖。

修复后新增 `tools/test_kb_cloud_gate.py`，不启动 GUI：

```text
kb_gate_ok cloud_default_off
kb_gate_ok local_still_on
kb_gate_ok cloud_explicit_on
kb_gate_ok kb_off
```

设置页开关用 offscreen 隔离验证：

```text
kb_cloud_ui_ok 允许知识库摘录发给云端模型（默认关） True
```

即默认不勾；勾选后 `config["kb_cloud"]=True` 并调用 `save_config()`。

## 影响

- 如果用户导入的是公开资料，影响小；
- 如果导入的是个人文档、合同、病历、地址、工作资料，摘要在修复前会发给云端模型；
- 每轮最多 2 条、700 字，但仍可能包含敏感片段和文档名；
- 设置页新增“允许知识库摘录发给云端模型（默认关）”开关，位于「自定义模型 → 云端模型与本地数据」。

## 落地方案

采用 A（隐私优先）：

- 新增 `kb_cloud` 配置，默认 `False`；
- 云端路由默认不注入 KB，本地路由继续注入；
- 显式 `"kb_cloud": true` 才允许云端使用知识库摘录；
- 设置页开关已加：`app/panel.py` 的 `_build_cloud_box()`；保存 `kb_cloud` 并立即生效。

B（功能优先）和 C（只摘要）不再采用。

## 当前判定

- 运行时知识库上云边界：**FIXED（observe 默认关闭）**
- 发布门禁可把“知识库上云”标为 PASS（默认关闭、显式 opt-in）
- 不改 3D payload，不影响当前 24 h 浸泡
