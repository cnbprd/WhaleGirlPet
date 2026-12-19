import io
p = r"F:\WhaleGirlPet\docs\b1-v22-audit-20261216\README.md"
sec = r"""## 223. 诊断 v209 — 未挂碰撞体的弹簧链 × 28 碰撞球净空体检（只读 v205，不改资产、不动 manifest）（2026-12-19）

**目的.** 台账 219 遗留 ⑱肩荷叶 / ㉕袖腹链 / ㉘飘带链「未挂 collider」以及 ㉔ 的决策缺量化依据。脚本 `build/body/_check_v209_collider.py`，报告 `build/route_b/v209_collider_clearance_report.txt`。

**做法.** 读 v205 VRMC_springBone（28 碰撞球 12 组、36 springs）：对未挂 colliderGroups 的每条 spring 计算各关节节点世界坐标到 28 球心的距离减半径（净空，负=关节落在球内）。

**实测（净空 mm，列最小项）**
- 0/1 Bust（stiff .83/drag .20）：Bust1 **−14.8 mm**（在 UpperChest r0.095 球内）；Bust2 +40.8；end +110.0 → 挂碰撞会把胸口链整体顶出，**不挂**。
- 2/5 ShoulderRuffle（.60/.30）：关节 1 +16.8；关节 2 仅 **+1.7 mm**（贴 LeftArm/RightArm r0.048 球面）；关节 3 +16.8 → 挂碰撞即处于接触临界，会推褶并可能抖动，**不挂**。
- 3/6 BowTail（.22/.20）：+104.6 / +133.4 / +153.1（对 Spine/UpperLeg）→ 远离全部球，挂附无接触、零收益。
- 4/7 BowLoop（.40/.25）：+96.0 / +102.7 / +113.7 / +128.2 → 同上。
- 8/11 CuffFrill（.45/.25）：+51.0 / +69.4 / +39.2 → 远离。
- 9/12 CollarRibbon（.55/.30）：+65.4 / +67.0 / +88.5（对 UpperChest）→ 远离，挂附无接触点、零收益。
- 10/13 Sleeve（.50/.25）：+61.1 / +113.6 / +163.5 / +200.4（对 ForeArm）→ 远离，挂附无接触点、零收益。
- 已挂组：Skirt 14–19 → [10,11]（UpperLeg 球）；Hair 20–34 → [0..9]；Tail 35 → [0,10,11]（Spine+UpperLeg），维持。

**结论.** 未挂碰撞体的 7 类链里，只有 Bust（−14.8 mm）与 ShoulderRuffle（+1.7 mm）与碰撞球有接触关系、挂上必被顶开；其余 BowTail/BowLoop/CuffFrill/CollarRibbon/Sleeve 净空均 ≥39 mm、多数 ≥61 mm，挂碰撞体在当前姿态下没有任何接触点（零收益只剩开销）。**维持现状全部不挂是最优**；⑱㉕㉘ 的「不挂碰撞体」由 v204 的推断升级为逐关节净空实测结论。㉔ BowTail 强加速摆幅仍未实测。

**遗留.** ③⑤⑥⑧⑭⑱㉒㉔㉕㉘㉙，其中 ⑱㉕㉘ 本轮闭环；⑥两问、㉙硬约束放行仍等用户拍板。
"""
s = io.open(p, encoding="utf-8").read()
if "## 223. 诊断 v209" not in s:
    s = s.rstrip("\n") + "\n\n" + sec
    io.open(p, "w", encoding="utf-8", newline="\n").write(s)
    print("appended, lines", s.count("\n")+1)
else:
    print("already present")