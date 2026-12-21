# v3.3 observe 隐私静态扫描（2026-11-30）

范围：`feat/v3.3-observe` 当前 tracked 文件，排除 `3d/engine` 子模块。只做只读扫描，不改代码、不改历史、不碰 24 h 浸泡。

## 结论

**没有发现真实 API key、GitHub token、私钥或已知个人邮箱。**  
发现 2 个 `sk-` 字符串，均为测试占位符；另有 16 个 tracked 文件包含本机 Windows 用户名路径，属于低敏感信息泄露面，不是凭据泄露。

## `sk-` 扫描

```powershell
git grep -n -I -E 'sk-[A-Za-z0-9_-]{8,}' -- . ':(exclude)3d/engine'
```

命中 2 个文件、3 行：

| 文件 | 值 | 判定 |
|---|---|---|
| `tools/shot_api_card.py:21` | 前缀 `sk-live-`，后 4 位占位，总长 12 | 占位符，不是有效 key |
| `tools/verify_v323.py:77` | 前缀 `sk-test-`，后 5 位占位，总长 13 | 测试用假值 |
| `tools/verify_v323.py:82` | 同上前缀占位值 | 同上 |

没有命中 `sk-` 后接 20 位以上随机串的形式。

## token / 私钥扫描

```powershell
git grep -n -I -E 'ghp_[A-Za-z0-9]{20,}|github_pat_[A-Za-z0-9_]{20,}|xox[baprs]-[A-Za-z0-9-]{10,}|AKIA[0-9A-Z]{16}|AIza[0-9A-Za-z_-]{20,}|BEGIN .*PRIVATE KEY' -- . ':(exclude)3d/engine'
```

**0 命中。**

`api_key` 只出现在代码变量、配置字段和 UI 输入框；默认配置里的 `api_key` 为空，真实 key 走 `~/.zhipu_api_key.txt`，不在仓库内。

## 邮箱

```powershell
git grep -l -I -F 'yangjiasanshao@live.com' -- . ':(exclude)3d/engine'
```

**0 命中。**

## 本机路径

```powershell
git grep -l -I -F "C:\Users\$env:USERNAME" -- . ':(exclude)3d/engine'
```

命中 16 个 tracked 文件：

```text
CHANGELOG.md
PROJECT.md
dl_probe.py
docs/_3d_package_verify_relaunch.log
docs/installer-regression-v3.3-observe/install_observe.log
docs/installer-regression-v3.3-observe/whale3d_default.log
docs/renderer-passes.md
docs/stage5-closeout.md
docs/upgrade-regression-v3.2-to-v3.3/install_320.log
docs/upgrade-regression-v3.2-to-v3.3/install_330.log
tools/batch_derive.py
tools/bg_cut.py
tools/demo_sleep_size.py
tools/derive_sheet.py
tools/redo_sleep.py
tools/unify_face_post.py
```

判定：暴露的是 Windows 用户名和目录结构，不是密钥；风险等级低。若以后公开发布，可以选择把证据日志里的绝对路径替换成 `%USERPROFILE%` 或 `<repo>`，但这会改动历史证据，当前不做。

## 云端历史出口审计

`app/main.py` 里 `ChatWorker` 的 `history` 来源共 5 处：

| 行 | 场景 | history |
|---:|---|---|
| 1948 | 普通云端聊天 `_chat_cloud` | `_cloud_history(text, facts)`，≤6 条 |
| 2027 | Agent 工具回填 `_agent_answer` | `memory.recent(5)` + assistant，硬截 6 条 |
| 2189 | 联网学习复述 `_after_web_relearn` | `_cloud_history(question, "")`，≤6 条 |
| 2276 | API 连接测试 | `[]` |
| 3410 | 知识库拉取 | `[]` |

没有发现第四个“全量 `self.history`”出口。

`tools/test_cloud_payload.py` 用本地 HTTP mock 接住真实 `ChatWorker` 请求，实测普通聊天 body 为 `system + 6 条历史 + 当前问句`，共 8 条 message；`h0..h3` 没有发出。输出：`cloud_payload_ok messages=8 history=6`。

## 工作区补充扫描

除 tracked 文件外，又扫了 `F:\WhaleGirlPet` 和账号目录 `F:\WhaleGirlPetApp\accounts\default` 下的文本文件：

- 范围：`.py/.json/.txt/.log/.md/.ps1/.yml/.yaml/.ini/.cmd/.bat/.toml`，单文件 <5 MB
- 排除：`.git`、`.venv`、`build`、`node_modules`
- 文件数：1,610

结果：**没有真实 key**。唯一命中是 `docs/privacy-static-scan-v3.3.md` 里的扫描正则本身（`ghp_...` 模式文本），属于假阳性。

账号配置 `F:\WhaleGirlPetApp\accounts\default\config.json`：

```text
ai_profiles[0].api_key length = 0
legacy ai.api_key length = 0
```

真实 key 仍只在仓库外的 `~/.zhipu_api_key.txt`。

另做了一次真实 `glm-4-flash` 最小连通请求，只含合成句 `只回复两个字：连通`，不含用户数据，详见 `docs/cloud-connectivity-v3.3.md`。

本扫描只覆盖仓库与账号配置文件，不覆盖运行时 prompt 出口；本地知识库摘录已改为云端默认关闭（`kb_cloud=false`），见 `docs/agent-kb-cloud-boundary-v3.3.md`。

## 未覆盖

- 未扫描 `3d/engine` 子模块内部；
- 未扫描 `build`、`.venv`、二进制文件和大于 5 MB 的文件；
- 未做 git 历史全量扫描（`git log -S`）；历史里的旧邮箱/真名是否清理仍未拍板；
- 未检查 GitHub 网页端的邮箱隐私设置。

## 判定

- 当前 tracked 文件的凭据面：**PASS**
- 本机用户名路径：**低风险，保留**
- 历史清理：**未做，需单独决策**
- 24 h 长稳：仍进行中，与本扫描无关
