# v3.3.0-observe 发布候选证据表

日期：2026-11-30  
状态：**受控测试候选**。无 tag、无 GitHub Release；不对外发布。  
范围：3D 核心测试安装器 `WhaleGirlPet-Setup-3.3.0-observe.exe`，以及 3.2.0-sprite → 3.3.0-observe 的覆盖升级。Python 应用/Agent 不在这个安装包内。

## 一句话结论

安装、隔离、升级、Agent 回归和 payload 结构审计已过；**24 h 前两轮均中断，已改用计划任务重跑 #3，当前不能写成 PASS**。payload 完整性还剩 1 个 C++ 运行时缺口（WGM 不在 `content.json` 哈希内）；宿主层已补启动前 WGM 魔数/大小预检，构建期 ZIP 闸门已补；面板最小化恢复滚底已补 offscreen 自动化，真机视觉复验建议在最终候选上补一次。

## 候选对象

| 项 | 值 |
|---|---|
| 安装器 | `dist\3d\WhaleGirlPet-Setup-3.3.0-observe.exe`，7,041,236 B，SHA-256 `108A644FC82B2EC572FC088BAC07ADAD0D5CB50E73FECD48E4AEC5F4C6AE135D` |
| payload exe | 1,379,840 B，`3.3.0.0`，SHA-256 `56B42DD3BAB62F41995DB363CD4F6BEA79911DA234BB00F57E0646DCBC1E99BD` |
| cooked WGM | 7,249,597 B，魔数 `WGM1`，SHA-256 `A6CFF46C4F28EE99A4AEFD5FF6BA27CDCAA7B49B279D4C4C1C53832245F4CDDD` |
| 来源 CI | run `46384981423`，commit `0cdfc60`，全绿 |
| AppId | `WhaleGirlPet3D-Test-Observe` |
| 签名 | `NotSigned`（安装器与 payload 均未签名） |

## 门禁表

