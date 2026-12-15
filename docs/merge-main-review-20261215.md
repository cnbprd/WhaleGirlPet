# 与 main 合并的冲突评审（2026-12-15）

**基线**：`feat/v3.3-observe` = `b86be5d`，`origin/main` = `57e64db`，merge base
`a0c65bd`；observe 领先 **371**、落后 **16**。`git merge-tree --write-tree` 预演：
**10 个冲突文件**（本轮摘掉 4 个 shader/passes 文件后从 14 降到 10）。

main 独有的 16 个提交里，真正带内容的是：`1fe68cb`（v3.3.1 Toon + 双形态资产发布）、
`d799403`（把 MIT 从 ASSET-NOTICE 拆出）、`c523379`（GitHub Pages 落地页）、
`0abd6d2`（早期演示 GIF）、`e4eebea`（默认分支摘 engine 源码）、
`5abb75d` + `57e64db`（加 logo 又撤回）。

## 1. 文本类逐文件建议

| 文件 | main 侧 | observe 侧 | 建议 |
|---|---|---|---|
| `LICENSE` | 仍是 MIT 全文 | PolyForm Noncommercial 1.0.0（133+/21−） | **取 observe**。MIT 原文已在 `LICENSE-MIT` 保留（main 无此文件）；`LICENSE-SCOPE.md` 写清了版本分界，两个方向都不丢法律史 |
| `LICENSE-SCOPE.md` | 13 行简版（"main 是 MIT 历史归档分支"） | 52 行完整版：生效版本、允许/禁止用途、商业许可、引擎与二进制、资产、贡献者 7 节 | **取 observe**（超集），但**补一句 main 作为归档分支的定位**，否则读者不知道 main 为什么还是 MIT |
| `ASSET-NOTICE.md` | 4 条，第 4 条写"代码按 MIT" | 5 条，第 4 条改"自本文件首次提交起 PolyForm"，新增第 5 条角色谱系 + CC BY-NC-SA 4.0 署名（上善无形/溟月、ZipZipPipe、这个刀子真甜） | **取 observe**。前提是 `CREDITS.md` 的署名经你核准——这条是唯一需要人确认的署名事实 |
| `README.md` | 顶部两块状态块（11-28 / 12-03），徽章 `License-MIT` | 单块状态（11-30 转 public、v3.3.0-observe 未发版），徽章 `PolyForm Noncommercial`，标题下补"引擎叫鲸鱼娘、可执行文件仍叫 `whale3d.exe`"，能力表补说话口型/SAPI/本地 TTS | **取 observe**，但把 main 的"默认分支 = MIT 归档"一句并进 observe 的状态块（和 LICENSE-SCOPE 同一口径） |
| `3d/README.md` | 摘源码后的口径（254 行差异，observe 更新） | 公开树口径 + vendor 边界 + 源码依赖工具 SKIP | **取 observe** |
| `docs/index.html` | 落地页初版 | 2 行差异：hero 图改标"cleaned demo still" | **取 observe** |
| `docs/visibility-plan.md` | 初版 | 2 行差异：记录仓库自 2026-11-30 起 public | **取 observe** |

一句话：**7 个文本冲突里 6 个是"observe 是 main 的超集/更新"，只有署名事实（第 5 条）和 main 的归档定位需要人工确认**，其余可直接按 observe 收口。

## 2. 二进制演示图（需选边）

| 文件 | main（2026-11-28） | observe（2026-11-29） |
|---|---|---|
| `docs/demo/whale3d-demo.png` | 66,023 B，520×680，`BA1348F7…` | 207,818 B，520×680，`A4C799F9…` |
| `docs/demo/whale3d-demo.gif` | 189,138 B，`4C3C3092…` | 199,951 B，`1E9BF415…` |

目检结论（两张都看过）：

- **main 版**：同一个 3D 白模主体，但右下角**叠了一张 2D 动漫立绘**（蓝发女仆装）。这张 2D 图来源未登记，正是"演示素材署名口径"的风险点。
- **observe 版**：同一机位、同一姿势，**只有 3D 主体与网格背景，没有 2D 叠加**，对应提交信息 `clean hero demo`。

建议：**取 observe 版**；main 版若要留档，放 Release 附件，不进主干。

## 3. 建议的合并动作（待你点头再执行）

方向上有两种读法，我建议按第一种走：

1. **先 `git merge origin/main` 进 observe**（把 v3.3.1 发布资产、Pages 落地页、MIT 拆分带进来），
   冲突按上表逐文件取 observe，`docs/demo/*` 取 observe；
2. 复跑三门禁 + `examples/scene` 断言 + asset_guard 34/34；
3. 再决定是否用 PR 把 observe 快进到 main（这步会改变默认分支的许可与 README 口径，
   属于对外可见动作，建议单独一次操作）。

反向（main 合并 observe）会立刻把默认分支切成 PolyForm + v3.4 口径，属于"发布决策"，
不适合夹在冲突处理里做。

## 4. 未决与风险

- `1fe68cb` 带进来的 v3.3.1 双形态资产会在合并时新增若干 WGM/贴图；`asset_guard` 的
  34 条 manifest 需要确认是否要同步扩容，否则合并后第一次跑门禁可能报警。
- `CREDITS.md` 的三位上游作者署名来自你此前的口径，我未向上游页面二次核实。
- main 的 `docs/social-preview*`、Pages 配置与 observe 的 `docs/index.html` 改动是否互相覆盖，需合并后实际打开页面确认。

信心分：**8.5/10**。分叉数、冲突清单、文件字节/哈希/尺寸、提交列表均为 `git merge-tree`
/ `git cat-file` / `git log` 实测；扣 1.5 分：署名事实未向第三方核实，页面渲染与资产扩容
只能合并后验。