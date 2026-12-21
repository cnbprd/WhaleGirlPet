# WhaleGirl B1 女仆线 v65 验收记录（2026-12-17）

产物：`build/route_b/whale_girl_b1_maid_v65_mat8.vrm` / `.wgm`（md5 `7470ba2d23ff9ae0dbd3acda025644c1`，16,560,736 B）

| 项目 | 结果 | 证据 |
|---|---|---|
| 材质数 | **8**（≤8 门禁达成） | EyesMerged 合并 EyeWhite+EyeIris（1024×1024 图集，引擎按 1-v 采样，虹膜上半区/眼白下半区） |
| 三角面 / 节点 / 网格 | 83,531 / 208 / 15 | cook + 引擎加载日志 |
| Skinning | 188 joints，加载正常（>128 走 palette 路径） | `self animator ready: 188 joints, clips=idle/walk` |
| Morph | 570 | cook 日志 |
| Spring | 36/36 mapped（noRoot=0, noSelf=0），colliders 3 spheres | 引擎 stderr |
| Draw plan | primitives=30, batches=15, merged=4, max_batch=12 | 引擎 stderr（cook 日志的 batches=29 为 cook planner 视图，以引擎加载为准） |
| 画面回归 | vs v64：full_neutral 0 px / face_happy 0 px / face_neutral 2 px（抗锯齿级） | v64expr vs v65expr PPM 差分 |
| 情绪 | happy 7,230 / sad 4,801 / surprised 2,567 px | 脸部特写 vs neutral，阈值>6 |
| 口型 | aa 945 / Fcl_MTH_A 946 / speaking 0.35 1,014 / speaking 1.0 2,721 px；权重 0.318→0.857 | expr_shot_toon 三帧 + `morphWeight` |
| 弹簧强度回归 | SWINGA=60, 1.4Hz, 120 帧：Tail03 x 0.2696–0.3660（≈9.6cm），ax 饱和 −0.2186 rad，az ±0.25 rad，|v|≤2.19，nonfinite=0 | v65swingexpr |
| GL | 全部帧 `glerror=0`，`GLERR after` 0 次 | engine_v65_expr.out / engine_v65_swing.out |
| 身体数值 | 裸高约 172cm、腰围 58cm、臀围 75cm（v56 口径，v64/v65 未改几何） | 第 33–36 节 |

未完成 / 未验证：UDP 实收（三情绪、口型 speaking level 仅走引擎 Model API）、尾/裙逐三角面碰撞定量、Toon 接入桌宠壳（shaders 覆盖未提交）、造型精修项（围裙胸口硬边、袖子螺旋原资产造型、头饰扁片感、耳鳍偏灰）未再改动、git 未提交、未回写 `3d/assets/models`。
---
## v66 增量（2026-12-17）
- 产物升级为 `whale_girl_b1_maid_v66_chest.vrm/.wgm`（md5 `b675f948bd89744867b643c34bf86b65`，16,560,736 B）：在 v65 基础上仅改 UV（MaidOutfit 胸口 504 v → Navy、抽带 204 v → Gold、白围裙保留），材质 8 / 83,531 tri / 188 joints / 570 morph / 36 springs / batches=15 / 15 帧 glerror=0 全部与 v65 一致。
- 像素与日志：cook+引擎 exit 0、GLERR after=0；目视检查见 `v66_engine_full.png`、`v66_chest_crop.png`。
