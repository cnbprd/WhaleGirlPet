# 胸衣 v15 / v15b 生产记录（v15b 为最终生产）

日期：2026-12-02（v15b 生产替换与浸泡重启）

## 目标

修正旧胸衣“离身平板、视觉只有 A”的问题，保持角色档案 88/62/89 的“纤细但有胸廓”，不做 D。只改胸衣与围裙，不动身体、面部、头发和 53 个面部形态键。

## v15 相对 v10 的改动

- 甜心领口：`NECK_DIP=0.065`，`front_dip = 0.25 + 0.75*cos^6`，中央窄凹、胸上方保持高边。
- 圆杯：`BUST_PAD=0.044`，`LOBE_SX=0.042`，`LOBE_SZ=0.066`，`Z_APEX=1.195`，`BRIDGE_PAD=-0.008`。
- 网格：`NTH, NR = 240, 44`，10,800 顶点 / 10,560 四边面。
- 围裙：z=1.008 收腰，`x *= 0.86`，前移 5 mm；下摆按 z 渐变外扩 3%，消除与衬裙的 126 对相交面（降到 10 对，最小间隙 2.78 mm）。
- 围裙法线：按径向朝外统一翻转 315 个面，替代 `recalc_face_normals`。
- 材质：`BodiceBlack`，Base Color (0.008,0.010,0.016)，Roughness 0.68，Sheen 0.06；双面。
- 无 Solidify、无 Smooth 修改器；单层布 + 6 mm 内折贴边。

## v15b 相对 v15 的唯一改动

- 围裙下摆外扩从 **3% 提到 4%**，前移从 2 mm 提到 3 mm；胸衣、领口、杯量、材质、骨架都不动。
- 结果：围裙与衬裙 `overlap_pairs` 从 **10 对降到 0**，`close<3mm` 从 8 个降到 **0**，最小间隙从 **2.78 mm 提到 5.4 mm**。
- 网格与 WGM 指标与 v15 相同：67,928 tris / 65 joints / 114 morphs / 4 弹簧；WGM 7,548,477 B。

## 资产

- 场景：`build/route_b_rebuild/whale_girl_bodice_v15.blend`
- GLB：`build/route_b_rebuild/whale_girl_v15.glb` 3,459,920 B
- 基础 VRM：`build/route_b_rebuild/whale_girl_v15.vrm` 3,461,656 B
- 裙骨 VRM：`build/route_b_rebuild/whale_girl_v15_skirt.vrm` 3,466,516 B
- WGM：`build/route_b_rebuild/whale_girl_v15_skirt.wgm` 7,548,477 B

VRM 结构：85 nodes、19 meshes、1 skin、65 joints、22 human bones、4 springs（hairBack/pigL/pigR/skirt）；弹簧 `joints` 为 VRM 1.0 整数索引。WGM：67,928 triangles、65 joints、114 morph targets，cook 日志 `Springs mapped: 4/4`。

## 实测

- Blender 静态正面/3/4/侧面：`v15_torso_front/34/side.png`；正面甜心领口可读，3/4 与侧面为 B/C，侧面不是 A 平板。
- 5°/5°/3° 前弯：`v15_pose_fwd_front/34/side.png`；正面无皮肤穿出，3/4 上缘在胸上方有轻微切口，属于低领甜心的暴露范围，未出现大面积穿模。
- 引擎：`build/3d-installer-payload/v15-visual/v15_engine_crop.png`；双面材质正常，甜心领口与胸杯可见，围裙仅余少量灰色小虚线（10 对残余相交）。
- 测试 payload：`build/3d-installer-payload/v15-payload`；`verify_package_content.py` `ok=True errors=0 files=3`；启动日志 `Content manifest: verified package hashes`、`67928 triangles, 65 joints, 114 morph targets`、`Springs mapped: 4/4`、27–28 FPS。
- 安装/升级回归：旧 `3.3.0-observe` 静默安装到 `build/install-v15`，再用 `dist/3d/WhaleGirlPet-Setup-3.3.1-v15-test.exe` 覆盖升级；`content.json` 模型哈希变为 `08C80866...`，WGM 7,548,477 B；启动日志同样通过。
- 测试安装器：`dist/3d/WhaleGirlPet-Setup-3.3.1-v15-test.exe` 7,317,617 B，AppId `WhaleGirlPet3D-Test-Observe`，仅测试用。

