# v3.3 observe 发布前门禁（2026-11-30）

范围：`feat/v3.3-observe` 的测试安装器与 3.2→3.3 升级路径。**不是公开发布**，没有 tag、没有 GitHub Release。

## 门禁表

| 项目 | 状态 | 证据 |
| --- | --- | --- |
| 3D CI（最新已知 3D 提交 `89f97f5`） | PASS | run `46406432116` success；之后只有 app/docs/test 提交，未改 3D；测试安装器仍是 `0cdfc60` 的旧引擎 payload |
| 3.3 测试安装器构建 | PASS | `dist\3d\WhaleGirlPet-Setup-3.3.0-observe.exe`，7,041,236 B，SHA-256 `108A644F…6AE135D` |
| 隔离 AppId 安装 | PASS | `WhaleGirlPet3D-Test-Observe` 落到 `%LOCALAPPDATA%`，未触碰 `F:\WhaleGirlPetApp` |
| GUI Agent 真机（干净 APPDATA） | PASS（单轮 + 多轮） | 空 `APPDATA` 启动，聊天页空；单轮「现在几点」→「现在21:34…」；多轮「现在几点」→「我刚才问了你什么？」→「你刚才问现在是几点嘛」；`docs/gui-agent-clean-v3.3-observe.md`、`docs/gui-agent-multiturn-v3.3-observe.md` |
| 真实云端 Agent 回填 | PASS（单次合成） | `docs/agent-cloud-real-v3.3.md`；真实 `glm-4-flash` 返回「现在都晚上九点多了…2026年11月30日21:22呢」；非 GUI 完整聊天 |
| Agent 云端回填 body | PASS（本地 mock） | `tools/test_agent_cloud_payload.py`：真实 `_agent_answer` + 真实 `ChatWorker`，body `messages=8 history=6 facts=3 kb=off`；system 含相关 facts，不含 KB/本地记忆上下文 |
| 宿主层 WGM 预检 | PASS（新增，非完整运行时哈希） | `app/pet3d_host.py` 启动前检查 WGM 存在/≥1 MiB/`WGM1`；有 `runtime_model` 或 `files[]` 哈希时再校验 SHA-256；`tools/test_wgm_preflight.py` 输出 `wgm_preflight_ok`；`docs/wgm-host-preflight-v3.3.md` |
| 安装 payload 校验 | PASS | `whale3d.exe` 1,379,840 B / `56B42DD3…E99BD`；WGM 7,249,597 B / `A6CFF46C…4CDDD` |
| 本地 ZIP WGM 闸门 | PASS（新增） | `build_3d_installers.ps1 -ValidateOnly` 校验 observe ZIP 内唯一 `assets/models/whale_girl.wgm`、≥1 MiB、`WGM1`、SHA `A6CFF46C…`；只影响重新构建，现有安装器哈希不变；negface-dev 只有 VRM，明确不套 WGM 闸门 |
| 3.2→3.3 同 AppId 覆盖升级 | PASS | `docs/upgrade-regression-v3.2-to-v3.3/`，注册表 3.3.0，启动 55,126 三角形 / 65 joints / 4/4 弹簧 |
| 真实安装未被测试触碰 | PASS | `F:\WhaleGirlPetApp\whale3d.exe` 仍为 3.2.0.0，mtime 2026-11-28 14:33:40 |
| Agent bridge 工具/预检 | PASS | `agent_bridge_ok 7 tools_prompt 1 hit steps_gate_ok preflight_ok` |
| Agent 聊天流分支 | PASS | 七条 `agent_chat_flow_ok`：工具回填、云端最小工具集、local-only 不回落云端、云端历史 6 条、未知工具兜底、联网复述历史 6 条、追问顺序；一键回归 `tools/run_agent_regression.ps1` → `agent_regression_ok` |
| 云端实际 HTTP payload | PASS（本地 mock） | `tools/test_cloud_payload.py`：普通聊天 body 只有 system + 6 条历史 + 当前问句，共 8 条 message；`cloud_payload_ok messages=8 history=6` |
| 真实 glm-4-flash 连通性 | PASS（合成最小请求） | `ChatWorker` → `glm-4-flash`，合成 prompt `只回复两个字：连通`，返回 `连通`；`docs/cloud-connectivity-v3.3.md`；完整 Agent 行为未验证 |
| 本地知识库上云边界 | PASS（默认关闭 + 设置页开关） | `_system_text()` 云端路由默认不注入 `kb.context_block()`；新增 `kb_cloud` 默认 False，设置页「自定义模型 → 云端模型与本地数据」提供开关；`tools/test_kb_cloud_gate.py` 四条通过；`docs/agent-kb-cloud-boundary-v3.3.md` |
| `security_posture` 纯 Python 导入 | PASS | Qt Worker 拆到 `app/secscan_workers.py`；`tools/test_secscan_import.py` 在屏蔽 PySide6 的导入钩子下输出 `secscan_pure_import_ok` |
| 仓库凭据静态扫描 | PASS（tracked + 工作区文本子集） | 无真实 API key / GitHub token / 私钥 / 已知个人邮箱；2 个 `sk-` 为测试占位；16 个文件含本机用户名路径，低风险；另扫 1,610 个工作区文本文件，账号配置 key 长度 0；`docs/privacy-static-scan-v3.3.md` |
| 24 h 长稳（安装 payload） | 进行中（隔离副本） | 第一轮 `WhaleGirlSoak24hPayload` 被同仓库并行 decouple 自动化按 `whale3d.exe` 名杀进程，判为假失败；payload 复制到 `soakpayload_iso` 并改名 `pet_soak.exe` 后 10 分钟通过（20 样本 / RSS 145.4–146.5 MB / FPS 28.14 / alive=true）；当前 `soak_24h_payload_iso` 18:42:54 启动，04:32:27 1,180 样本 / 9.8 h / RSS 51.1 MB / CPU 3.9% / FPS 24.97；`samples` 相邻间隔 >45 s 为 0，`.err.log` 0 B；峰值 94.8 MB 在 19:24:54，之后稳定在 51 MB 左右；FPS/ RSS 分析见 `docs/soak-progress-analysis-2026-12-01.md` / `healthy=true`；checkpoint 每 10 个样本（约 5 分钟）写一次；20:57→21:02 是正常 checkpoint 间隔，采样数组无缺口，app 进程一直存活；预计 12-01 18:42:54 结束 |
| 源码构建 20 分钟预跑 | PASS（仅预跑） | `WhaleGirlSoak24hObserve3`，30 样本，RSS 50.9 MB，CPU 5.1%，FPS 28.08 |
| 离屏浸泡模式 | KNOWN FAIL | 约 60 s 进程消失；同二进制 `visible` 180 s、`minimized` 120 s 均通过；原因未确认 |
| 面板最小化恢复自动滚底 | PASS（offscreen 自动化） | `tools/test_panel_scroll.py`：可见 30 条后 `max=value=2814`；最小化期间 20 条 pending；恢复后 51 个气泡、`max=value=4834`；`docs/panel-scroll-v3.3.md`；真机视觉复验仍建议做一次 |
| 安装器签名 | 未完成 | 无代码签名，SmartScreen 未知发布者 |
| Agent/Python 进安装包 | 未完成 | 3D 测试安装器只含 3D 核心，聊天/记忆/面板仍是源码运行 |
| 公开发布 | 按设计不做 | 无 tag、无 Release |

