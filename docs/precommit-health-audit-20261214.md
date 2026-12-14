# 提交前健康核查（2026-12-14）

> 分支 `feat/v3.3-observe` @ `b7570e0`，fetch 后与 `origin/feat/v3.3-observe` 0 ahead / 0 behind。本文记录本轮在不提交、不推送前提下，对工作区未提交改动跑的本地门禁、测试、编译与资产链核对。

## 1. CI 门禁本地复跑（全部通过）

| 检查 | 命令 | 结果 |
|---|---|---|
| 引擎边界 | `tools/check_engine_boundary.py` | `ok=true`，无 errors/warnings；runtime sha256 `AF74…31`（3,651,560 B），导入库 `BA22…03`（430,736 B），manifest 提交 `91d9043` |
| 引擎 API 契约 | `tools/check_engine_api.py` | `ok=true`；vendor API `0.69.0` / int `6900`，C ABI 1；必需符号 `JointHit` / `pickJoint` / `projectJoint` 齐全 |

## 2. 逻辑单测（全部 EXIT=0）

| 测试 | 输出 |
|---|---|
| `tools/test_agentic_runtime.py` | `agentic_runtime_ok loads {'read':1,'write':1,'danger':0} steps 2 stop max_steps` |
| `tools/test_agentic_tools.py` | `agentic_tools_ok 14 cards lazy_ok` |
| `tools/test_agent_bridge.py` | `agent_bridge_ok 7 tools_prompt 1 hit steps_gate_ok preflight_ok` |

## 3. 改动代码编译 / 配置校验（通过）

`python -m py_compile`：`app/model_dl.py`、`app/paths.py`、`app/pet3d_host.py`、`app/pet_window.py`、`app/splash.py`、`app/secret_store.py` 全部 EXIT=0。

`assets/skins/layers/layers.json` JSON 解析合法。

`app/secret_store.py` 通读：Windows DPAPI 加解密工具，**无硬编码密钥**，可入库。

安全加固复核（2026-12-14 续）：`model_dl.resolve_gguf_url` 兜底从网页提取 `.gguf` 直链处，补 `url_is_safe` 过滤（原仅入口与下载闸门校验，提取链未二次过滤）；`tools/test_security_fixes.py` 新增 model_dl 白名单 6 例，复跑 **35 passed / 0 failed**。`updater.py` 下载链来自 GitHub API `browser_download_url`，无页面正则兜底，下单前 243/246 行已校验，无需改。

## 4. 资产链核对

### 4.1 已齐备

- tomie 主图：`tomie.png` 267×512、`tomie@2x.png` 534×1024。
- 分层：`tomie_skirt.png/@2x`、`tomie_tail.png/@2x`，倍率正确（267×512 ↔ 534×1024）。
- 眨眼补丁：`expressions/patches/blink.png`（7,064 B）、`blink@2x.png`（22,875 B）。
- 打包走目录级 `--add-data assets\skins`（`build.ps1:54`），新增皮肤随目录进包。

### 4.2 ~~缺口~~ sleep 差分已补全（2026-12-14 收尾）

源图 `assets/_matting/tomie-blink-raw.png`（RGBA 1109×2126，同构图闭眼版）经与 `build_tomie_2d.py` 同款管线（透明边距裁剪 +2px padding、去外部近白 halo、premultiplied Lanczos 缩放）产出，脚本 `tools/build_tomie_sleep.py` 可复现。

| 产物 | 尺寸 | 大小 | 实测 |
|---|---|---|---|
| `assets/skins/tomie_sleep.png` | 267×512 | 135,158 B | RGBA alpha (0,255)，透明 58%；MD5 与主图不同，坏占位已替换 |
| `assets/skins/tomie_sleep@2x.png` | 534×1024 | 439,165 B | RGBA alpha (0,255)，透明 59%；命名命中 `_load_pix` 的 `@2x` 拼接规则 |

核验：
- 双眼闭合、闭眼眼线与睫毛在位，红唇；发型/女仆装/鲸鱼尾/姿态与主图一致。
- 同底度：sleep@2x 与主图 `diff>30` 像素占比 **8.8%**；对照既有 `default_sleep@2x` 为 **82.0%**（完全重绘的不透明素材），tomie sleep 同底度明显更高，批次级轻微线宽/发丝漂移，可接受。
- 路径规则：`_sleep_rel` 由主图 `skins/tomie.png` 推导出 `skins/tomie_sleep.png` 命中；`_load_pix` 放大 >1.2 倍时拼 `tomie_sleep@2x.png` 命中。两路径 `os.path.exists=True`。
- `layers.json` 只注册 base/skirt/tail，sleep 为整图差分、不走分层，无需改层表。
- 坏占位备份移至 `build/tomie_sleep.badcopy.bak`（不入仓）。

