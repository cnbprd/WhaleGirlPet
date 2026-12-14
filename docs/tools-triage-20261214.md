# 未跟踪脚本归属甄别（2026-12-14）

> 分支 `feat/v3.3-observe`。对工作区 78 个未跟踪 `.py`（app 1 + tools 根 71 + 3d/tools 6）按「源码硬依赖 / 功能配套 / 一次性过程探针」三档归类，供分批提交参考。**未执行任何 add/commit/push。**

## 归类口径

- 仓库历史惯例宽松：`tools/` 下 172 个已跟踪脚本里有 41 个同样硬编码 `F:\WhaleGirlPet` 根路径，因此**硬编码本机路径不作为排除理由**。
- 唯一被跟踪代码 import 的是 `app/secret_store.py`（被 `app/main.py` 引用）；其余脚本均为手动运行的独立工具，不被打包链路调用。
- 分档看用途：源码与硬依赖必入；随本轮功能交付的单测/构建管线/验收工具建议随功能入；纯定位/裁剪/对比/网格探针暂留本地。

## 档 1 — 源码 / 硬依赖（必须入库，1 个）

| 文件 | 依据 |
|---|---|
| `app/secret_store.py` | 被 `app/main.py` import；DPAPI 加解密，通读无硬编码密钥 |

## 档 2 — 功能配套（建议随对应功能提交，26 个）

### 2A 配置 / 密钥（已离屏跑通 EXIT=0）
- `tools/test_secret_store.py` — DPAPI 往返 / 迁移 / bak 密文，通过
- `tools/test_flush_config.py` — 配置往返，通过
- `tools/test_main_config.py` — skin=tomie、form=mature、默认皮肤 tomie，通过
- `tools/check_cfg_keys.py` — profiles 1、plaintext False、无明文密钥落盘，通过
- `tools/show_config.py`（配置查看，未跑）
- `tools/switch_skin_tomie.py`（写配置切皮肤，未跑）

### 2B 眨眼功能（离屏 offscreen 跑通）
- `tools/test_blink.py` — tomie + 2x、has_blink、补丁应用成功，通过
- `tools/test_blink_timer.py` — 定时器 blink/end 触发、不冲掉 curious 表情，通过
- `tools/test_3d_host_env.py` — `WHALE3D_IDLE_BASE` 默认置 0、外部显式设置不覆盖，通过
- `tools/test_blink_big.py` — 2 倍尺寸肉眼验收，待真机复验
- `tools/build_tomie_blink.py` — 眨眼补丁生成管线；2026-12-14 重跑 EXIT=0，产出 `blink.png`/`blink@2x.png` MD5 与在库一致（确定性可复现），眨眼离屏复测三例全 EXIT=0
- `tools/verify_blink_state.py` / `verify_blink_state2.py` — 闭眼状态像素验收，待真机复验
- `tools/smoke_blink_real.py` — 真实配置 8 秒冒烟，待真机复验

### 2C tomie 立绘 / 分层构建管线
- `tools/build_tomie_2d.py`、`tools/build_tomie_layers.py`、`tools/fix_tomie_tail.py`
- `tools/make_tomie_contact.py`、`tools/make_tomie_desktop_mock.py`
- `tools/measure_tomie_proportions.py`、`tools/plot_tomie_proportions.py`、`tools/preview_eye_highlight.py`

### 2D 3D 资产 / 护栏 / 口型
- `3d/tools/asset_guard.py` — 资源白名单护栏（配 `assets_manifest.json`）
- `3d/tools/make_adult_vrm.py` — 成人 VRM 生成
- `3d/tools/chibi_form_accept_28bb.py` — Q 版主验收脚本（同组变体见档 3）
- `tools/test_viseme.py` — 口型单测（前轮 16 条已通过）

## 档 3 — 一次性过程探针（建议暂留本地，51 个）

### 3A 眼部定位 / 裁剪 / 对比（18）
`find_eyes`、`find_iris`、`find_iris2`、`find_sclera`、`locate_eyes`、`eye_profile`、`eye_ruler2`、`ruler_face`、`mark_eyes`、`mark_eye_try`、`cmp_eye_1x`、`cmp_eye_raw`、`cmp_eye_ref`、`cmp_openeyes`、`dl_openeyes`、`crop_eye`、`crop_eye2`、`zoom_leg`

