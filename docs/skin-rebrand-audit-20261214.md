# 皮肤字样中性化核查与改造台账（2026-12-14）

基线：分支 `feat/v3.3-observe`；三门禁 `check_engine_boundary` / `check_engine_api` / `asset_guard` 复跑均 **EXIT=0**。
主题：运行时皮肤代号 `tomie`、面板显示名「富江·…」与私有台账"对外零出现字样"口径的矛盾核查，以及中性化改名的影响面、兼容方案与待拍板项。

## 1. 口径出处（私有 7 篇，目录已 gitignore）

- `docs/asset-library-20261213/版权风险评估.md:50`：安装包名、窗口标题、代码注释、宣传文案、**模型/贴图文件名**，一律不出现「富江 / Tomie / 伊藤润二 / 蜜雪 / 雪王 / DeepSeek」。
- `docs/asset-library-20261213/provenance.md:19-20`：对外物料不出现上述字样；对外模型名统一自有命名（如「深海女仆」「萝莉形态」），不用原作角色名。
- `docs/asset-library-20261213/借鉴设计规则.md:63-67`：文件名禁用 `tomie_*` 之类；面板显示名禁用「富江」；护栏脚本对文件名关键词拦截。
- `docs/asset-library-20261213/开源许可策略.md:33`：安装包/窗口标题/README 无「富江 / Tomie / 伊藤润二 / …」。

## 2. 实测存量（tracked 入库，按可见性分档）

### 2.1 运行时可达、对外可见（最高优先）

| 位置 | 现状 | 性质 |
| --- | --- | --- |
| `app/paths.py:248` | `"tomie": ("富江·女仆 2.5D", "skins/tomie.png")` | 代号 + 显示名 + 图路径 |
| `app/paths.py:257` | `"mature": ("富江·成熟写实", "skins/mature.png")` | 显示名（key/图名已中性） |
| `app/paths.py:262` | `SKIN_FORM["tomie"] = "mature"` | 形态映射 |
| `app/paths.py:268` | `FORM_DEFAULT_SKIN = {"mature": "tomie", ...}` | 成熟体默认皮肤 |
| `app/paths.py:270` | `FORM_SKINS["mature"]` 列表首位 `"tomie"` | 成熟体可选皮肤 |
| `app/main.py:79` | `DEFAULT_CONFIG["skin"] = "tomie"` | 新装默认 |
| `app/splash.py:32` | `FRAMES = ["skins/tomie.png"]` | 启动屏立绘 |
| `assets/skins/layers/layers.json:3,12-17` | 键 `tomie` + base/skirt/tail 及 `@2x` 共 6 个图名 | 分层弹簧层清单 |

### 2.2 入库文件名（8 张皮肤 PNG）

- `assets/skins/tomie.png`、`tomie@2x.png`
- `assets/skins/tomie_sleep.png`、`tomie_sleep@2x.png`
- `assets/skins/layers/tomie_skirt.png`、`tomie_skirt@2x.png`
- `assets/skins/layers/tomie_tail.png`、`tomie_tail@2x.png`

### 2.3 tracked 探针/构建脚本（6 个）

- 根：`tomie_all.py`、`crop_faces.py`、`crop_head2.py`
- `tools/`：`build_tomie_blink.py`、`build_tomie_sleep.py`、`process_tomie.py`

> 已核查：这些脚本不被运行时 `app/` import 或 subprocess 调用；输出落到 `assets/_matting/`（gitignore）。归属沿用既有 B 类拍板：留本地复用，确需再迁私有仓 `tools/`。

### 2.4 测试硬编码（4 个）

- `tools/test_flush_config.py:7`：`'skin':'tomie'`
- `tools/test_main_config.py:7`：断言 `'tomie' in main.SKINS`、默认成熟皮肤
- `tools/test_blink.py:14`、`tools/verify_blink_state2.py:6`：输出目录 `docs/tomie-2d`

### 2.5 内部台账/注释字样（发布口径待拍板）

3d 评审系列 7 篇、`CHANGELOG.md:163`、`docs/releases/v3.0.27.md`、`docs/CHARACTER.md:35`、`app/main.py:3523-3524` 注释、`installer/whale_pet.iss:8` 注释、`make_preview.py` / `shot_v21.py` / `crop_faces.py` docstring。属开发记录，是否随公开发布保留需单独拍板。

## 3. 护栏盲区根因

- `3d/tools/asset_guard.py:38` 默认 `DEFAULT_ROOT = 3d/assets`，manifest 为 `3d/assets_manifest.json`；根目录 `assets/skins/`、`app/`、`tools/` **不在扫描面**。
- 因此 `BAD_WORDS`（`tomie / 富江 / …`，第 33 行）拦不到 2.1、2.2 的 2D 皮肤；`3d/assets_manifest.json` 内已确认无 tomie（面内干净，漏在面外）。
- 2D 皮肤目前没有 sha256/许可清单；`assets/2d_bridge/manifest.json` 只管表情/动作卡，不管皮肤立绘。扩护栏扫描面前需先补皮肤清单。