> 容错现状（历史）：`pet_window.py:_sleep_rel` 找不到 sleep 图就靠姿态装睡；`_load_pix` 找不到 @2x 退回原图，均不报错。

### 4.3 chibi v47 WGM v7→v6 重烤（2026-12-14 修复，验收 EXIT=0）

**现象**：`3d/tools/chibi_form_accept_28bb.py` 首跑 EXIT=1，引擎日志 `Form: second body load failed: load failed: …v47_eyeline28bb_fullbody.wgm`、`Scene: 1 nodes`、`Form ignored: chibi (no --form2)`；桥接指令发出（`python_set_form_*=true`）但无第二身体可切，adult→chibi delta 仅 0.243。

**根因（源码实读）**：运行时 `3d/engine/src/model.cpp:3157` `kVersion = 6u`，加载校验 `4 ≤ version ≤ 6`（model.cpp:3826/3937）。chibi wgm 头版本字节为 **7**（本地 WIP v7 容器补丁，未回灌官方源码，见 `3d-arm-pose-audit-20261213.md` §5.2/尾注），被 v6 loader 判 `bad header` 拒绝。

**修复**：用当前源码编译的 v6 cook `3d/engine/build/whale3d-cook.exe` 从源 GLB `build/v47/v47_eyeline28bb_fullbody.glb` 重烤：

| 产物 | 结果 |
|---|---|
| 新 wgm | v6 容器，`valid:true, version:6`；33,724 triangles / 25 joints / 88 morph；1,389,360 B |
| `tex0.msz` | 164,581 B，MD5 与 v7 原件**相同**（`4CD73A88C7…`） |
| `tex1.msz` | 285 B，MD5 与 v7 原件**相同**（`DC5C274BE9…`） |

- v7 原件三件套备份至 `build/v47/_v7-backup-20261214/`；中间产物在 `build/v47/_v6test/`（build/ 不入仓）。
- 复跑验收：`second_body_ready=true`、`scene_two_nodes=true`、`switch_chibi/adult_logged=true`、双向 `python_set_form=true`；adult→chibi delta **7.073**（>1.0），adult→adult_back delta **0.113**（< 7.073×0.5），**EXIT=0**。截图：adult 代理 vs chibi 女仆 Q 版（深蓝长发/围裙/鲸尾），贴图在位未颠倒。
- 观察项（非本轮阻塞）：chibi 脸部贴片在小尺寸下偏暗、眼细节不清；源 GLB 弹簧链 0 条（cook 日志 `springs: 0 chains, vrm=0`）。
- **发布前待办**：`3d/assets/models/whale_girl_chibi_v47.wgm`（被 `.gitignore:74` `3d/assets/models/*.wgm` 忽略、走 Release）当前仍是 **v7** 头，打包 Release 时须替换为本次 v6 重烤产物；入库的 `whale_girl_chibi_v47.tex0.msz` 与 v47 tex0 MD5 一致，无需更新。

### 4.3.1 仓内发布副本替换 + 全 wgm 版本排查（2026-12-14 收尾实测）

**选型厘清**：仓内发布副本 `whale_girl_chibi_v47.wgm` 内嵌 sidecar 是 `v47_eyeline28cj_fullbody.tex0.msz`，即 **28cj**（非本地 dual 验收的 28bb）。为不擅自改动选型，本轮用 28cj 自己的源 GLB `build/v47/v47_eyeline28cj_fullbody.glb` 走 v6 cook 重烤（仅修容器版本、保留 28cj 选型）：34,533 triangles / 25 joints / 92 morph，仅 tex0；`tex0.msz` MD5 与原件相同。

**仓内替换**：旧 v7 备份至 `build/chibi-wgm-v7-backup-20261214/`；新 v6 覆盖 `3d/assets/models/whale_girl_chibi_v47.wgm`（1,418,378 B，头版本 `06`，sha256 `7049e22d16639206b85559c7ef9278c42ed0b00a7255e3f1615b9a8f780a7e40`）。`3d/assets_manifest.json` 该条目 sha256 已同步，实测磁盘与 manifest **match=True**；`3d/tools/asset_guard.py` 复跑 **EXIT=0**（34 文件 / 34 条，无第三方参考素材）。

