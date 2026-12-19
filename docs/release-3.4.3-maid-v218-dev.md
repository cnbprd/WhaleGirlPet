# WhaleGirlPet 3D 女仆测试构建说明（3.4.3-maid-v218-dev）

- 构建日期：2026-12-19
- 资产基线：`whale_girl_b1_maid_v218_relaxedhands`（v218）
- 壳程序：`whale3d.exe` SHA256 `2e32c29f9ca8cf3fc710dfccc57ab28817bf3c17341530ee2bd86818cc5e219f`（win-shell-0130/0131 同一二进制）
- 定位：**未签名开发测试包**（AppId `WhaleGirlPet3D-Test-MaidV218`，Suffix `-maid-v218-dev`），用于内部验收，不等同正式生产发布包。

## 1. 校验和

| 文件 | 大小 | SHA256 |
|---|---|---|
| `WhaleGirlPet-Setup-3.4.3-maid-v218-dev.exe` | 12,093,148 B | `fce117b38ddf690a9d7f386f348d2cf4bdae3352536994d13dac59ea1ebe8439` |
| `whale3d-maid-v218-dev.zip` | 11,893,878 B | 见同目录文件（32 条目） |
| `3d/assets/models/whale_girl_b1_maid_v218_relaxedhands.vrm` | 12,814,212 B | `2f3fe070fab3565fcdb1bc02634e3047694f306722dd803a108176b458e9d394` |
| `3d/assets/models/whale_girl_b1_maid_v218_relaxedhands.wgm` | 3,763,915 B | `7ec74a39d68a6b02f6bb13db4f63061e8bd33dc95d67934a9c8594dfad38beef` |

安装包同目录 `WhaleGirlPet-Setup-3.4.3-maid-v218-dev.exe.sha256` 侧车内容与实算一致。PowerShell 校验示例：

```powershell
Get-FileHash .\WhaleGirlPet-Setup-3.4.3-maid-v218-dev.exe -Algorithm SHA256
# 应为 fce117b38ddf690a9d7f386f348d2cf4bdae3352536994d13dac59ea1ebe8439
```

## 2. 本版要点

- 资产沿用 v218：在 v215 fingerrig 基础上把双手 24 根手指骨预旋 6° / 20° / 14°（累计约 40°，朝掌心内收），自然微卷 rest 手势直接烘进资产；不改顶点、UV、材质槽、关节数、弹簧数、morph 数。
- 资产硬约束保持不变：`meshes=15 prims=31 tris=119661 joints=188 morphs=95`；物理弹簧 36 条；manifest 3680 条。
- 发布观感：壳层 `applyReleaseToon()` 为亮色 2-band Toon（shadow 0.10 / rim 0.20 / faceLift 0.95 / 无描边），`WHALE3D_TOON=0` 可退回 Standard 对照。
- 认知链与动作：ASR→LLM→TTS→UDP 情绪总线、口型 RMS、ARKit 表情、8 链手指 IK 均沿用既有已验证版本。

## 3. 已完成的验收（证据索引）

| 项 | 结果 | 台账/证据 |
|---|---|---|
| VRM lint | `meshes=15 prims=31 tris=119661 joints=188 morphs=95 \| OK` | 节 232 / v227 |
| asset_guard | 扫描 3678 / manifest 3680 / 黑名单 30 / 感知哈希 28 → OK | 节 232 / v227 |
| 16 机位差分 vs v215 | TOTAL 1260 px（仅手部相关机位变化，其余 11 机位 0） | 节 232，`build/route_b/v218_*` |
| UDP 四情绪实收 | happy / surprised / sad / neutral 全收（48124） | 节 232，`v218_udp.log` |
| 性能 | idle 66.6–70.9 fps，walk 65.4–74.0 fps，p50 1.27–1.86 ms，hitch 1 | 节 232，`v218_perf_*.json` |
| idle/walk 尾×裙穿模 | 动态新增交叉 0/120 | 节 234，v220 |
| 全身衣片/发肩动态穿模 | 尾×m6p0 恒 55、独立新增 0；发肩静态贴合未恶化 | 节 235，v221 |
| 强拖拽抖动（30–240 px） | 尾×m6p0 恒 55、独立新增 0；发×衣片肩峰值 952–990 后饱和 | 节 238–239，v224/v225 |
| 发肩静态接触定位 | 后颈隐藏接触 65 对 + 前侧长发束贴衣 885 对（仅占肩区头发顶点 2.8%） | 节 240，v226 |
| 安装包 | 静默安装/卸载 exit 0；包内 headless exit 0；包内 0 号机位 vs v218_0 diff=0 | 节 233，v219 |
| 发布候选 QA | 12/12 PASS（哈希、lint、manifest、zip、壳、侧车、guard 全一致） | 节 241，v227 |

## 4. 已知限制（如实说明）

- 安装包未签名（SignPath 申请被拒），首次运行可能触发 SmartScreen；请先按上表校验 SHA256。
- 前侧长发束与女仆装前胸/肩线为模型自带贴合（静态 885 对交叉，占头发 2.8% 顶点），属造型层叠，不计划用局部推点硬清零；极端甩窗时会有有限滑动换对（峰值约 +10%），尾×衣片始终零新增。
- 身体大角度急摆的穿模定量尚未测：引擎 self 采样路径跳过 `applyNodeRotationOverrides()`（`usesOzz=0`），`setNodeRotation` 不进入关节导出；需私有仓修引擎后再补测。
- 拇指 6 根骨仍零权重（拇指为 61v 凸起、无独立指管）；8 链手指 IK 与运行侧手势壳层尚未接入产品。
- 许可口径：公开 `main` 分支为 MIT 历史归档，3D 引擎源码在私有仓、后续版本为 PolyForm Noncommercial；B 类署名/演示素材核准前不入公开仓。