| 项目 | 状态 | 证据 |
|---|---|---|
| 3D 测试安装器构建 | **PASS** | 上面的 7,041,236 B / `108A644F…6AE135D`；`docs\installer-regression-v3.3-observe.md` |
| 测试构建默认目录隔离 | **PASS** | `BuildSuffix` 非空时 `{localappdata}\{AppId}`；`installer\whale3d.iss` 的 `GetPreferredDir` |
| 静默安装（不带 `/DIR`） | **PASS** | exit 0，落 `WhaleGirlPet3D-Test-Observe`；`docs\installer-regression-v3.3-observe\install_observe.log` |
| 安装 payload 哈希 | **PASS** | exe `56B42DD3…`、WGM `A6CFF46C…`，与 ZIP/CI 一致 |
| 包内 manifest | **PASS** | `--headless --frames=60 --no-render` exit 0，`Content manifest: verified package hashes`；`whale3d_default.log` |
| 真实渲染启动 | **PASS** | 55,126 triangles、65 joints、114 morph、`Springs mapped: 4/4 chains`、`Spring bones: 4 chains`；`whale3d.log` |
| 3.2 → 3.3 同 AppId 覆盖升级 | **PASS** | `docs\upgrade-regression-v3.2-to-v3.3.md`；注册表 3.3.0；升级后 exe/WGM 哈希一致 |
| 真实 3.2 安装未被触碰 | **PASS** | `F:\WhaleGirlPetApp\whale3d.exe` 仍 1,370,112 B / `3.2.0.0` / `74E68569…`，mtime `2026-11-28 14:33:40` |
| Agent bridge 工具/预检 | **PASS** | `agent_bridge_ok 7 tools_prompt 1 hit steps_gate_ok preflight_ok`；`docs\agentic-v3.3.md` |
| Agent 聊天流分支 | **PASS** | 七条 `agent_chat_flow_ok`（tool_round / cloud_min_tools / local_only_no_cloud_fallback / cloud_history_6 / no_tool_passthrough / web_relearn_history_6 / followup_message_order） |
| 云端历史窗口 | **PASS（离线 + HTTP mock）** | 普通聊天、工具回填、联网复述最多 6 条；实际 POST body `system + 6 条历史 + 当前问句`；`docs\agent-history-window-v3.3.md` |
| 真实 glm-4-flash 连通性 | **PASS（合成最小请求）** | `ChatWorker` 返回 `连通`；`docs\cloud-connectivity-v3.3.md`；完整 Agent/GUI 行为未验证 |
| GUI Agent 真机（干净 APPDATA） | **PASS（单轮 + 多轮）** | 空 `APPDATA` 单轮「现在几点」→「现在21:34…」；多轮「我刚才问了你什么？」→「你刚才问现在是几点嘛」；`docs/gui-agent-multiturn-v3.3-observe.md`；真实账号未被写入 |
| 本地知识库上云边界 | **PASS（默认关闭 + 设置页开关）** | 云端路由默认不注入 `kb.context_block()`；`kb_cloud` 默认 False，设置页可切换；`tools/test_kb_cloud_gate.py` 四条通过；`docs\agent-kb-cloud-boundary-v3.3.md` |
| `security_posture` 纯 Python 导入 | **PASS** | `app/secscan_workers.py` 隔离 Qt；`tools/test_secscan_import.py` 屏蔽 PySide6 后仍能导入 `secscan` |
| payload 静态完整性 | **PASS（带 1 个缺口）** | `docs\static-audit-v3.3-observe.md`；WGM 运行时哈希未纳入，构建期 ZIP 闸门已补 |
| 24 h 长稳（安装 payload） | **PASS** | `soak_24h_payload_iso3`：2026-12-01 19:43:22 → 12-02 19:43:29，2,880 样本，`valid=true`、`status=done`、`alive_after_soak=true`，RSS 89.2→23.5 MB，FPS avg 20.86，`.err.log` 空；证据 `docs\soak-payload-v3.3-observe-2026-12-01\final.json`、`final.log`、`final-check.json`。仅覆盖 `0cdfc60` payload，不外推到 v0.37.0 或后续改模 |
| 源码构建 20 分钟预跑 | **PASS（仅预跑）** | `docs\soak-observe3-2026-11-30\`，30 样本，FPS 28.08 |
| 离屏浸泡模式 | **KNOWN FAIL** | 约 60 s 进程消失；不是本轮 24 h 模式 |
| 面板最小化恢复滚底 | **PASS（offscreen 自动化）** | `tools/test_panel_scroll.py`：可见 30 条后 `max=value=2814`；最小化期间 20 条 pending；恢复后 51 个气泡、`max=value=4834`；`docs\panel-scroll-v3.3.md`；真机视觉复验仍建议做一次 |
| 安装器签名 | **未完成** | `Get-AuthenticodeSignature` = `NotSigned` |
| Agent/Python 进安装包 | **未完成** | 测试安装器只含 3D 核心 |
| 公开发布 | **按设计不做** | 无 tag、无 Release |

## payload 完整性的两个缺口

1. **WGM 不在 C++ 运行时 `content.json` 哈希校验内**。manifest 只校验 VRM、atlas、sprite manifest 三项；实际加载的是 `assets/models/whale_girl.wgm`（`3d/main.cpp:370`），`content_manifest.cpp:110` 把 `files.size()` 固定为 3，`modelPath` 指向 `.vrm`。构建期有 `WGM1 + ≥1 MB` 闸门（`.github/workflows/3d-build.yml:166-169/187-189`），但 C++ 运行期不校验 WGM 内容哈希。宿主层 `app/pet3d_host.py` 已加启动前 WGM 存在/≥1 MiB/`WGM1` 检查，并支持可选 manifest SHA-256；直接启动 `whale3d.exe` 仍绕过该检查。
2. **本地安装器构建脚本不复核 ZIP 内 WGM**：已在 `b5b4ca3` 补 `Get-ZipWgmInfo`，对 `3.3.*` 包校验 ZIP 内唯一 WGM、≥1 MiB、`WGM1` 并打印 SHA-256；新增 `-ValidateOnly` 实测通过。现有 `WhaleGirlPet-Setup-3.3.0-observe.exe` 是在补闸门之前构建的，哈希不变；重新构建才会经过闸门。

第 1 个是 defense-in-depth 问题，不是当前安装失败；完整修复需要改 C++ manifest 校验逻辑、重出 payload 并重新做 24 h。本轮 24 h 已按当前 payload 通过，但修复应放到下个候选，不沿用本轮证据。宿主层预检已补，但只覆盖经 `Pet3DHost` 启动的路径。第 2 个已补，但只影响后续构建。

## 其他已知未完成

- 无代码签名，SmartScreen 仍会提示未知发布者。
- 面板最小化恢复滚底已有 offscreen 自动化证据；真机视觉复验仍建议在最终候选上做一次。
- 离屏浸泡模式不可用；24 h 使用 `minimized`。
- 白围裙未绑裙摆链、胸衣上缘仍为水平直线、发色/刘海/VRM meta/脸颊小点等外观项未拍板；这些不在本轮发布工程门禁内，但不能写成已完成。
- 分支已被外部流程推进到 engine **v0.37.0**（`89f97f5`），当前安装器仍是 `0cdfc60` payload；本轮结果不能外推到 v0.37.0。

## 24 h 结束后的唯一动作

```powershell
.\.venv\Scripts\python.exe 3d\tools\check_soak_final.py --tag soak_24h_payload_iso3 --json
```

只有 `valid=true`、`status=done`、`alive_after_soak=true`、样本数约 2881，才把本表 24 h 行改为 **PASS**；否则改为 **FAIL / 未完成**，并归档现场。完整步骤见 `docs\soak-finalize-v3.3-observe.md`。

## 明确不做

- 不创建 tag、不创建 Release、不上传任何资产。
- 不把 24 h 写成已通过。
- 不把当前安装器结果外推到 v0.37.0。
- 不在浸泡期间启动第二个 3D、编译、cook 或发 UDP 47832。
