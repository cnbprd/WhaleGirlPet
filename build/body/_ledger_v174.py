# -*- coding: utf-8 -*-
import io
p = r"F:\WhaleGirlPet\docs\b1-v22-audit-20261216\README.md"
sec = r"""## 188. v174 apron — 白色围裙面板下摆从 Hips 刚性改为向裙骨链渐进混合（2026-12-18）

**起点.** v173 把裙摆最外圈荷叶边 (`ApronFrill`, mesh13) 改绑裙骨链后，walk 时裙摆已随迈步摆动；但正面白色围裙面板（mesh6 p1, 1574v, x −0.172..0.191, y 0.773..1.288, z 0.044..0.289）在 y<1.07 全部 100% `J_Bip_C_Hips`，刚性跟胯 → walk 1.0s 处对比图里金色下摆饰带保持水平，而右侧裙摆/荷叶边已抬起，前后两片错层。

**本版改动（`build/body/_patch_v174_apron.py`，只改 mesh6 p1 的 JOINTS_0 / WEIGHTS_0，就地覆写）.** 
1. 只动 y<Y_TOP=1.00 的顶点（704 / 1574）；腰以上 y≥1.00（含胸兜与 y≥1.07 的 Spine/Chest 段）原样。
2. 梯度 `t = smoothstep(clamp((Y_TOP-y)/(Y_TOP-Y_BOT),0,1))`，Y_BOT=0.800；转移权重用与 v173 相同的参考点云（mesh6 p0/p3 裙骨权重>0.3 顶点，k=4 反距离加权，kNN 距离 max 94mm / mean 50mm），`w = (1-t)·w_orig + t·w_transfer`。
3. 结果（每个 y 带的裙骨权重占比）：y[0.77,0.83) Hips 43.1 + SkirtFront 约 109 → 裙骨约 74%；y[0.83,0.89) Hips 77.5 + 约 86 → 约 47%；y[0.89,0.95) Hips 154.1 + 16 → 约 9%；y≥0.95 不变。权重和 0.9999999–1.0000001。
4. 拓扑 / 面数 / UV 不变：114668 tri，15 mesh / 31 prim / 8 材质 / 188 joints / 570 morph / 36 springs。

**验收.** lint `meshes=15 prims=31 tris=114668 joints=188 morphs=95 | OK`；cook `114668 triangles, 188 joints, 570 morph targets`。抓帧四机位 0/35/90/180（`v174_four_views.png`）、walk_35、legs/legSide、裙摆特写 `v174_skirt_sheet.png`（上排 v173_skirti | v174_skirti | v174_skirtw2；下排 v173_skirtw2 | v174_skirtw1 | v174_skirtw3；相机 `0.25,0.78,1.05,0,0.72,0.05`，walk 取 0.6/1.0/1.4s 三帧）。差分 vs v173：0° 285px rows[299,343] cols[158,271]、35° 284px rows[295,345] cols[132,231]、90° 235px rows[293,343] cols[126,171]、180° 0px、walk_35 284px rows[296,352] cols[131,234]，全部落在围裙下摆带；特写机位 skirtw2 3235px、skirti 3336px。观感：walk 1.0s 处围裙下摆金色饰带随裙摆同向倾斜抬起，与荷叶边不再错层。UDP 48091：happy / surprised / sad / neutral 全收（`v174_udp.log`）。性能：`Win32_Processor.LoadPercentage` 实测 94→100%（Doubao / Tabbit Browser / OpenWrite 等占满主机），数字仅作下限参考：idle 15.37 / 41.59 / 15.11 fps，walk 31.56 / 28.08 fps，p50 2.52–15.79ms，p95 3.37–113ms，hitch 1–12，rss 169.4–173.8MB（另一次重跑 idle 14.67 / 23.19 / 29.91、walk 16.58 / 18.52 更差，与前次噪声一致）。

**遗留.** ① 鞋面玛丽珍横带、鞋底分层；② 后跟中心暗点；③ 手部仍为简化尖锥；④ 尾/裙动态穿模仅有关节幅度有界（9.6cm）+ 目视，无逐三角面碰撞定量；⑤ 发布侧收尾（未签名安装包 SHA256 说明、B 类署名素材不入公开仓）；⑥ 更早遗留：认知链路 `surprised` 白名单、Toon 接壳。

**入库.** 27 文件（vrm/wgm + tex0..24.msz），manifest 2762 → 2789，asset_guard 扫描 2787 文件 OK；vrm 31,826,096 B SHA256 `CA76F9675B9AC0286719F65097E9C16F4BD9A5D13F30F63F25CC75D07136AB69`，wgm 3,660,784 B SHA256 `DC396BBA1FEFCA8CA18948C5C4524431A14049E0CFA4AF773CBFEFABB904A73B`。
"""
s = io.open(p, encoding="utf-8").read()
if "## 188. v174" not in s:
    s = s.rstrip("\n") + "\n\n" + sec
    io.open(p, "w", encoding="utf-8", newline="\n").write(s)
    print("appended, lines", s.count("\n")+1)
else:
    print("already present")