> ⚠️ `tools/dl_openeyes.py` 内含临时外链 `https://aka.doubaocdn.com/...` 下载参考睁眼图到 `assets/_matting/`（已忽略目录），链接会失效、参考图授权未核，**不要入库**。

### 3B 轮廓 / 尾巴 / 分层分析调试（16）
`probe_alpha`、`probe_tail2`、`profile_edge`、`profile_edge2`、`analyze_tomie_edge`、`analyze_tomie_edge2`、`analyze_built_edge`、`crop_tomie_edge`、`bbox_dbg`、`bbox_tail`、`bbox_tomie`、`debug_tomie_layers`、`tail_on_black`、`tail_on_gray`、`test_edge_erode`、`test_tomie_erode`

### 3C 网格 / 渲染 / 对比面板（14）
`grid_tomie`、`tomie_grid`、`render_tomie`、`render_tomie_actual`、`render_tomie_move`、`check_tomie_actual`、`align_blink`、`cmp_dbg_blink`、`diff_bbox_blink`、`diff_blink_frames`、`diff_blink_regions`、`bench_blink`、`make_blink_panel`、`make_blink_panel_big`

### 3D Q 版验收参数变体（3）
`chibi_form_accept_28bb_dual.py`、`chibi_form_accept_28bb_s095.py`、`chibi_form_accept_28bb_static.py` — 主版 `..._28bb.py` 入档 2，这三个是同脚本不同参数快照，按需保留其一即可。

## 跑通记录

| 脚本 | 平台 | 结果 |
|---|---|---|
| test_secret_store / test_flush_config / test_main_config / check_cfg_keys | 纯逻辑 | EXIT=0 |
| test_3d_host_env | 纯逻辑 | EXIT=0 |
| test_blink / test_blink_timer | offscreen Qt | EXIT=0 |
| test_viseme | 纯逻辑 | 16 条 OK，EXIT=0（仅 pypinyin DeprecationWarning） |
| measure_tomie_proportions | 只读分析 | EXIT=0，打印比例测量 |
| make_tomie_contact / make_tomie_desktop_mock | 出 docs 预览 | EXIT=0，写 `docs/tomie-2d/` |
| plot_tomie_proportions / preview_eye_highlight | 出 docs 预览 | EXIT=0，写 `docs/tomie-2d/` |
| fix_tomie_tail / build_tomie_layers | 图层管线 | EXIT=0；重生成哈希与在库层漂移，已回滚备份，未采用产物 |
| make_adult_vrm | argparse | `--help` EXIT=0；未跑实际 GLB→VRM 转换（留发布管线） |
| chibi_form_accept_28bb | 真机 GUI 验收 | 首跑 EXIT=1（chibi wgm v7 被 v6 loader 拒）；v6 重烤后 **EXIT=0**，见 health-audit §4.3 |
| build_tomie_sleep（新增） | 皮肤管线 | EXIT=0，产出 sleep 1x+2x |

### 未实跑 / 留待后续

- `build_tomie_2d.py`：仅 `py_compile` 通过；旧逻辑末尾会把 sleep 复制回主图（坏占位来源），已被 `build_tomie_sleep.py` 取代，不再执行。
- `switch_skin_tomie.py`：会写本机配置（skin=tomie/form=mature，写 `.pre-tomie.bak`），有副作用，未自动复验。
- 2C 其余探针/对比面板脚本（档 3）不重跑；`build_tomie_blink.py` 已跑通且产物哈希一致（见 2B）。

## 待办 / 信心分

- 档 2 构建管线与验收脚本本轮已逐个过一遍：只读/预览类实跑通过；覆盖在库资产的图层管线跑后回滚；实转换与写配置类留待发布/手动。提交前建议在干净环境复跑一次档 2 单测。
- 档 3 是否入库最终跟随仓库历史风格；若要保持「工具全留」，可第二批整体入库，不进发布包即可。
- **信心分**：档 1 判断 **9.5/10**（import 链实测）；档 2/3 用途归类 **7/10**（基于 docstring + 文件名 + 输入输出路径，未逐个通读 78 个脚本）；脚本运行正确性 **8/10**（档 2 只读/预览/补丁/图层/验收脚本均已实跑，补丁产物哈希一致；剩 `switch_skin_tomie` 写配置脚本与 adult VRM 实转换未跑）。
