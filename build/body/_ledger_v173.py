# -*- coding: utf-8 -*-
import io
p = r"F:\WhaleGirlPet\docs\b1-v22-audit-20261216\README.md"
sec = r"""## 187. v173 frill — ApronFrill 权重从 Hips 单一刚性改绑裙骨链（走/停裙摆都活了）（2026-12-18）

**起点.** v172 的 7 个补蒙皮节点里，`ApronFrill (mesh13, 1152v)` 全部顶点只绑 `J_Bip_C_Hips`（权重 1）→ 整片白色荷叶边裙摆刚性地跟胯；而片上方的白色锯齿褶边 (mesh6 p3, 480v) 和深色裙身 (mesh6 p0) 早已绑 `J_Sec_{L,R}_Skirt{Front,Side,Back}_01 / _end_01 / _end_01_end` 三级裙骨，走路时上面在摆、下面白裙摆不动，裙摆最外圈是"死"的。骨架里另有 CoatSkirt 系列 (145–184) 但全模无权重引用，是死骨。

**本版改动（`build/body/_patch_v173_frill.py`，只改 mesh13 的 JOINTS_0 / WEIGHTS_0，就地覆写）.** 
1. 参考点云：mesh6 p0 / p3 里「裙骨网格权重合计 > 0.3」的顶点（957 + 480 中取子集），带各自完整 4 通道关节/权重；
2. 对 mesh13 每个顶点 `cKDTree.query(k=4)` 取最近 4 个参考点，按 `1/(d+1e-4)` 反距离加权、合并同一关节、取前 4 大、归一化写回（kNN 距离 max 70.4mm、mean 32.0mm）；
3. 结果权重（sum over verts，合计 1152）：`J_Bip_C_Hips` 297.7（25.8%）、`SkirtFront` 三级 = 99.7 + 255.4 + 364.9 = 720.0（62.5%）、`SkirtSide` 三级 134.3（11.7%）、`SkirtBack` 0 —— 该荷叶边只占前半圈（z 0.056..0.363），天然不涉及后裙骨。
4. 拓扑 / 面数 / UV 不变：114668 tri，15 mesh / 31 prim / 8 材质 / 188 joints / 570 morph / 36 springs。

**验收.** lint `meshes=15 prims=31 tris=114668 joints=188 morphs=95 | OK`；cook `114668 triangles, 188 joints, 570 morph targets`。抓帧：四机位 0/35/90/180（`v173_four_views.png`）、walk_35（`v173_walk_35.png`）、legs/legSide、裙摆特写 6 格 `v173_skirt_sheet.png`（上排 v172 idle | v173 idle | v173 walk1.0s；下排 v172 walk1.0s | v173 walk0.6s | v173 walk1.4s；相机 `0.25,0.78,1.05,0,0.72,0.05`）。差分 vs v172：0° 952px、35° 958px、90° 920px、180° 267px、walk_35 930px，全落 rows 337–391 / cols 101–312（裙摆带）；特写机位 idle 5045px、walk1.0 5193px。观感：idle 与 v172 基本一致；walk 1.0s 处右侧裙摆随迈步侧抬起 2–3cm，与上方褶边同向摆、无脱节空缝。UDP 48090：happy / surprised / sad / neutral 全收（`v173_udp.log`）。性能：idle 65.91/47.91/43.42 fps、walk 41.74/49.86 fps，p50 1.10–2.74ms、p95 2.16–9.17ms、rss 194.2–198.2MB。

**遗留.** ① 白色围裙面板 (mesh6 p1, 下缘 y0.773) 仍只绑 Hips/Spine/Chest，与已摆动的裙摆之间在 walk 幅度大时可能轻度错层（本轮未动 p1）；② 鞋面玛丽珍横带、鞋底分层；③ 后跟中心暗点；④ 手部仍为简化尖锥；⑤ 尾/裙穿模定量；⑥ 发布侧收尾。

**入库.** 27 文件（vrm/wgm + tex0..24.msz），manifest 2735 → 2762，asset_guard 扫描 2760 文件 OK；vrm 31,826,096 B SHA256 `F52B4ACB62343C0EB8F4E1B5C240923D14980F1388478E38D9309C992E577BF2`，wgm 3,660,784 B SHA256 `77F8D695D2ADB85232977C1F87084C1C586DD74A33E053D667F92079FF96B2B9`。
"""
s = io.open(p, encoding="utf-8").read()
if "## 187. v173" not in s:
    s = s.rstrip("\n") + "\n\n" + sec
    io.open(p, "w", encoding="utf-8", newline="\n").write(s)
    print("appended, lines", s.count("\n")+1)
else:
    print("already present")