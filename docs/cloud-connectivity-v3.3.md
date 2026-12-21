# 真实 glm-4-flash 连通性验证（v3.3 observe）

日期：2026-11-30  
范围：只用合成 prompt 验证 `ChatWorker` → 智谱 `glm-4-flash` 的真实链路；不发送用户聊天、记忆、地址、账号或本机扫描结果。

## 方法

临时脚本（不提交）直接调用 `app/ai.py` 的 `ChatWorker`：

- endpoint：`https://open.bigmodel.cn/api/paas/v4/chat/completions`
- model：`glm-4-flash`
- api_key：从仓库外 `~/.zhipu_api_key.txt` 读取，未写入仓库或日志
- history：`[]`
- user_text：`只回复两个字：连通`
- system_prompt：`你是测试助手，只回复用户要求的内容，不要添加解释。`
- max_tokens：32，temperature：0.1

## 结果

```text
reply= 连通
fail= None
```

## 证明什么

- 真实 endpoint 可达；
- 本机 key 有效；
- `api_access.build_request` 的 OpenAI 兼容请求体能被智谱接受；
- `api_access.parse_reply` 能解析真实响应；
- `ChatWorker` 的 QThread/信号链路在无 GUI 的 `QCoreApplication` 下可用。

## 不证明什么

- 不证明完整 GUI 面板/Agent 控制器在真机上的接线；
- 不证明 F1 双注册表、F2 事实注入、F2b 历史窗口在真实模型上的输出质量；
- 不证明 6 条历史在真实模型里不会被复读；
- 不证明 glm-4-flash 在长对话、工具回填、联网复述场景的稳定性。

这些仍需要最终候选上的人工/自动化回归。

## 隐私

这次真实请求只包含上面的合成句和系统提示，不含任何用户数据。仓库内没有写入 key，也没有把请求/响应原文落盘。

## 判定

- 真实 glm-4-flash 连通性：**PASS（合成最小请求）**
- 完整 Agent 云端行为：**未验证**
- 24 h 长稳：仍进行中，与本测试无关
