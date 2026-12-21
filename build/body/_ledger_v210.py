import io
p = r"F:\WhaleGirlPet\docs\b1-v22-audit-20261216\README.md"
sec = r"""## 224. 诊断 v210 — 肩荷叶 × 摆臂运动学扫描（附 v209 碰撞球偏移勘误）（只读 v205，不改资产、不动 manifest）（2026-12-19）

**勘误.** v209 首版把碰撞球 offset 未乘骨骼世界旋转直接相加，臂/胸球位置错位；本轮用「节点世界矩阵×offset」重算并重出 `v209_collider_clearance_report.txt`，README 节 223 已同步改写（Bust −14.1 mm、ShoulderRuffle +30.2/+19.3/+3.4 mm、CuffFrill −12.9/−5.3/−21.9 mm、BowTail +104.6/+133.4/+130.6 mm、CollarRibbon +63.6/+66.2/+88.7 mm、Sleeve +36.8/+89.9/+135.7/+169.1 mm）。结论方向不变（全部不挂），但 CuffFrill「在球内」与肩荷叶「关节 3 贴面 +3.4 mm」是修正后才看出的。

**v210 目的.** v209 遗留「ShoulderRuffle 静姿仅 +3.4 mm，摆臂时是否进臂球」。脚本 `build/body/_check_v210_ruffle_arm.py`，报告 `build/route_b/v210_ruffle_arm_sweep_report.txt`。

**做法.** 固定肩荷叶 3 个关节在绑定姿（L 128/127/126、R 161/160/159），把同侧手臂子树碰撞球（LeftArm×3 r.048 + LeftForeArm×4 r.029–.033 + Hand r.029，共 8 球）绕肩关节（L n93 / R n112，世界 (0.109/±,1.394,−0.025)）刚体旋转：下放角 θz 0..80°（步 5°，T-pose→体侧）× 前后摆 θx −45..+45°（步 5°），共 17×19=323 姿态/侧，记录关节到球面最小净空。

**实测（两侧对称）**
- rest（T-pose，仅臂子树 8 球）：关节 01 +34.3 / 02 +19.3 / 03 +3.4 mm。
- 323 姿态全扫：最小净空 **−4.4 mm** @ 下放 10°、前后摆 −45°、关节 J_Sec_L/R_ShoulderRuffle_03 vs LeftArm/RightArm(r0.048) 球 → 仅极端前摆时关节中心进入球内 4.4 mm 量级。
- 抽样（前后摆 0°）：下放 0° 3.4 / 30° 18.8 / 60° 16.7 / 80° 14.7 mm。

**结论.** 肩荷叶链与臂碰撞球在静姿即只有 3.4 mm、极端前摆下 −4.4 mm——挂 collider 会全程被 Contact 推褶/抖动，**确认不挂**；⑱ 由「贴面临界」升级为「323 姿态扫描最小 −4.4 mm」。㉔ BowTail 强加速摆幅仍未实测。

**遗留.** ③⑤⑥⑧⑭⑱㉒㉔㉕㉘㉙（⑱㉕㉘ 已闭环）；⑥两问、㉙ 硬约束放行仍等用户拍板。
"""
s = io.open(p, encoding="utf-8").read()
if "## 224. 诊断 v210" not in s:
    s = s.rstrip("\n") + "\n\n" + sec
    io.open(p, "w", encoding="utf-8", newline="\n").write(s)
    print("appended, lines", s.count("\n")+1)
else:
    print("already present")