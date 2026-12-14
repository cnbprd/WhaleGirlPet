# 分批提交清单（2026-12-14）

> **落地状态（2026-12-14 收尾）**：以下 6 组已在本地 `feat/v3.3-observe` 提交，**未 push**（ahead 6 / behind 0）。基线 `b7570e0`。
>
> | Commit | 哈希 | 主题 |
> |---|---|---|
> | 1 | `2c10798` | feat(skin) tomie 皮肤 + sleep 差分 + 分层资产 |
> | 2 | `118e936` | feat(pet) 2D 眨眼补丁 + 离屏眨眼回归 |
> | 3 | `0c33079` | feat(3d) v47 Q 版适配 + 资源护栏 + 28cj tex0 msz |
> | 4 | `678e176` | fix(security) URL 白名单 + DPAPI secret_store |
> | 5 | `9c0b7db` | chore(installer) 迁移脚本绝对路径 + 静默跳过 |
> | 6 | `09dac69` | docs 台账/评审 md + .gitignore + viseme 单测 |
>
> **本批暂缓（仍在工作区，未 add）**：
> - `ASSET-NOTICE.md`（modified）、`CREDITS.md`（untracked）：上游署名未核准，待确认后单独提交。
> - 578 张 docs 截图 + 85 个 log/json/csv/jpg/txt：调试/验收产物，按口径不随本批入库。
> - 62 个未跟踪 tools `.py`：档 3 一次性探针 + 2C 存疑/预览脚本 + 2B 待真机复验脚本（`smoke_blink_real`/`test_blink_big`）+ 写配置的 `switch_skin_tomie.py`，第二批再评估。
> - 历史 v46–v64 评审 md、asset-library 来源/清单 md、loli-form/modular-pipeline/oss 中文 md：与素材授权/题材归属绑定，第二批逐条核。
>
> 原始分组方案见下。

> **二次收口（2026-12-14，四项决策已执行）**：
>
> | 项 | 决策 | 实测证据 |
> |---|---|---|
> | 推送 | `feat/v3.3-observe` 推远端 | ahead 6 → 推送后归零 |
> | 署名 | `ASSET-NOTICE.md` 第 5 条 + `CREDITS.md` **单独立项提交**，可独立回滚 | 与 `CREDITS.md` 谱系表逐条对应 |
> | chibi 选型 | **保留仓内 28cj**（已过离屏验收）；28bb 作为 dual 真机对照保留在 `build/`，不回滚资产 | 34,533 tri / 146 nodes / 120 meshes，EXIT=0 |
> | realistic v7 | 用 `build/realistic/*.glb` 以 **v6 重烤覆盖**，不删除；v7 原件备份 `build/realistic-v7-backup-20261214/` | v33 44,308 tri、v45 31,304 tri（含 97 morph），两者 EXIT=0；`asset_guard` 34/34 OK |
>
> v7 拒载的真实原因：仓内所有引擎（vendor 0.69.0 与本仓 0.76.0 头）都是 `kVersion = 6`，读入口判 `version > kVersion → "cooked: bad header"`。**升级 vendor 不会让 v7 变可读**，只能重烤或摘除；先前"引擎太旧"的判断作废。
>
> 仍未做：28cj 的 dual 真机双形态与长稳 soak。发版前需补，或在 release note 里降级声明。