## 生产落地（v15b）

- 生产源资产已替换为 v15b：`3d/assets/models/whale_girl.vrm` 3,466,516 B（SHA256 `16EBFC7FED5511E32EE784D9D557E384ACC80A09432760EBB256FEA737FCC8B6`）；`whale_girl.wgm` 7,548,477 B（SHA256 `61BAD078218054EA042468666152F615B4CB1EAA214D1C14B87F70BCE37DB5DE`）。
- v15 资产备份：`3d/assets/models/backup_pre_v15b_2026-12-02/`（v15 VRM 3,466,516 B、v15 WGM 7,548,477 B）；更早旧资产备份在 `backup_pre_v15_2026-12-02/`。
- 干净生产 payload：`build/3d-installer-payload/3.3.1-v15b-production`；`verify_package_content.py` 返回 `ok=True errors=0 files=3`。
- 生产 payload 启动测试：`build/prod-launch-test-v15b`；日志 `Content manifest: verified package hashes`、67,928 triangles / 65 joints / 114 morphs、`Springs mapped: 4/4`、27–28 FPS。
- 生产安装器：`dist/3d/WhaleGirlPet-Setup-3.3.1.exe` 7,316,611 B，SHA256 `5A9778CD6A6A8E46A64CCCD32823A97C5B70161E218955625F442009EE4D89C8`，AppId `WhaleGirlPet3D`。
- 测试升级：`dist/3d/WhaleGirlPet-Setup-3.3.1-v15b-test.exe` 7,316,620 B，用测试 AppId 覆盖 `build/install-v15`；`content.json` 模型哈希变为 `16EBFC7F...`，WGM 7,548,477 B，退出码 0。未启动测试安装目录，避免与 24 h 浸泡的单实例锁冲突。
- 24 h 浸泡：已重启，tag `soak_24h_v15b_prod`，PID 35604，开始时间 2026-12-02 23:38:40 +0800，预计完成 2026-12-03 23:38:40；状态文件 `3d/longrun_soak_24h_v15b_prod.json`，心跳 `3d/longrun_soak_24h_v15b_prod.beat`，引擎日志 `3d/longrun_soak_24h_v15b_prod.log`。
- 浸泡启动 30 s 心跳：RSS 97.6 MB、CPU 46.2%、约 28 FPS；尚未完成 24 h。
- v15 浸泡在 870 s 时被主动停止，仅作历史；v15 的安装器/生产 payload 已被 v15b 取代。

## 回滚

把 `3d/assets/models/backup_pre_v15b_2026-12-02/whale_girl.vrm` 和 `whale_girl.wgm` 复制回 `3d/assets/models/` 即可回到 v15；再往前回滚用 `backup_pre_v15_2026-12-02/`。生产安装器用旧包 `dist/3d/WhaleGirlPet-Setup-3.3.0-observe.exe` 或更早正式包覆盖。

## 未完成 / 风险

- 24 h 浸泡已启动但未完成；v15 的 870 s 记录不能当作长稳证据，v15b 需要自己的 final check。
- 甜心领口在胸峰处仍有轻微多边形台阶；这是 v15 保留的已知项，v15b 没有改胸衣。
- 围裙 v15b 已做到 0 对相交、5.4 mm 最小间隙，引擎里应不再有 z-fighting 灰斑；仍需 v15b 引擎目检确认。
- 胸量是主观项：引擎正面因黑色材质仍偏保守，3/4/侧面为 B/C；若用户要更明显，可把 `BUST_PAD` 提到 0.046–0.048 再走同一管线。
- `assets/models/whale_girl.glb` 仍是旧 350,332 B 占位，运行时用 WGM/VRM，不读它；如需资产目录完全一致，可后续单独替换并验证引用。