## 结论

当前可以继续作为**受控测试候选**使用；不能把 24 h 长稳、离屏稳定性、签名和 Agent 打包写成已完成。24 h 结束后需要把 `soak_24h_payload_iso` 的最终 JSON、日志、RSS/FPS 曲线补进 `docs\soak-payload-v3.3-observe-2026-11-30\`，并把上表状态改为 PASS/FAIL。

## 备注：24 h 首轮假失败

第一轮 `WhaleGirlSoak24hPayload` 在 40 s–540 s 内随机退出，退出码 `-1`、日志末尾 FPS 正常、无 WER/crash dump；同一时段同仓库的 `build\decouple\whale3d-step50..62.exe` 在 17:17–18:18 连续构建并跑 headless 实验。把 payload 复制到独立目录、exe 改名 `pet_soak.exe`（字节/哈希不变）后，10 分钟浸泡通过。结论：首轮失败是**同机并行 decouple 自动化按 `whale3d.exe` 清进程**导致的假失败，不是 payload 自身崩溃；后续 24 h 必须使用隔离副本，或在长稳期间停掉外部 `taskkill /IM whale3d.exe`。

源码目录的 `3d\whale3d.exe`（1,397,760 B / `0A600608…`）与安装器 payload（1,379,840 B / `56B42DD3…`）不是同一文件；源码构建只跑了 20 分钟预跑，最终 24 h 用的是安装后的 payload。

## 备注：引擎子模块

外部流程在 2026-11-30 17:36–19:1x 连续把 `3d/engine` 推到 v0.33.1 → v0.34.1 → v0.34.2 → v0.35.0 → v0.36.0 → v0.37.0，并在 `daf7b2c` 改了窗口时钟（fixed-step Runtime）。本测试安装器仍对应 `0cdfc60` 的旧引擎 payload；`d65fb60` 只补了 `-lcabinet` 链接，使 v0.33.1 的 CI 变绿。

当前分支是**比测试安装器更新的一条线**，不能把 `2581d72` 的 CI 绿当成安装器 payload 的验证。若要把 v0.36.0 纳入发布候选，需要重新出 payload、重跑安装/升级回归和 24 h 浸泡，不能沿用当前安装器哈希。
