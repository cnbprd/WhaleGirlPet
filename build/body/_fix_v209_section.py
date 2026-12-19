import io
p = r"F:\WhaleGirlPet\docs\b1-v22-audit-20261216\README.md"
s = io.open(p, encoding="utf-8").read()
i = s.index("## 223. 诊断 v209")
j = s.index("## 224.", i) if "## 224." in s[i:] else len(s)
new = r"""## 223. 诊断 v209 — 未挂碰撞体的弹簧链 × 28 碰撞球净空体检（只读 v205，不改资产、不动 manifest）（2026-12-19；2026-12-19 勘误修正）

**目的.** 台账 219 遗留 ⑱肩荷叶 / ㉕袖腹链 / ㉘飘带链「未挂 collider」以及 ㉔ 的决策缺量化依据。脚本 `build/body/_check_v209_collider.py`，报告 `build/route_b/v209_collider_clearance_report.txt`。

**做法.** 读 v205 VRMC_springBone（28 碰撞球 12 组、36 springs）：对未挂 colliderGroups 的每条 spring 计算各关节节点世界坐标到 28 球心的距离减半径（净空，负=关节落在球内）。**碰撞球心 = 节点世界矩阵 × offset（含骨骼旋转）；首版误把 offset 未旋转直接相加，导致臂/胸碰撞球位置错位，v210 复算发现后已修正脚本并重出报告。**

**实测（修正后，净空 mm，列每条链最小项）**
- 0/1 Bust（stiff .83/drag .20）：Bust1 **−14.1 mm**（在 UpperChest r0.095 球内）；Bust2 +41.3；end +110.4 → 挂碰撞会把胸口链整体顶出，**不挂**。
- 2/5 ShoulderRuffle（.60/.30）：关节 1 +30.2；关节 2 +19.3；关节 3 仅 **+3.4 mm**（贴 LeftArm/RightArm r0.048 球面）→ 挂碰撞即处于接触临界，会推褶并可能抖动，**不挂**。
- 3/6 BowTail（.22/.20）：+104.6 / +133.4 / +130.6（对 Spine/UpperLeg）→ 远离全部球，挂附无接触、零收益。
- 4/7 BowLoop（.40/.25）：+96.0 / +102.7 / +113.7 / +128.2 → 同上。
- 8/11 CuffFrill（.45/.25）：**−12.9 / −5.3 / −21.9**（三段都在 ForeArm r0.029–0.033 球内，与 v204 结论一致）→ **不挂**（挂上整圈会被外推 ~1–2 cm）。
- 9/12 CollarRibbon（.55/.30）：+63.6 / +66.2 / +88.7（对 UpperChest）→ 远离，挂附无接触点、零收益。
- 10/13 Sleeve（.50/.25）：+36.8 / +89.9 / +135.7 / +169.1（对 ForeArm）→ 远离，挂附无接触点、零收益。
- 已挂组：Skirt 14–19 → [10,11]（UpperLeg 球）；Hair 20–34 → [0..9]；Tail 35 → [0,10,11]（Spine+UpperLeg），维持。

**结论.** 未挂碰撞体的 7 类链里：Bust（−14.1 mm）与 CuffFrill（−12.9/−5.3/−21.9 mm）已落在碰撞球内、ShoulderRuffle 关节 3 仅 +3.4 mm 贴面——这三类挂上必被顶开；其余 BowTail/BowLoop/CollarRibbon/Sleeve 净空均 ≥36.8 mm、多数 ≥63 mm，挂碰撞体在当前姿态下没有任何接触点（零收益只剩开销）。**维持现状全部不挂是最优**；⑱㉕㉘ 的「不挂碰撞体」由 v204 的推断升级为逐关节净空实测结论。㉔ BowTail 强加速摆幅仍未实测。

**遗留.** ③⑤⑥⑧⑭⑱㉒㉔㉕㉘㉙，其中 ⑱㉕㉘ 本轮闭环；⑥两问、㉙硬约束放行仍等用户拍板。

"""
io.open(p, "w", encoding="utf-8", newline="\n").write(s[:i] + new + s[j:])
print("section 223 rewritten, lines", io.open(p, encoding="utf-8").read().count("\n")+1)