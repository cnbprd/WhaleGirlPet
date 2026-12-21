# 广告位数据底座与衣橱归属保护

> 2026-12-20 · 对应 owner 决策：零食商城先做「数据与权限底座」；真实厂家（如卫龙辣条）等有广告合作后再插入；厂家商品由 owner 审核后导入；衣橱做「发布资产归属保护」。

## 1. 现在落地了什么

| 模块 | 文件 | 作用 |
|---|---|---|
| 主人策略 | `data/ownership/owner_policy.json` | owner=`cnbprd`、受保护路径、广告分类/数值上限/必填披露字段 |
| 赞助零食清单 | `data/shop/sponsor_snacks.json` | 正式清单，**当前为空**（还没有真实广告合作，不放假广告） |
| 衣橱哈希清单 | `data/wardrobe/wardrobe_manifest.json` | `assets/skins/` 全部 62 个文件、17,308,406 B（文本统一 LF 后）的 SHA256 基线 |
| 门禁/导入工具 | `tools/owner_guard.py` | 校验、重批衣橱清单、owner 审核后导入厂家商品 |
| 仓库归属 | `.github/CODEOWNERS` | 全部路径归 `@cnbprd`；衣橱/商城/3D 模型/门禁显式列出 |
| CI 门禁 | `.github/workflows/ownership-guard.yml` | PR/push 跑校验 + 2D 零食加载冒烟 |
| 发布门禁 | `.github/workflows/release-assets.yml` | 打 2D 归档包前跑 `owner_guard.py verify` |
| 客户端只读接入 | `app/snacks.py` | 读取已审核且在合同期内的 active 商品；带 `ad` 元数据；自动补分类（如「零食」） |
| 2D 打包 | `WhaleGirlPet.spec` | 把 `data/shop`、`data/ownership` 打进 2D 归档包 |

**边界（不夸大）**：
- 本地 `owner_guard.py` 是“一致性与审核痕迹”门禁，不是加密权限；真正的“别人不能改”靠 GitHub 规则集 + CODEOWNERS + 只有 owner 能合并/发版。
- 3D 模型目录 `3d/assets/models/` 有 3,671 个顶层文件、约 4.2 GB，暂不逐文件哈希（会拖慢 CI/仓库）；它由 CODEOWNERS + 分支规则集 + 发布门禁保护。2D 衣橱 `assets/skins/` 已逐文件哈希。
- 当前只做数据与权限底座，**没有改商城 UI**。后续要把 `item["ad"]["label"]`（“广告/品牌合作”）显示到商城卡片上，属于下一步 UI 工作。

## 2. 零食广告位数据格式

一条厂家商品长这样（示例只用来说明格式，**没有写进正式清单**）：

```json
{
  "key": "sp_weilong_latiao",
  "id": "weilong_latiao",
  "brand": "卫龙",
  "name": "卫龙辣条",
  "emoji": "🌶️",
  "cat": "零食",
  "cost": 10,
  "hunger": 12,
  "mood": 12,
  "intimacy": 1,
  "exp": 8,
  "water": 0,
  "status": "active",
  "ad": {
    "is_ad": true,
    "label": "广告",
    "partner": "卫龙",
    "campaign": "2027Q1-launch",
    "disclosure": "品牌合作",
    "landing_url": "https://example.com/weilong"
  },
  "contract": {"ref": "合作编号", "start": "2027-01-01", "end": "2027-03-31"}
}
```

规则：
- `key` 必须以 `sp_` 开头，导入后不可与内置零食/玩具/新品 key 冲突；
- `name` ≤ 12 字；`cat` 可用 `主食/肉鱼/甜点/饮品/水果/高档/玩具/新品/零食`；`零食` 分类只在有 active 赞助商品时由客户端动态加进商城分类；
- 金币价 `cost` 必须在 4~45，并满足现有通胀护栏（`hunger>=35` 至少 22、`hunger>=20` 至少 12、`mood>=20` 至少 20）；
- `ad` 必填：`is_ad=true`、`label`（≤6 字）、`partner`（≤24 字）、`disclosure`（≤24 字）；`landing_url` 如填写必须 `https://`；
- `status`：`active` / `paused` / `retired`；只有 `active` 且处于 `contract.start~end` 内才会被客户端加载，过期自动隐藏；
- `review` 由工具生成：`reviewed_by` 必须是 `cnbprd`，并带条目内容哈希 `review_hash`；手改清单里任何一个字段都会导致哈希不匹配、CI 失败。

## 3. 厂家上架流程（owner 审核后导入）

1. 厂家/合作方给资料：品牌、商品名、分类、广告披露文案、落地页（可选）、合作起止日期、合作编号。
2. owner（或代 owner 操作的助手）按模板整理成候选 JSON，核对：有合作授权、广告标识清楚、不破坏金币经济、链接为 https。
3. 导入正式清单（只有 git 身份为 `cnbprd` 且 `--approved-by cnbprd` 才允许）：

