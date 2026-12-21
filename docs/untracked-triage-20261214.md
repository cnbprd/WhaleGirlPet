# 未跟踪文件三分类甄别台账（2026-12-14）

基线：分支 `feat/v3.3-observe`，tracked 工作区干净，未跟踪文件 **749** 个（不含已 gitignore 的 `build/`、worktree 副本、`.venv`、toolchain）。
原则：**不全量入库**。过程帧/日志留本地或归档 Release；实验探针不混公开主干；文档待核来源与署名后再定。

## 1. 分类计数

| 类别 | 数量 | 构成 | 处置方向 |
| --- | --- | --- | --- |
| B 一次性脚本/探针 | 62 | `tools/` 59 个 py + `3d/tools/` 3 个 py | 留本地；确需复用再迁私有仓 `tools/`，不进公开主干 |
| A 文档（待核） | 24 | `.md` 评审/方案/设计 | 逐个核来源、署名、是否含第三方参考素材后拍板 |
| C 过程截图 | 581 | png/jpg/gif 迭代帧、对比图、网格图 | 过程帧留本地；极少数最终版提取到 Release 或 `docs/images/` |
| C 日志/报告/数据 | 82 | `.log/.err.log/.txt/.json/.csv` 浸泡与验收产物 | 不入库；最终验收结论以 tracked 台账为准 |

## 2. B 类：一次性脚本/探针（62）

### 2.1 `3d/tools/` 旧选型验收变体（3）

发布 Q 版选型为 28cj；以下 28bb 旧选型验收探针，与已跟踪 `chibi_form_accept_28bb.py` / `chibi_form_accept_28cj_dual.py` 同族，属历史变体：

- `3d/tools/chibi_form_accept_28bb_dual.py`
- `3d/tools/chibi_form_accept_28bb_s095.py`
- `3d/tools/chibi_form_accept_28bb_static.py`

### 2.2 `tools/` tomie 皮肤/眼睛/边缘/眨眼实验脚本（59）

命名多为探针/对比/调试前缀：`probe_*`、`cmp_*`、`debug_*`、`crop_*`、`find_*`、`bbox_*`、`analyze_*`、`profile_edge*`、`render_tomie*`、`make_blink*`、`mark_eye*`、`ruler_*`、`zoom_*` 等。

引用核查结果：59 个脚本中**无被已跟踪代码 import 或 subprocess 调用**。唯一命中是 `build_tomie_2d.py` 被 `tools/build_tomie_sleep.py` 以注释方式提及（"与 build_tomie_2d 同款"），后者已自带 `decontaminate_white` 实现，不依赖该脚本。

代表名单（全量以 `git status --porcelain` 为准）：

- 眨眼/面板：`align_blink.py`、`make_blink_panel.py`、`make_blink_panel_big.py`、`bench_blink.py`、`test_blink_big.py`、`smoke_blink_real.py`、`diff_bbox_blink.py`、`diff_blink_frames.py`、`diff_blink_regions.py`、`cmp_dbg_blink.py`
- 眼睛定位/轮廓：`find_eyes.py`、`find_iris.py`、`find_iris2.py`、`find_sclera.py`、`locate_eyes.py`、`mark_eyes.py`、`mark_eye_try.py`、`crop_eye.py`、`crop_eye2.py`、`eye_profile.py`、`eye_ruler2.py`、`ruler_face.py`、`preview_eye_highlight.py`、`cmp_eye_1x.py`、`cmp_eye_raw.py`、`cmp_eye_ref.py`、`cmp_openeyes.py`、`dl_openeyes.py`
- 边缘/透明/比例：`profile_edge.py`、`profile_edge2.py`、`analyze_built_edge.py`、`analyze_tomie_edge.py`、`analyze_tomie_edge2.py`、`test_edge_erode.py`、`test_tomie_erode.py`、`crop_tomie_edge.py`、`probe_alpha.py`、`tail_on_black.py`、`tail_on_gray.py`
- 主体/尾鳍/分层：`probe_tail2.py`、`fix_tomie_tail.py`、`bbox_tail.py`、`bbox_tomie.py`、`bbox_dbg.py`、`build_tomie_2d.py`、`build_tomie_layers.py`、`debug_tomie_layers.py`、`check_tomie_actual.py`
- 渲染/网格/比例图：`render_tomie.py`、`render_tomie_actual.py`、`render_tomie_move.py`、`grid_tomie.py`、`tomie_grid.py`、`measure_tomie_proportions.py`、`plot_tomie_proportions.py`、`make_tomie_contact.py`、`make_tomie_desktop_mock.py`、`tail_on_*`、`zoom_leg.py`

## 3. A 类：待核文档（24）

### 3.1 根目录版本评审台账（14）— **已入库 2026-12-14，commit `b853234`**

与已 tracked 的 `3d-arm-pose-audit-20261213.md` 同类，内容为离线评审记录。入库前做过一次内容审：无凭据/密钥、无本机用户名、无第三方素材文件；`VRoid`/`MPFB` 只作为工具名出现，没有授权或转售声明；角色参照词在 `CHARACTER.md` 等 13 篇已入库文档中早已存在，本次没有新增暴露面。`3d-v47-neck-fix-pass-20261211.md` 原本内嵌 11 个指向未跟踪 PNG 的 `![]()` 链接（GitHub 会渲染成破图，也不符合本仓“文档只写帧路径、不嵌图”的惯例），入库时改成了「图：<标题>（本地帧 `xxx.png`，未随仓分发）」，行数不变、正文未删。

