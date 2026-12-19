import io
p = r"F:\WhaleGirlPet\docs\b1-v22-audit-20261216\README.md"
sec = r"""## 274. v261 v218 手指/拇指蒙皮权重审计 — 拇指 6 骨全零权重（2026-12-20）

**目的.** 确认 v251 pat 右手 4 指 IK 覆盖的骨骼确实带蒙皮权重，并量化拇指骨骼是否可接入 IK。只读解析 `3d/assets/models/whale_girl_b1_maid_v218_relaxedhands.vrm`（skin[0] 188 joints），脚本 `build/body/v261_bone_weights.py`、`build/body/v261_thumb_geom.py`，报告 `build/route_b/v261_thumb_weight_report.txt`。

**结果（权重>1e-6 的顶点数 / 权重和）.** `J_Bip_L_Hand` 213 / 192.6，`J_Bip_R_Hand` 214 / 192.7；两侧 Index/Middle/Ring/Little 的 1/2/3 节均非零，顶点数约 20 / 20 / 51，权重和约 9.9–46.3；**`J_Bip_L_Thumb1–3` 与 `J_Bip_R_Thumb1–3` 全部为 0 顶点 / 0.0 权重**。右拇指关节世界坐标：T1 (-0.5466,1.3849,-0.0095)、T2 (-0.5820,1.3829,0.0208)、T3 (-0.6046,1.3820,0.0384)；右手主导顶点 190 个，距最近拇指关节 min 4.5 mm、≤5 mm 2 个、≤10 mm 6 个、≤15 mm 9 个。

**结论.** v251 的 4 指 IK 所选骨骼带有真实权重，能驱动手指屈曲；拇指在当前 v218 是挂在手骨上的静态凸起，未来若要做拇指 IK 需先在资产侧为拇指顶点补 Thumb1–3 蒙皮权重，不属于 v248–v255 壳补丁范围。私有仓只读未动。下一节号 275。
"""
s = io.open(p, encoding="utf-8").read()
if "## 274. v261 v218 手指/拇指蒙皮权重审计" not in s:
    s = s.rstrip("\n") + "\n\n" + sec
    io.open(p, "w", encoding="utf-8", newline="\n").write(s)
    print("appended", s.count("\n")+1)
else: print("already")
