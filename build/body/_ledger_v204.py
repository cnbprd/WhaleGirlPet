import io
p = r"F:\WhaleGirlPet\docs\b1-v22-audit-20261216\README.md"
sec = r"""## 218. v204 sleevespring — 钟形袖腹接 SpringBone（剩余死链 4→2，差分 2302 px）（2026-12-19）

**起点.** 台账 216 遗留㉑「剩 4 条零权重死链（spring 9/10/12/13，CoatSkirtFront_02 与 Side_02 L/R）可留给后续刚性附件挂物理」；另 v187 遗留③「钟形袖腹纯藏青、整片刚性跟臂」。

**先用全身体检相机复核 v203**（`v204_probe_sheet.png` 12 机位：hd0/hd35/hat/chest/bibside/bow/bow35/hem/tailroot/tailfin/shoes/earL；`v204_probe_sleeve.png` 3 机位袖腹）。脸/刘海/胸兜/腰带/裙摆金边+蝴蝶结/背结/尾鳍/鞋面均干净；手部 8× 放大可见 4 指细管在 420px 低分辨率下呈条纹（真实几何为 10 边×4 环+端帽，法线为光滑几何法线，非缺陷）；袖腹为深藏青大垂片，主要被卷发遮挡。

**改动（`build/body/_patch_v204_sleevespring.py`，读 v203）.**
- 对象：m6 p0 钟形袖腹 comp 519+1339（左 185v）/ 2905+3673（右 184v），bbox x±0.064..0.474 / y1.247..1.360 / z−0.039..0.134（与 v187 实测「袖腹垂在 y1.25..1.36 / z 到 0.137」一致），原绑 Left/RightArm(49/68)+ForeArm(50/69) 混合。
- 复用 spring 10 `[145,144,143,142]` 左、spring 13 `[178,177,176,175]` 右；根节点从 LowerLeg(148/181) 改挂 **LeftArm(93) / RightArm(112)**，改名 `J_Sec_L/R_Sleeve_01..04`，局部旋转归零；链世界点 (±0.385,1.360,0.035)→(±0.405,1.322,0.070)→(±0.428,1.286,0.098)→(±0.446,1.254,0.112)；8 关节 IBM 同步 `inv(W_new).T`。
- 权重：`u=clamp((|x|−0.30)/0.16)`、`v=clamp((1.355−y)/0.105)`、`s=sqrt(u·v)`；原臂权重 ×(1−s) 保留，s 按 [0,1/3,2/3,1] 线性分给 4 节链；左改 113v、右改 112v，最多 4 影响（原 2 影响+链 2 影响）。近躯干侧袖根（x<0.30 或 y>1.355）不动。
- spring name `Sleeve`，stiffness 0.5 / dragForce 0.25 / gravityPower 0。不碰顶点/面数/UV/材质/骨骼数(188)/spring 数(36)。

**验收.** lint `meshes=15 prims=31 tris=119661 joints=188 morphs=95 | OK`；cook `119661 triangles, 188 joints, 570 morph targets`，`Springs mapped: 36/36 chains (noRoot=0,noSelf=0)`、31 prim/30 batches。`v204_*.png` 16 机位 + `v204_four_views.png`；差分 vs v203：0 492（x135–282 y213–269）/ 35 719（x129–271 y213–269）/ 90 462 / 180 106 / walk_35 523（x104–296 y215–265），合计 **2302 px**，其余 11 机位 0，全部落在双袖袖腹带内。观感：`dbg_v204_cmp.png`（上 v203 / 下 v204，0/35/90/walk_35 裁切 2×）袖腹下缘轮廓略变、无撕裂无甩飞。UDP 48121 四情绪全收（`v204_udp.log`，本轮 sad 行 face=blink、其余同历版）。性能（LoadPercentage 80/87/76/85/74%）：idle 46.70 / 39.74 / 57.31 fps，walk 45.81 / 43.34 fps，p50 2.43–3.42 ms，p95 6.04–10.47 ms，p99 8.07–26.23 ms，hitch 1，rss 174.0–194.7 MB —— 宿主机负载明显高于 v203（48–91%），fps 偏低按环境波动记，不作回退依据（v204 只多 225v 权重，几何/批次/材质零增）。

**入库.** 27 文件，manifest 3572 → 3599；vrm SHA256 `82F9FE48073CB4B32E15837290C4B24DC9771FB28C890152199D9B90D05F0D47`，wgm SHA256 `EF05B9D799DA4D02CB1FDA66EF8F9113D5A57BF0C07DC5973DD0911B04C79217`。

**遗留.** ③ 手指为刚体；④ 尾/裙动态穿模定量；⑤ 发布侧收尾；⑥ Toon 描边待拍板；⑧ 手部 UV 恒定色（实测与臂/前臂同一 v0.549–0.629 皮肤带，色差 <0.015）；⑭ 鞋尖小舌（用户已回「就行」）；⑱ 肩荷叶未挂碰撞体（模型仅 idle/walk，无 Wave 可验）；㉒ 袖口 spring 未挂 colliderGroups（实测袖口链中心线位于前臂 collider 半径内 1.5–3.2mm，挂上会把整圈袖口推离手臂 3cm，**确认不挂**）；㉔ 垂带 stiffness 0.22 强加速摆幅未做拖拽实测。新增：㉕ 袖腹链未挂 colliderGroups（与躯干/上臂球体无碰撞约束，idle/walk 下目视无穿）；㉖ 剩余 2 条零权重死链 spring 9 `[141,140,139]` / spring 12 `[174,173,172]`（CoatSkirtFront_02 L/R，各 3 节）；㉗ 手部 420px 下指缝条纹属低分辨率小几何，高分辨率/近景才可见，不单独修。
"""
s = io.open(p, encoding="utf-8").read()
if "## 218. v204" not in s:
    s = s.rstrip("\n") + "\n\n" + sec
    io.open(p, "w", encoding="utf-8", newline="\n").write(s)
    print("appended, lines", s.count("\n")+1)
else:
    print("already present")