- `docs/3d-v46-blockout-review-20261211.md`
- `docs/3d-v47-head-assembly-review-20261211.md`
- `docs/3d-v47-neck-fix-pass-20261211.md`
- `docs/3d-v47-neck-rig-review-20261211.md`
- `docs/3d-v47-neck-rig-review-v2-20261211.md`
- `docs/3d-v48-eyes-review-20261212.md`
- `docs/3d-v52-full-review-20261212.md`
- `docs/3d-v53-engine-smoke-20261212.md`
- `docs/3d-v53-routeA-review-20261212.md`
- `docs/3d-v54-rig-engine-20261212.md`
- `docs/3d-v55-engine-visibility-20261212.md`
- `docs/3d-v56-v57-arms-regression-20261212.md`
- `docs/3d-v58-v59-arms-final-20261213.md`
- `docs/3d-v64-dome-fix-20261213.md`

### 3.2 子目录方案/设计文档（10）

**已入库（3 篇，commit `12f974d`）**：`adult-face-engine-20261213/引擎图集链路与贴片标定.md`、`loli-form-20261213/萝莉形态规格_v1.md`、`modular-pipeline-20261213/模块化角色装配方案.md`。三篇只写引擎图集链路、比例规格与装配架构，入库前已清掉第三方角色名，模块化方案另加了 0.77 补注（`uJoints[128]` 已抬到 1024）。

**维持私有（7 篇，所在目录已在 `.gitignore`）**：`asset-library-20261213/` 下 5 篇（`provenance.md`、`版权风险评估.md`、`素材库使用方案.md`、`借鉴设计规则.md`、`开源许可策略.md`）、`tomie-2d/README.md`、`oss-3d-pipeline-20261213/开源3D角色管线学习笔记.md`。原因：内容含未登记来源的素材台账、不宜公开的第三方信息与处置细节，只适合内部留档。

## 4. C 类：过程截图 / 浸泡日志 / 旧选型报告

### 4.1 截图目录（按迭代批次，581 图）

- 成人头部/面部迭代：`adult-face-engine-20261213`(124)、`adult-rig-20261212`(68)、`adult-head-20261212`、`adult-v48/v49/v50/v51/v52/v52b/v53-*`、`adult-face-v8…v21`、`adult-clothed-v2/v3/v6/v7`、`adult-v56…v64-*`、`body-base-20261212`、`facebig_28cg`、`facebig_28ch3`
- Q 版口型/选型：`qform-mouth-28cg/28ch/28ch3/28ci/28cj/28bx`、`qform-accept-28bb*`（dual/prod/s095/static/prod-buildwgm）、`qform-bodyprop-28ck`
- 宿主浸泡：`host-28bb-accept/prod/smoke5/soak2h`、`host-28bx-smoke5`、`host-28cg-prod-soak2h`
- 皮肤与方案：`tomie-2d`(27)、`asset-library-20261213`(32)、`loli-form-20261213`、`modular-pipeline-20261213`
- 根目录散落过程帧：`v47-*.png`、`v46-vs-2d-20261211.png`、`v33-52arkit-graft-20261211.png`、`3d-vs-2d-gap-20261211.png`、`ref-grid-default.png`

### 4.2 日志/报告/数据（82）

各验收目录内的 `*.log`、`*.err.log`、`err.txt`、`report.json`、`accept.json`、`squash/rss_samples.csv`、`blocked_hashes.json`、`skeleton_contract.json`。结论性验收以 tracked 台账与 Release 附件为准，过程日志不入库。

## 5. 处置建议（执行顺序）

1. **C 类目录与根散落过程图**：补 `.gitignore` 通配/精确目录，保持 tracked 之外可控；需要对外展示的极少数最终帧，单独提取到 Release 附件或新建 `docs/images/`（先核可公开分发）。
2. **B 类脚本**：留在本地工作区；若后续管线要复用某几个，再迁私有仓 `tools/` 或本地 sandbox，不混入公开主干。
3. **A 类文档**：3.1 的 14 篇已核并入库（`b853234`）；3.2 的 10 篇已逐篇过内容，3 篇技术文档入库（`12f974d`），7 篇因含未登记来源与不宜公开的第三方信息，**维持私有**、目录留在 `.gitignore` 内，不再计划入库。

## 6. 未决 / 信心分

- 未逐张打开 581 张截图核对内容，目录归类依据命名与所在批次；个别目录可能混有应保留的最终帧，提取时需目检。
- `asset-library-20261213` 的素材授权状态未核，是 A/C 入库前的主要风险点。
- 信心分：**8.5/10**。脚本依赖关系、目录数量、文件类型均有 `git ls-files` / `git status` / `Select-String` 实测；扣 1.5 分：截图内容未逐张目检，文档来源署名未逐条审阅。

## 7. 追加：B 类脚本落地为忽略规则（2026-12-15）

上一轮遗留的 62 个未跟踪项（59 个 `tools/*.py` + 3 个 `3d/tools/chibi_form_accept_28bb_*.py`）
经逐个确认，全部是 2D 立绘（tomie 素材）做眼、边、尾、眨眼量化的一次性调参脚本：

- 文件名或内容带内部代号，按"对外不出现字样"口径不入库；
- 没有产品代码 import 它们，也没有 CI 引用；
- 其中 `check_tomie_actual.py` 之类名字像门禁，实际是本地比对工具，与
  `check_engine_boundary.py` / `check_engine_api.py` 无关。

处置：在 `.gitignore` 末尾逐条列出（不写 `tools/*eye*.py` 这类宽通配，避免以后正经
工具被误挡），文件本身留在本地磁盘。落地后 `git status --porcelain` 只剩 `.gitignore`
一项改动，`check-ignore` 抽样三条命中对应行号。

结论：公开仓 tracked 与 untracked 两侧都收口，未跟踪项从 62 归零；后续若要复用某个
脚本，先从忽略清单里删掉该行再 `git add`。
