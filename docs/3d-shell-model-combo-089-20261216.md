# 设置窗「模型」下拉框从死 UI 改为真实 .wgm 枚举 + 原地热换（2026-12-16）

引擎侧本轮起点 0.88.0 `9e50b02`，提交途中并发会话推进到 0.89.0 `a009cbc`（C ABI
握手 + 契约快照门禁，公开仓 vendor `8954683`），本改动已 rebase 到 0.89.0 之上。
私有仓提交 `449e6f0` 只动 `hosts/win-shell/shell_ui.{h,cpp}` 与同目录 `README.md`。

## 起因

- `ShellUi::buildSettingsControls()` 里「模型」下拉框写死两项「鲸鱼娘 v1 (VRM) / 方块占位」，
  和 0.86 动态动画下拉同属遗留静态 UI；而产品已是 cooked-only（`placeholder.glb`
  无头实测 `EXIT=1`、`Cooked load failed`）。
- `ShellUi::applySettings()` 里 `modelFile = "whale_girl.wgm"` 写死，`newModelPath`
  恒等于 `oldModelPath` → 在设置窗选什么模型都不会换模。

## 改了什么（只动壳）

- `listCookedModels(assetBase)`（`shell_ui.cpp` 匿名命名空间）：`FindFirstFileW`
  扫 `<assetBase>/assets/models/*.wgm`，`whale_girl.wgm` 排第一、其余按文件名排序；
  每次打开设置窗现扫（丢个新 `.wgm` 进去不用重编），目录读不到时退回单项 `whale_girl.wgm`。
- `modelDisplayName()` 补四个显示名：`whale_girl_chibi_v47.wgm`→鲸鱼娘 Q版 v47、
  `whale_girl_chibi.wgm`→鲸鱼娘 Q版 v1、`realistic_v45.wgm`→写实 v45、
  `realistic_v33.wgm`→写实 v33；下拉标签写成「显示名 · 文件名」，当前模型的选中行按
  `model_->sourcePath()` 的文件名对齐。
- `ShellUi::modelChoices_`（新增成员，`shell_ui.h`）：保存下拉每一行对应的文件名；
  `applySettings()` 用 `CB_GETCURSEL` 行号取文件名拼 `assets/models/<文件>`，选中项
  等于当前模型时照旧只应用 clip/face/animator。

## 实测

工具链：`build\wg3d-sdk-089`（0.89.0 实编前缀，`check-installed-sdk.ps1` → `PACKAGE OK`，
`api=8900`）→ `build\win-shell-089\whale3d.exe`（3,606,562 B，sha256 `3590F617…3719F`）；
运行目录 `build\win-shell-run-089`。自动化脚本 `model_switch_probe.py`（托盘双击开设置窗 →
`CB_SETCURSEL` → `WM_COMMAND 2004`，12 次切换采样耗时/内存）与 `model_switch_visual3.py`
（应用后关窗 → `ImageGrab(include_layered_windows=True)` 抓真实分层窗口）。

| 场景 | 结果（0.89 壳） |
| --- | --- |
| 无头可加载性（5 个 .wgm） | 全部 `EXIT=0`：`whale_girl` 67928 tri/65 关节/114 morph、`chibi_v47` 34533/25/92、`chibi` 17844/28/165、`realistic_v45` 31304/52/97、`realistic_v33` 44308/52/0 |
| 下拉框内容 | 5 项，初始选中 `鲸鱼娘 v1 · whale_girl.wgm`；每次重开选中项跟随当前模型（0→4→2→3→0） |
| 首次原地加载（同进程，无 relaunch） | `chibi_v47` 170 ms、`whale_girl` 重载 37 ms、`realistic_v45` 428 ms、`chibi` 122 ms、`realistic_v33` 378 ms（0.88 壳首轮：82–89 / 39–57 / 261–406 / 18–81 / 225 ms） |
| 已加载过的模型再切 | 全部 `ms=0`（命中 `Model::loadCookedAsset` 的 `cache_`） |
| 帧循环确认 | `fps=` 行 triangles 67928 → 34533 → 31304 → 17844 → 67928，`animator=self` 每次按新关节数重连（65/25/52/28），恢复后 fps≈30 |
| 可见性 | 关窗抓图四者互不相同：Q版 v47 女仆装蓝发（`vis3-1-chibi_v47-b.png`）、写实 v45 蓝衣短发、Q版 v1 方块风蓝帽、鲸鱼娘 v1；`realistic_v33` 仅日志验证（`ok=1`） |
| 日志错误 | 全程无 `truncated` / `failed` / `restore` 行，进程存活未重启 |
| 内存（RSS / private） | 101/151 → 139/204（+Q版 v47）→ 161/233（+首次重载 whale_girl）→ 202/307（+写实 v45）→ 211/318（+Q版 v1）→ 249/394（+写实 v33），MB；之后 6 次重复切换不再上涨 |

## 要诚实说明的局限

1. **`Model::cache_` 不淘汰**（`src/model.cpp` `loadCookedAsset`，`cache_.push_back(next)`
   后只增不减）：每新加载一个不同模型 RSS 阶梯上涨一次，5 个全加载后约 +148 MB；
   在已加载集合内来回切才持平。要真正压住需要引擎侧做有界缓存/淘汰，属未做项。
2. **`<300ms` 目标只有部分达标**：产品 `whale_girl.wgm`、两个 Q 版首载均 <300 ms；
   `realistic_v45`（428 ms）与 `realistic_v33`（378 ms）首载超线，仅缓存命中后为 0 ms。
3. **初始加载不进 `cache_`**：启动走 `Model::load()`，首次经设置窗切回 `whale_girl.wgm`
   会再加载一份（37–57 ms，+22 MB）；之后才命中缓存。
4. **设置窗是模态的**（`showSettings()` 自带 `GetMessage` 循环）：开窗期间桌宠主循环
   暂停、画面不刷新，要关窗后才看得到换的新模型。既有设计，本轮未改。
5. `realistic_v33.wgm` 未单独截图；`placeholder.glb` 不在枚举内（cooked-only 不可用）。

## 发布件与门禁

- 发布件 `3d\whale3d.exe` 已换成 0.89 构建（3,606,562 B，sha256
  `3590F6174F9EFBE3A23AA2FCBF7669D9DF7BAA8492E0E2DF65A7417ABEC3719F`）；旧件
  （0.88，3,586,043 B，sha256 `440AF3C1…FFDA`）备份在
  `build\win-shell-backup-published-pre089-20261216\`。`3d\wg3d.dll` 已是并发会话同步的
  0.89.0（3,791,515 B，sha256 `F738691F…3748`），未动。`3d\` 目录无头冒烟 `EXIT=0`、
  fps≈30。
- 公开仓三门禁（vendor 0.89.0 下）：`check_engine_boundary.py` EXIT=0、
  `check_engine_api.py` EXIT=0、`asset_guard.py` EXIT=0（`[guard] OK`）。
- 本机 `build\wg3d-sdk-087/088`、`build\win-shell-088` 等目录未持久（并发会话清理），
  本轮重建了 `wg3d-sdk-089`、`win-shell-089`、`win-shell-run-088`、`win-shell-run-089`。