**离屏加载 + 可视验收**：
- `test_wgm_only.exe` 对仓内 28cj v6：**EXIT=0**，34,533 tri / 146 nodes / 120 meshes，draw plan 121 primitives→32 batches，drawstats/modelstats 一致，无 GL error，sidecar 贴图找到。
- 复用现成探针 `3d/engine/build/tests/pose_render_test.exe`（hidden GL 离屏）加载该 wgm 出 5 姿态 PPM，**EXIT=0**；neutral 帧转 PNG 目检：深蓝长发、白围裙 + 深蓝女仆裙、右侧鲸尾、肤色四肢与袜口在位，贴图未颠倒、无明显错位；脸部偏小偏暗（与 28bb 既有观感一致，非本轮回归）。帧非空（前景像素 28.9%）。产物在 `build/v47/`（gitignore，不入仓）。

**全发布 wgm 版本排查（test_wgm_only 逐个离屏加载）**：

| wgm | 头版本 | 离屏加载 | 进安装包 | 备注 |
|---|---|---|---|---|
| `whale_girl.wgm`（adult 主形态） | v4 | **EXIT=0**，67,928 tri / 65 joints，统计一致 | 是（安装器枚举） | 4≤v≤6，正常 |
| `whale_girl_chibi_v47.wgm` | v6（本轮已修） | **EXIT=0**，34,533 tri，统计一致 | 是 | 本轮修复 |
| `realistic_v33.wgm` | v7 | **EXIT=1** load failed | 否（安装器未枚举） | app 代码零引用，历史/备选资产 |
| `realistic_v45.wgm` | v7 | **EXIT=1** load failed | 否（安装器未枚举） | 同上 |

- 安装器 `installer/build_3d_installers.ps1` 按显式清单打包 `whale_girl.wgm` / `whale_girl_chibi.wgm` / `whale_girl_chibi_v47.wgm`，两个 v7 realistic **不会进 Release 包**；是否重烤或从 manifest 摘除留发布前拍板。
- 选型未决：最终发布 chibi 用 28cj（仓内当前）还是 28bb（本地 dual 真机验收通过），二者源 GLB / morph 数 / tex 配置不同，待拍板。

## 5. 待办（提交前）

1. ~~补 tomie 闭眼 sleep 差分（1x 267×512 + 2x 534×1024）~~ **已完成（2026-12-14）**，见 4.2；随 `assets/skins` 目录进包。
2. 71 个未跟踪 `tools/*.py` 逐个甄别：正式工具入库、一次性调试脚本忽略。
3. ~~`.gitignore` 补排除~~ **已落地（2026-12-14）**：新增 `assets/_ref/`（未授权参考模型目录）、根目录 `render-*.png`、`3d/assets/shaders/*.bak` 与 `*.v23bak`。`check-ignore -v` 已验证命中；`preview.png` 未被误伤。注意 `tomie_sleep.png` 目前是主图复制的坏占位，补到闭眼差分前不要随 `assets/skins` 整目录 add 提交。
4. `ASSET-NOTICE.md` 第 5 条 CC BY-NC-SA 署名措辞与上游作者核对后再提交。
5. ~~chibi `whale_girl_chibi_v47.wgm` 仍是 v7 头~~ **已替换为 28cj v6（2026-12-14）**，见 4.3.1。发布前剩余：① 发布包模型与 QA 副本一致性复核；② 两个 v7 `realistic_v33/v45.wgm`（不进包、app 零引用）重烤或从 manifest 摘除，待拍板；③ chibi 最终选型 28cj vs 28bb 待拍板。

## 6. 信心分

- 门禁/单测/编译结论：**9/10**（命令实跑、EXIT 与输出留痕）。
- 资产缺口判断：**8/10**（MD5 比对 + 尺寸实测 + 代码容错路径已读）。
- sleep 差分补全：**8/10**（尺寸/alpha/MD5/路径规则/同底度全部实测留痕；未跑真实桌宠睡眠态 GUI 截图，仅离屏 + 像素核验，故扣 2 分）。
- chibi v7→v6 重烤：**9/10**（根因读源码定位、cook validate 版本/sidecar 留痕、28bb 真机验收 EXIT=0；仓内 28cj v6 已离屏加载 EXIT=0 + neutral 帧目检贴图在位；扣 1 分：28cj 未走 dual 真机双形态验收、未长期 soak、脸部偏暗与 0 弹簧链未评估是否源资问题、最终 28cj/28bb 选型未决）。
- 发布 wgm 版本排查：**9/10**（4 个 wgm 头版本字节 + test_wgm_only 加载结果 + 安装包枚举路径全部实测；扣 1 分：realistic v7 处置方式待拍板）。
- 71 个 tools 脚本归属：**5/10（低于 7，未逐个审阅）**。
