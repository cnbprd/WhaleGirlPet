import io
p = r"F:\WhaleGirlPet\docs\b1-v22-audit-20261216\README.md"
sec = r"""## 229. v215 fingerrig — 手指骨架重定位 + 四指指管分段权重（静止差分 0 px；引擎 IK 实收屈指 21.51 mm）（2026-12-19）

**起点.** 台账 228 遗留 ③「手指为刚体」的对位摸底：4 根指管（每侧 71v）对应 Little/Ring/Middle/Index，但旧指骨骨 1 在 x≈0.604–0.610、骨 3 到 0.654–0.669，整体在指管末端（0.588–0.600）之外 4–70 mm。本轮按 v214 的三步方案先做 ①②（骨架重定位 + 分段权重）。

**改动（`build/body/_patch_v215_fingerrig.py`，读 v205）.**
- **24 根指骨重定位**（L slots 52–54 Index / 55–57 Little / 58–60 Middle / 61–63 Ring；R slots 71–73/74–76/77–79/80–82）：每根 3 节骨沿指管长度 t=0（管根 x±0.538）/ 0.18 / 0.595（对齐指管 4 个主环位），y/z 对齐管中轴（y 1.3924；z 按管 L −0.0482 / R −0.0323 / M −0.0173 / I −0.0014）。节点局部 translation 用父世界矩阵逆求；24 个 IBM 重算。拇指 6 根（Thumb1–3 ×2）不动、仍零权重（无拇指管，仅 61v 凸起）。
- **IBM 残差修正（排错）.** 首版令 `IBM=inv(W_new)`，引擎静止时 16 机位手区差 115–168 px（合计 537）。原因是 VRoid 原 IBM 并非 inv(世界矩阵)：v205 全手部关节静止蒙皮矩阵 `W_old·IBM_old = 单位阵 + (0,−0.001443,0)`（1.443 mm y 向残差）。改为 `IBM_new = inv(W_new)·M_res`，M_res = v205 原 `J_Bip_L_Hand` 的 `W_old·IBM_old` → 静止蒙皮矩阵与基线完全一致，diff>30 全部归零。
- **权重**：8 根指管共 568v 由 100% Hand 改为按 t=(|x|−x_root)/L 的 smoothstep 三段：骨1 / 骨2 / 骨3，过渡半宽 H0=0.09、H1=0.2075；管根环纯骨 1，t≈0.18 环约 0.20/0.80 骨1:2，t≈0.595 环约 0.5:0.5 骨2:3，远端纯骨 3。权重和 0.99999987–1.00000012。不碰顶点/面数/UV/材质/节点数/骨骼数(188)/spring 36/morph 570。

**验收（来源：lint / cook / 抓帧脚本 / finger_probe / whale3d --summary）.**
- lint `meshes=15 prims=31 tris=119661 joints=188 morphs=95 | OK`；cook `119661 triangles, 188 joints, 570 morph targets`，`Springs mapped: 36/36 chains (noRoot=0,noSelf=0)`、31 prim/30 batches。
- **16 机位差分 vs v205（win-shell-0101，同相机串）**：diff>30 px **全 0（TOTAL 0）**；任意通道微差 1991 px、最大 RGB 绝对差 3/765（浮点舍入）。四视图 `v215_four_views.png`。
- **引擎 IK 实收（`build/body/finger_probe.cpp` → `v215_finger_ik_report.txt`）**：settle 60 帧后 `setTwoBoneIK("fingerL","J_Bip_L_Index1","J_Bip_L_Index2","J_Bip_L_Index3", target=Index1+(0,−0.026,+0.012), 1.0)` 返回 1；8 帧后 Index1 0.00 mm、Index2 3.46 mm、Index3 **21.51 mm**，TIP err 0.00 mm。对照 v205 同 IK：Index2 20.63 / Index3 36.77 mm（旧骨链更长）但手几何 100% Hand 无可见变化。
- **近景抓帧（`build/body/finger_shot.cpp`，Toon 默认 + outline，glerr=0）**：`v215_fingershot_cmp.png`（左 before / 右 IK）食指明显屈曲下压、近节 3 指保持伸直，指管随指骨连续、无撕裂/穿洞；差分 7329 px。说明：当前只弯了 Index 一根（探针只对 Index1–3 装链），四指全弯可同法加 3 条链。
- UDP 48123 happy / surprised / sad / neutral 全收（日志 `v215_udp.log`，4 张抓帧）；性能 `v215_perf_{idle1..3,walk1..2}.json`：Load 66/56/65/57/59%，idle 67.08/71.23/62.97 fps，walk 66.21/60.89 fps，p50 1.14–1.95 ms，p95 2.53–4.40 ms，p99 3.38–7.33 ms，hitch 1，rss 194.6–198.7 MB（本轮机器负载较低，不能直接与 v205 比帧率）。

**入库.** 27 文件，manifest 3626 → 3653；vrm 12,814,088 B SHA256 `BBB60075B2313C4042CACB959A2EBEADA0A454A1E5A1BFE056A26D56656F47B9`；wgm 3,763,840 B SHA256 `C8828F80F6143299282EFB3A0B13CBAA623EF952880155C1DCCD4DE0BE0F236A`。

**遗留.** ③ 资产侧已闭环（骨架+权重+IK 可驱动）；剩余运行侧：产品壳/动画 Clip 尚未调用手指 IK 或内置指骨姿态（idle/walk 仍全程直指），要不要接「天然手指微卷 / 挥手张指」等手势待拍板；拇指无指管、未绑（纯造型简化）。⑧ 手部 UV 恒定色（同皮肤带，色差 <0.015）；⑭ 鞋尖小舌（用户已回「就行」）；⑤ 生产包/pre-release 上传、⑥ 两问（默认 Toon？outlinePixels？）、㉙ 破 36 springs/188 joints 硬约束仍等用户拍板；㉒㉔㉕㉘ 已闭环不动。
"""
s = io.open(p, encoding="utf-8").read()
if "## 229. v215" not in s:
    s = s.rstrip("\n") + "\n\n" + sec
    io.open(p, "w", encoding="utf-8", newline="\n").write(s)
    print("appended, lines", s.count("\n")+1)
else:
    print("already present")