```powershell
.\.venv\Scripts\python.exe tools\owner_guard.py import-sponsor 候选.json --approved-by cnbprd
.\.venv\Scripts\python.exe tools\owner_guard.py verify
```

4. 提交并推送；CI 校验通过后生效。需要下架时，把同一 `key` 的候选改成 `"status": "paused"` 或 `"retired"` 再导入一次（会重新生成审核哈希），或等合同到期由客户端自动隐藏。

已演练（仅写入 `build/owner_guard_test/` 临时副本，**正式清单仍为空**）：
- 导入 `sp_weilong_latiao`（卫龙辣条，分类「零食」）→ `SPONSOR_CATALOG OK: 1 item(s)`；
- 客户端只读加载 → `SPONSOR_ITEMS` 命中、分类自动出现「零食」、`by_key` 可取到并带 `ad` 元数据；
- 合同过期条目 → 客户端过滤不显示；
- 篡改已导入条目的 `cost` → `verify` 报 `review_hash 不匹配` 并失败；
- 非 owner 身份导入 → 报 `--approved-by 必须是 owner='cnbprd'` 并拒绝。

## 4. 衣橱归属保护流程

当前受保护的衣橱资产：`assets/skins/**`（62 个文件，17,308,406 字节；文本类资产按 LF 规范化后计算哈希，避免 Windows/Linux 换行差异）。

- 普通贡献者/使用者：只能看、只能提 PR；不能直接推送到 `main` / `feat/v3.3-observe`，PR 改了 `assets/skins/`、`data/wardrobe/`、`data/shop/`、`app/snacks.py` 等路径时，必须由 `@cnbprd` 作为 Code Owner 审核批准。
- owner 要改衣橱贴图/新增皮肤时：
  1. 改 `assets/skins/**`；
  2. 重批清单（要求 git `user.name` 与 `--approved-by` 都是 `cnbprd`）：

```powershell
.\.venv\Scripts\python.exe tools\owner_guard.py refresh-wardrobe --approved-by cnbprd
.\.venv\Scripts\python.exe tools\owner_guard.py verify
```

  3. 提交被改的皮肤文件 + 新的 `data/wardrobe/wardrobe_manifest.json`。
- 如果别人改了皮肤文件却没更新清单，或偷偷更新清单但 `approved_by` 不是 `cnbprd`，CI 的 `owner_guard.py verify` 会失败；即使对方连清单一起改，公开仓的 PR 也必须经 owner 审核才能合入，fork 的修改不会自动覆盖上游，也不能触发上游发布。
- 正式 Release 只能在 `cnbprd/WhaleGirlPet` 上游发布；3D 主线为本地手动打包，打包前同样先跑一遍 `owner_guard.py verify`。

## 5. GitHub 侧权限（真正的强制层）

已在仓库配置（与 `owner_policy.json` 的 `branch_ruleset_refs` 一致）：
- Ruleset 名称 `owner-only-release-assets`，ID `30046122`（Repository ruleset，`enforcement=active`）；
- 覆盖 `refs/heads/main`、`refs/heads/feat/v3.3-observe`；
- 禁止删除分支、禁止非快进强推；
- 必须通过 PR 合入，至少 1 个批准，要求 Code Owner（`@cnbprd`）审核，新提交会驳回旧批准；
- `cnbprd`（GitHub user id `143266639`，User bypass actor，`bypass_mode=always`）保留直推/合并旁路，避免锁死 owner 自己。

> 注：以上 GitHub 规则集需要仓库 admin 权限；规则集的具体 ID/状态可用 `gh api repos/cnbprd/WhaleGirlPet/rulesets` 复查。公开仓无法阻止别人 fork 后改自己的副本，但那些修改既不能覆盖上游，也不能以 `cnbprd/WhaleGirlPet` 名义发布。

## 6. 校验命令与本次证据

```powershell
.\.venv\Scripts\python.exe tools\owner_guard.py verify --json
# => {"ok": true, "issues": [], "warnings": []}
```

本次实测：
- `OWNER_GUARD OK`：policy + CODEOWNERS + wardrobe(62 files) + sponsor_catalog(空清单) 全过；
- `APP_LOADER_OK` / `APP_EXPIRY_FILTER_OK` / `TAMPER_REJECTED_OK` / `NON_OWNER_REJECTED_OK` / `WARDROBE_TAMPER_REJECTED_OK` / `ALL_TESTS_OK`；
- 衣橱清单 SHA256：`B4AFFF4086C68B722FF6F781FA6CF50D83F749262F2A65251FDD86EC03A5B895`（9,807 B，生成时刻以清单内 `generated_at` 为准）。
- 跨平台修正：首轮 GitHub Actions 在 Linux checkout 后发现 3 个 JSON 文本文件（`layers.json`、`hair_trial.json`、`default_rig.json`）在 Windows 为 CRLF、Linux 为 LF，导致哈希不一致；已改为文本统一 LF 后哈希，并在本地用 `git show` 的 blob 字节交叉验证一致。