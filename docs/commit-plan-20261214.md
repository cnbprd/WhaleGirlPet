# 分批提交清单（2026-12-14，待确认，未执行 add/commit/push）

> 分支 `feat/v3.3-observe` @ `b7570e0`，与远程 0/0。本清单把已核实可入库的改动按主题聚成 6 个逻辑 commit；档 3 过程探针、坏占位资产、未授权素材、临时外链**排除在本批之外**。

## 提交前硬约束

- 不 `add` 档 3 的 51 个探针脚本（见 `tools-triage-20261214.md`）。
- ~~不 `add` `assets/skins/tomie_sleep.png`~~ **已解除（2026-12-14）**：闭眼差分 1x+2x 已补齐（见健康核查 4.2），随 Commit 1 入库；旧坏占位备份在 `build/`，不入仓。
- 不 `add` `tools/dl_openeyes.py`：临时外链 + 未核授权参考图。
- wgm 一律走 Release，不入库（`*.wgm` 已忽略）；msz 按历史惯例入库。
- 推送前再过一遍 `ASSET-NOTICE.md` 第 5 条 CC BY-NC-SA 署名措辞。

## Commit 1 — feat(skin): tomie 2.5D 皮肤接入

**已改**
- `app/paths.py`（注册 tomie、归 mature、成熟体默认皮肤）
- `app/splash.py`（闪屏帧换 tomie）
- `assets/skins/layers/layers.json`（tomie base/skirt/tail + pivot）

**新增资产**
- `assets/skins/tomie.png`、`assets/skins/tomie@2x.png`
- `assets/skins/tomie_sleep.png`、`tomie_sleep@2x.png`（闭眼差分，2026-12-14 补齐）
- `assets/skins/layers/tomie_skirt.png`、`tomie_skirt@2x.png`
- `assets/skins/layers/tomie_tail.png`、`tomie_tail@2x.png`

**配套工具（档 2C）**
- `tools/build_tomie_2d.py`、`tools/build_tomie_layers.py`、`tools/fix_tomie_tail.py`
- `tools/build_tomie_sleep.py`（sleep 差分生成管线，可复现）
- `tools/make_tomie_contact.py`、`tools/make_tomie_desktop_mock.py`
- `tools/measure_tomie_proportions.py`、`tools/plot_tomie_proportions.py`、`tools/preview_eye_highlight.py`

**测试**
- `tools/test_main_config.py`（skin=tomie、form=mature、默认皮肤 tomie，已跑通）

**排除**：档 3 眼部/轮廓探针；`assets/_matting/` 源图与 `build/` 坏占位备份不入仓。

## Commit 2 — feat(pet): 2D 眨眼补丁

**已改**
- `app/pet_window.py`（眨眼定时器、闭眼 130ms、睡眠/表情/步态跳过、补丁同步 `_full_base`）

**新增资产**
- `assets/expressions/patches/blink.png`、`blink@2x.png`

**测试 / 工具（档 2B）**
- `tools/test_blink.py`（已离屏跑通）、`tools/test_blink_timer.py`（已跑通）
- `tools/test_blink_big.py`、`tools/verify_blink_state.py`、`tools/verify_blink_state2.py`、`tools/smoke_blink_real.py`（待真机复验）
- `tools/build_tomie_blink.py`（眨眼补丁生成管线）

## Commit 3 — feat(3d): v47 Q 版适配与资源护栏

**已改**
- `app/pet3d_host.py`（v47 候选路径、按模型选 adult/legacy 缩放、`IDLE_BASE=0` 默认注入）
- `installer/build_3d_installers.ps1`（28bb/28cg/28cj 三个 dev 包、WGM gate、sidecar 校验）

**新增资产**
- `3d/assets/models/v47_eyeline28cj_fullbody.tex0.msz`
- `3d/assets/models/whale_girl_chibi_v47.tex0.msz`
- `3d/assets_manifest.json`（护栏白名单）

**工具 / 测试**
- `3d/tools/asset_guard.py`、`3d/tools/make_adult_vrm.py`
- `3d/tools/chibi_form_accept_28bb.py`（主验收；dual/s095/static 三个变体留档 3）
- `tools/test_3d_host_env.py`（已跑通）

**注**：`whale_girl_chibi_v47.wgm` 被忽略，随 Release 分发；manifest 已登记。**发布前注意**：该 wgm 仍是 v7 容器头（v6 loader 拒载），Release 包须换用 2026-12-14 v6 cook 重烤产物（见 health-audit §4.3）；入库 tex0.msz 哈希未变，无需更新。

## Commit 4 — feat(security): 下载 URL 白名单与 DPAPI 密钥落盘

**已改**
- `app/model_dl.py`（仅 https / http 回环，非安全地址拒绝下载与解析；兜底从网页提取的 `.gguf` 直链同样过 `url_is_safe` 过滤，内网/http 链不下发）

**源码**
- `app/secret_store.py`（DPAPI 加解密，被 `app/main.py` 引用，无硬编码密钥）

**测试 / 工具**
- `tools/test_security_fixes.py`（35 passed / 0 failed；含 model_dl 白名单 6 例：https 放行、http 内网/回环后缀域名/file/空 拒绝、回环放行）
- `tools/test_secret_store.py`（已跑通）、`tools/test_flush_config.py`（已跑通）
- `tools/check_cfg_keys.py`（已跑通，无明文密钥落盘）
- `tools/show_config.py`、`tools/switch_skin_tomie.py`

## Commit 5 — chore(installer): 旧版迁移脚本绝对路径与静默跳过确认

**已改**
- `installer/whale3d.iss`（PowerShell 改 `{win}\System32\...` 绝对路径；静默安装 `WizardSilent` 下跳过迁移确认弹窗）

## Commit 6 — docs: 评审记录、授权署名与口型单测

**已改**
- `ASSET-NOTICE.md`（第 5 条 CC BY-NC-SA 署名，链 CREDITS.md）
- `.gitignore`（`assets/_ref/`、根目录 `render-*.png`、`3d/assets/shaders/*.bak` / `*.v23bak`）

**新增**
- `CREDITS.md`
- `docs/` 下本轮评审 `.md`（含 `3d-arm-pose-audit`、`precommit-health-audit`、`tools-triage`、`observe-sync-viseme` 及 v46–v64 系列评审）
- `tools/test_viseme.py`（口型单测，前轮 16 条通过）

**暂缓**：`docs/` 下 574 张截图、56 个 log、21 json、4 txt、3 jpg、1 csv 体量大，建议按评审目录单独评估，不随本批批量 add。

## 待你确认的点

1. Commit 分组与顺序是否认可（security 可提到 skin 之前）。
2. `ASSET-NOTICE.md` 上游署名「上善无形（溟月）、ZipZipPipe（女仆版）、这个刀子真甜（Q 版）」是否准确。
3. 两个 v47 msz 是否随源码入库，还是也走 Release（当前按历史 msz 入库惯例列入）。
4. docs 截图归档范围：只入 md，还是连关联目录截图一起入。

## 信心分

- 文件归属与主题分组：**8/10**（改动 diff + 资产引用 + 单测输出已核）。
- 入库可行性：**7/10**；档 2 中构建/验收脚本未逐个实跑，提交前建议干净环境复跑单测。
- docs 截图范围：**5/10（低于 7）**，未逐个核对目录与图的归属。