## 4. 改名连锁影响点（中性化落地清单）

命名拍板后，按下列点位一次性改齐；图片字节不动，只改文件名与引用字符串。

1. `app/paths.py`：`SKINS` 键/显示名/图路径、`SKIN_FORM`、`FORM_DEFAULT_SKIN`、`FORM_SKINS` 四处。
2. `app/main.py:79`：`DEFAULT_CONFIG["skin"]`。
3. `app/splash.py:32`：`FRAMES` 图路径。
4. `assets/skins/layers/layers.json`：分层键 + 6 个图名字符串。
5. 8 张 PNG 重命名（1x/2x、sleep、skirt、tail）。
6. 旧配置兼容：`paths.py` 增 `LEGACY_SKIN_ALIAS`，`main._load_config()` 返回前归一 `cfg["skin"]`（见 §5）。
7. 测试 2.4 同步新代号与输出目录。
8. 探针脚本 2.3：随图改名或迁私有仓（待拍板）。

### 4.1 既有取值回退现状（已核）

- `pet_window.py:239 / 1010`：`SKINS.get(key, SKINS["default"])[1]`，未知 key 回退 default 图，安全。
- `main.py:3981`：原为 `SKINS[config.get("skin")]` 直接索引，缺回退；本轮已改为 `SKINS.get(..., SKINS["default"])`，编译通过。
- `main.py:1600` `set_skin`：`if key in SKINS` 校验，非法 key 不动作。
- `secondary.py:95`：按 key 取 `layers.json` 段，无 meta 则分层 disabled，安全。
- `panel.py:1199` 菜单遍历 `SKINS.items()`；`1957` `findData(skin)` 找不到时 idx=-1 不报错。

## 5. 旧配置兼容设计

- 背景：老用户 `accounts/<slug>/config.json` 里可能已写 `skin=tomie`；改名后该 key 不在 `SKINS`，虽有图回退，但菜单不选中、形态/分层可能错位。
- 方案：`paths.py` 增加别名表

  ```python
  LEGACY_SKIN_ALIAS = {"tomie": "<NEW_KEY>"}

  def canonical_skin(key: str) -> str:
      return LEGACY_SKIN_ALIAS.get(key, key)
  ```

  `main._load_config()` 末尾 `cfg["skin"] = canonical_skin(cfg.get("skin", "default"))`，下游所有 `config.get("skin")` 即拿到合法 key；落盘时写回新 key，下次启动不再命中别名。
- 形态 `form` 值 `mature/loli` 保持不变（与 skin key 同名但不同义，勿混改）。

## 6. 命名候选（待拍板）

### 6.1 tomie 套（2.5D 分层女仆，当前默认成熟体）

**本轮决策（2026-12-14）：冻结，暂不改名。** 产品重心转 3D，2D 立绘作为过渡保留；文件名/代号/图名本轮不动，待 3D 角色落地时统一换名。下列候选仅作届时参考：

| 方案 | 新 key | 面板显示名 |
| --- | --- | --- |
| A（参考） | `maid2d` | 深海女仆·2.5D |
| B | `tide_maid` | 潮汐女仆·2.5D |
| C | `maid_layer` | 溟月·分层女仆 |

### 6.2 mature 套（写实成熟体；key 与 `mature.png` 已中性，仅改显示名）

**已定：显示名「成熟写实」**（`app/paths.py:257` 已改，编译通过）。key `mature` 与文件名不动。

## 7. 执行顺序与验收

- 已定：`mature` 套显示名「成熟写实」（§6.2）。
- 冻结：tomie 套 2D 立绘本轮不改名（§6.1）；其字样矛盾留待 3D 角色落地后统一处置。
- 待 3D 落地后再启：§4 全部点位、8 张图重命名、§5 兼容层、§2.3 探针去留、§2.5 发布口径。
- 护栏补面仍为独立待办：为 `assets/skins/` 补 sha256/许可清单，`asset_guard` 扫描根扩到皮肤目录，复跑 BAD_WORDS 拦截。

## 8. 信心分与未决项

- 存量清单与行号：**9/10**（`git ls-files` / `git grep` / 读源码实测；扣 1 分：§2.5 各篇"富江"出现频次未逐篇计数）。
- 护栏盲区判断：**9/10**（读 `asset_guard.py` 源码实测 `DEFAULT_ROOT`）。
- 已决：mature 显示名「成熟写实」；tomie 套本轮冻结、重心转 3D。
- 未决：3D 落地后 tomie 新 key 与显示名；§2.3 探针去留；§2.5 发布口径；`mature` key 是否纳入分组；护栏皮肤清单补面。