> **引擎 vendor 升级与运行时接线（2026-12-14 第三批）**
>
> | 项 | 结果 |
> |---|---|
> | vendored 引擎 | `0.69.0` (`91d9043`) → **`0.76.0`** (`10d9f28`)，`3d/engine` 检出该提交 |
> | 重新构建 | `wg3d.dll` 3,693,281 B，sha256 `ECF9E38D…56934`；导入库 447,888 B |
> | vendor 清单 | `vendor/wg3d/engine-manifest.json` 由 `tools/make-vendor-manifest.ps1` 重新生成（44 个头文件，`c_api.h` 首次进入扁平布局） |
> | 宿主重编 | `3d/whale3d.exe` 1,335,808 B，sha256 `F2AF4A86…7A02`；双形态冒烟 30 fps、无 GL 错误 |
> | 新 API 落地 | `setLookAt/clearLookAt` 驱动光标注视；`setTwoBoneIK` + `setTwoBoneIKWeight` 驱动摸头挥手；`springState` 供诊断探针 |
> | 弹簧迁移 | 引擎内部在 `Model::load/loadCookedAsset` 两条路径自动迁移，宿主无需调用；未在本机做长时换装 soak |
>
> **踩坑记录（对后续接线有用）**
> - `setTwoBoneIK(..., weight = 0)` 返回 true 但**会移除链**，等价于"没装"。首帧必须用极小正权重（本次 0.001），否则后续 `setTwoBoneIKWeight` 全部落在不存在的链上。
> - 骨骼名不是 `RightArm0`。直接用 `[regex]` 扫 wgm 里的 ASCII 会把后续字节粘成后缀（`RightArm0`/`Neck1`/`Spine13`），这些名字 `jointPosition` 解析为 0；真实骨骼名是 `RightArm`。判定办法：`WHALE3D_IK_PROBE=1` 逐个试探三元组，只有父链成立才返回 true。
> - 摸头判定原本只认 `Head`/`Neck`，实际射线命中的是 `HairBack1`，已把 `Hair`/`Face` 一并算作头部。
>
> **28cj dual 真机双形态验收（通过）**
> - 资产 `3d/assets/models/whale_girl_chibi_v47.wgm`，1,418,378 B，sha256 `7049E22D…7E40`，34,533 tri / 25 joints。
> - 布局用生产口径 `0.95x / y=0.00`（不是 28bb 截图用的 1.30x）。
> - 成人→Q 版画面差 **3.699**，切回成人回位差 **0.137**（< 差值一半）；`second body ready`、`Scene: 2 nodes`、两次 `Form:` 日志、Python `set_form` 双向返回 true 全部成立。
> - 脚本：`3d/tools/chibi_form_accept_28cj_dual.py`；报告 `build/qform-accept-28cj-dual/chibi_form_accept.json`。
> - 仍未做：30 min 以上 soak、以及 28cj 在装包环境（`dist/`）里的同一套切换。
>
> **look-at / 挥手验收（通过）**
> - `3d/tools/lookat_wave_accept.py`：Head 关节解析成功、右臂链 ready、摸头触发、左右注视帧的头部区域差 1.733（>0.8 阈值），面部特征质心 0.4853 → 0.5278（方向与光标一致）。
> - 挥手轨迹（模型空间）：右手 `(-0.089, 0.904, 0.027)` → `(-0.387, 1.620, 0.091)`，目标 `(-0.42, 1.70, 0.10)`；0.45 s 后截图可见手抬到头侧，1.4 s 后回落。
> - 回退开关：`WHALE3D_LOOKAT=0` / `WHALE3D_WAVE=0` 恢复 0.69 行为。

> **Q 版（28cj）接入同一套手势（2026-12-14 第四批）**
>
> | 项 | 成人 | Q 版 |
> |---|---|---|
> | 手臂链 | `RightArm → RightForeArm → RightHand` | `UpperArm.R → ForeArm.R → Hand.R`（Blender 命名，右侧在 +X） |
> | 挥手目标 | `(-0.313, 1.614, -0.057)` | `(0.248, 1.520, 0.090)` |
> | 头部朝向轴摆幅 | 0.54（`WHALE3D_LOOKAT_TRACE` 的 `axis` x 值） | 0.54 |
>
> - 安装逻辑改为**按身体试两套 rig**，命中哪套用哪套；目标点由该身体自己的 `Head` 关节 + 手臂骨长（root→mid 的两倍）推出，不再写死世界坐标，所以换装不用重新调常数。
> - Q 版命中日志里出现 `mixamorig:Head`，说明这一版 Q 资产是 Mixamo 命名混 Blender 骨架；`Head` 仍能解析，look-at 不受影响。
> - 验收脚本 `3d/tools/lookat_wave_qform_accept.py`：切形态 true、链 ready、摸头触发、`pick` 命中 `mixamorig:Head`、头部轴摆幅 0.54（≈±16°）。像素差 0.778 偏弱，是因为 Q 版头小且被头发盖住，判定以轴为准。
> - 修掉一个验收脚本的坑：点击偶发落在透明区、被穿透到桌面，改为在投影锚点附近 5 个偏移点重试，直到日志出现 `Wave: triggered by head pat`。
> - 仍未做：Q 版挥手幅度偏低（手到下巴高度），是短手臂 + 目标点可达性约束的结果，要不要更夸张的姿态得先定美术口径。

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
