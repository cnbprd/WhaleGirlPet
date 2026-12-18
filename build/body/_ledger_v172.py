# -*- coding: utf-8 -*-
import io
p = r"F:\WhaleGirlPet\docs\b1-v22-audit-20261216\README.md"
sec = r"""## 186. v172 skin — 给 7 个后加网格节点补 `"skin": 0`（白袜终于跟着腿动）（2026-12-18）

**问题（本轮排查发现）.** v171 四视图/腿部特写里，腿一直是「肉色大腿 + 白色小腿 + 脚踝一圈黑带」，v170/v171 两轮都当成鞋/袜造型问题在修鞋壳。本轮用调试帧定位：把 mesh12（白袜）UV 整片改蓝、皮肤材质改绿分别抓 legs 机位（420×620，相机 `0,0.55,1.25,0,0.45,0.02`）——
- `v171dbg_legs.png`（袜=蓝）：蓝只盖住每条腿 silhouettes 的左侧约 56%（左腿 96–147px / 腿总宽 96–181px），右侧 148–188px 是绿的皮肤（`v171dbg_legs2.png`）；
- `v171dbg_legs3.png`（删掉皮肤腿 comp5/c7 的三角）：蓝袜单独渲染轮廓 96–181px（≈85mm），**与静止姿态几何完全吻合**；静止姿态下逐站核对袜环比腿截面外扩 4.0–5.5mm（convex hull 有符号距，全 48 列在外）→ 几何没问题，是**渲染时袜没跟腿一起动**；
- 查 vrm JSON：`node203 Stockings (mesh12)` 的 `"skin"` 字段缺失（`skin=None`）；再扫全模，**7 个后加节点全部缺 skin**：`node198 Headdress(7) / node199 Ahoge(8) / node200 LongHair(14) / node201 CollarBow(10) / node202 WhaleBadge(11) / node203 Stockings(12) / node204 ApronFrill(13)`，但它们的 mesh 都带完整 `JOINTS_0`(u8)/`WEIGHTS_0`(f32)（权重和均为 1，关节索引 ≤135）；引擎 `src/model.cpp:5239/6145` 判 `skinned = (node.skin >= 0 && node.skin < m.skins.size())` → 这 7 个网格按**静止姿态**直接画、不吃 palette，idle 里腿一摆就错位：白袜直柱停在 rest、腿皮往 +x 穿出、脚上黑色原袜（comp10..13，贴图区 u0.506–0.761/v0.218–0.415 为黑色）也露出来。
- 这同时解释了 v170 遗留的「−x 侧外部几何被内部几何盖住」疑团：v170 实验里袜（无 skin、rest 姿态）与鞋壳（mesh6，有 skin、跟骨骼）本来就在两套坐标系里，不是引擎单侧遮挡 bug。

**本版改动（`build/body/_patch_v172_skin.py`，只改 JSON，顶点/索引/权重零改动）.** 对每个引用 mesh 且 mesh 含 `JOINTS_0` 的节点，若 `skin` 缺失则补 `"skin": 0`；写后自检剩余未蒙皮网格节点 = 空。15 mesh / 31 prim / 8 材质 / 188 joints / 570 morph / 36 springs、114668 tri 全部不变。

**验收.** lint `meshes=15 prims=31 tris=114668 joints=188 morphs=95 | OK`；cook `114668 triangles, 188 joints, 570 morph targets`（侧车 25 个 .texN.msz 齐）。抓帧：四机位 0/35/90/180（`v172_four_views.png`）、legs/legSide（`v172_legs.png`）、鞋特写 sh0/sh35/sh90/sh270、walk_35（`v172_walk_35.png`）、对比 `v172_vs_v171.png`。观感：双腿整条纯白长袜（v171 的肉色大腿 + 脚踝黑带消失），walk_35 里袜随腿摆动无错位，头饰/长发/领结/鲸鱼徽/围裙荷叶边随骨骼动。差分 vs v171：0° 12810px、35° 13599px、90° 7136px、180° 10668px、walk_35 10628px（rows 12–549 / cols 104–311）。UDP 48089：happy / surprised / sad / neutral 全收（`v172_udp.log`）。性能：idle 40.98/33.29/34.97 fps、walk 31.67/47.60 fps，p50 2.41–3.19ms、p95 6.75–9.13ms、rss 173.7–194.6MB（实测主机负载仍高，数字只作参考）。

**遗留.** ① ApronFrill 目前只绑 `J_Bip_C_Hips`（整片刚性跟胯，走路不飘）——可考虑绑裙/弹簧骨；② 鞋面玛丽珍横带、鞋底分层（v171 遗留）；③ 后跟中心暗点；④ 手部仍为简化尖锥（walk/挥手时最出戏）；⑤ 尾/裙穿模定量；⑥ 发布侧收尾。

**入库.** 27 文件（vrm/wgm + tex0..24.msz），manifest 2708 → 2735，asset_guard 扫描 2733 文件 OK；vrm 31,826,096 B SHA256 `8CC1FE185AE5B43793B58638B7AF8DAC3A85DC31A13C25F7470A42A3CC0045D2`，wgm 3,660,759 B SHA256 `674B91F8DAA54D7B5783E4107BB9A3FEABCC5D090D78A871889EB8D8320DEDD3`。
"""
s = io.open(p, encoding="utf-8").read()
if "## 186. v172" not in s:
    s = s.rstrip("\n") + "\n\n" + sec
    io.open(p, "w", encoding="utf-8", newline="\n").write(s)
    print("appended, lines", s.count("\n")+1)
else:
    print("already present")