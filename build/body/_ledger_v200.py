import io
p = r"F:\WhaleGirlPet\docs\b1-v22-audit-20261216\README.md"
sec = r"""## 214. v200 ruffspring — 肩荷叶边接回 SpringBone（复用 2 条零权重死链，36 springs/188 joints 不变，差分 1264 px）（2026-12-19）

**起点.** 台账 213 遗留⑬「肩荷叶边无 SpringBone（随 joint 3 UpperChest 刚性）」。此前因怕破 36 springs 约束未动。

**实测（v199）.** 逐链统计 36 条 spring 的蒙皮权重：spring 2–13（12 条 CoatSkirt 链，node id 128..183）权重和全 0（空转死链，占 slots 145–184），父节点挂在 LowerLeg(148/181) 下；肩白荷叶边 = m6 p0 comp 9030(L)/9056(R) 各 208v（uv u0.2188 白，L bbox x0.060..0.171 y1.382..1.458 z−0.075..0.105），原 100% 权重在 joint 3 UpperChest。

**改动（`build/body/_patch_v200_ruffspring.py`，读 v199）.** 不增删 spring/joint，复用 2 条死链：
- spring 2 `[128,127,126]` → 左肩，spring 5 `[161,160,159]` → 右肩；根节点 128/161 从 LowerLeg(148/181) 摘除改挂 UpperChest(114)，节点改名 `J_Sec_L/R_ShoulderRuffle_01/02/03`，局部旋转归零、scale 1；链世界点 L (0.072,1.446,0.015)→(0.113,1.438,0.015)→(0.165,1.412,0.015)，R 镜像 x（按 R114 世界旋转反算局部平移）。
- 同步重写这 6 个关节（skin slots 145–147 / 165–167）的 `inverseBindMatrices = inv(W_new)`（glTF 列主序）。
- m6 p0 416 顶点 JOINTS_0/WEIGHTS_0 由 (slot3, 1.0) 改为按 `s=clamp((|x|−0.060)/0.111)` 分段：UpperChest→根(0.42)→中(0.72)→梢(1.0)，内缘 s<0 仍 100% UpperChest。
- spring 2/5：name `ShoulderRuffle`、stiffness 0.6 / dragForce 0.3 / gravityPower 0.0，center 184 与无 colliderGroups 不变。
- 数量：15 mesh / 31 prim / 119661 tris / 188 joints / 95 morph / 36 springs / 551 acc / 398 bv 全不变，BIN 12,628,320 B 不变；vrm 12,818,384 → **12,817,708 B**（−676）；wgm 3,764,160 → **3,764,221 B**（+61）。

**排错.** 首版只改节点父子/位移/权重，漏改 `inverseBindMatrices` → 引擎 skinning 用旧 bind 矩阵把两肩白荷叶甩成两条垂到脚踝的白色长带（16 机位差分 66658 px，legSide 22430）；补 `IBM = inv(W_new)` 后收敛为 1264 px，只在肩区。

**验收.** lint `meshes=15 prims=31 tris=119661 joints=188 morphs=95 | OK`；cook `119661 triangles, 188 joints, 570 morph targets`，`Springs mapped: 36/36 chains (noRoot=0, noSelf=0)`、3 spheres、31 prim/30 batches。`v200_*.png` 16 机位 + `v200_four_views.png`；差分 vs v199：0 272（x154–258 y135–160）/ 35 397（x148–259 y132–164）/ 90 245（x174–229 y131–164）/ walk_35 350（x151–262 y138–168），合计 **1264 px**，其余 12 机位 0，变化全在肩白荷叶。观感：`dbg_ruffspring_cmp0.png` / `dbg_ruffspring_cmp35.png`（左 v199 / 右 v200）外缘略微垂顺有褶；`dbg_ruffspring_cmpwalk.png` walk 帧右侧白片滞后下垂，无撕裂/穿插。UDP 48117 happy / surprised / sad / neutral 全收（`v200_udp.log`）。性能（LoadPercentage 100/100/100/97/96%，环境满载读数偏低）：idle 35.84 / 41.51 / 26.43 fps，walk 46.84 / 54.18 fps，p50 1.80–3.49 ms，p95 3.89–9.77 ms，p99 6.82–40.87 ms，hitch 1，rss 173.8–194.7 MB。

**入库.** 27 文件（vrm/wgm + tex0..24.msz），manifest 3464 → 3491；vrm SHA256 `CFF0B3577383738BC44BDCC32F114CDB975E4169B160EA852F4B6237A7A8F145`，wgm SHA256 `444CCEEC055DAA206E5131DC06A03C42472358B7D3730D3D4313352344C19753`。

**遗留.** ③ 手指为刚体；④ 尾/裙动态穿模定量；⑤ 发布侧收尾（未签名包 SHA256 说明、B 类署名素材不入公开仓）；⑥ Toon 发布风格是否加描边待用户拍板；⑧ 手部 UV 恒定色；⑭ 鞋尖端帽小舌（用户已回「就行」）；⑬ 已由 v200 闭环（遗留项取消：肩荷叶边现有 3 节 spring 链）。新增：⑰ 复用后仍剩 10 条零权重 CoatSkirt 死链（spring 3,4,6,7,8,9,10,11,12,13，slots 其余）可留给后续刚性附件挂物理；⑱ 肩荷叶 spring 未挂 colliderGroups（避免与手臂 sphere 碰撞抖动），wave/举手时手臂与荷叶无碰撞约束，需观感复核。
"""
s = io.open(p, encoding="utf-8").read()
if "## 214. v200" not in s:
    s = s.rstrip("\n") + "\n\n" + sec
    io.open(p, "w", encoding="utf-8", newline="\n").write(s)
    print("appended, lines", s.count("\n")+1)
else:
    print("already present")