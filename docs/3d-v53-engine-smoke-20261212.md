# 3D 大肥鱼 · v53 进引擎冒烟记录（2026-12-12）

## 结论

**v53 可以进引擎、可以跑，但是"静态姿势"版本：36 个脸部 morph 可用，没有骨架 → 没有 idle 呼吸/walk。**
cook 与 headless 120 帧冒烟通过（exit 0 / gl_error 0x0 / center_alpha 255），不能宣称"完整可动桌面宠"。

## 管线（全部实测）

| 步 | 命令 | 结果 |
|---|---|---|
| 1 导出 | `blender --background build/body/build_adult_v53_export.py` | `adult_v53_full.glb` 1,952,788 B；头发程序化渐变在导出前换回纯色 `V53_HairSolid (0.02,0.10,0.24)`（v20 教训：程序化节点 cook 进引擎全黑） |
| 2 cook | `3d/engine/build/whale3d-cook.exe adult_v53_full.glb adult_v53_full.wgm` | exit 0；`72584 triangles, 0 joints, 36 morph targets`；wgm 2,009 KB |
| 3 冒烟 | `3d\whale3d.exe adult_v53_full.wgm --headless --frames=120 --fixed-dt=0.016667` | exit 0；`headless done frames=120 gl_error=0x0 center_alpha=255 render=1`；fps=7.0（p50=2.91ms / p95=91.56 / p99=304.85，hitch=8，慢帧集中在前几帧编译/回读）；rss=70.4MB private=87.1MB |

注意：用旧构建 `whale3d-headless.exe`（11-28）跑会 `Primary VRM load failed` 后回退 legacy `whale_girl.glb`（2076 tris），**那个结果不能作为 v53 证据**；本记录用 12-11 主 `whale3d.exe`（cooked-only）加载的是真 72584 tris 模型。

## 缺口（如实，不虚报）

1. **0 joints / 0 animations**：v53 blend 只有 66 组 Mixamo 顶点组（`mixamorig:Hips...`），**没有 Armature 对象/Armature modifier**——12-12 早上的 66 骨骨架在并行分支 `adult_clothed_rigged_v1.blend`（女仆装 v1 头）上，没并进 v53 这条 v52b 链。所以引擎 `self animator init failed: no skin/nodes`，idle 是静态站姿；`Dynamics`（点击/拖拽 squash）仍生效（日志 `Dynamics state: on=1`），36 个 morph（含 Blink/Surprised/Sad/Angry 眼/眉键）可经情绪总线驱动。
2. **fps=7.0** 是全功能生产 exe（region 回读 + dynamics + render）在冒烟窗口下的 wall-clock 均值，被 8 个 90–300ms 慢帧（首帧编译/回读）拉低；p50 只有 2.91ms。真实桌宠场景下需另跑长稳（24h 浸泡）才能下性能结论。
3. 无 `content.json`/`_whale_girl_face_neg.png` 侧车（legacy 路径加载，日志 `Content manifest: absent`）——正式打包要补 manifest 与负面脸侧车。

## 下一步（按依赖）

1. **骨架合并**（2–4 天，v47 文档估过）：把 `adult_clothed_rigged_v1.blend` 的 66 骨 Armature 并进 v53 blend，给 52 个 mesh 加 Armature modifier + 权重（body 66 组已有，直接可绑），重导 GLB（带 skin）→ cook → `0 joints` 变 `52/66 joints` → self animator 的 idle 呼吸/walk 才有东西可采。
2. 补 `content.json` 与负面脸侧车，走正式打包闸门（`WGM1` 魔数 ≥1MB 已有）。
3. 24h 浸泡 + 安装包（沿用 v3.3-observe 的 `installer/build_3d_installers.ps1` 模式）。

## 产物

- `build/body/adult_v53_full.glb` / `adult_v53_full.wgm`（2,009 KB）
- `build/body/v53_main120.log` / `v53_main120-summary.json` / `v53_main120.jsonl`
- 导出脚本 `build/body/build_adult_v53_export.py`
