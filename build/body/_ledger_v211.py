import io
p = r"F:\WhaleGirlPet\docs\b1-v22-audit-20261216\README.md"
sec = r"""## 225. 诊断 v211 — 引擎实机弹簧强输入探针：BowTail 摆幅实测（只读 v205，不改资产、不动 manifest）（2026-12-19）

**目的.** 台账 219 遗留 ㉔「BowTail（垂带）stiffness 0.22 强加速摆幅未实测」。本轮用引擎真机弹簧求解器（vendor/wg3d 0.130.0）实测。

**做法.** 新增探头 `build/body/spring_probe.cpp`（w64devkit g++ 2.11 + vendor/wg3d 0.130.0 链接编译，产物 `build/body/probebin/spring_probe.exe`）：加载 v205 wgm（Cooked 119661 tris / 208 nodes / 188 joints / 36/36 springs mapped / 3 collider spheres），SETTLE=60 帧后按 v64 强输入回归同参 `setMotionInput(SWINGA=60 @1.4Hz, y=13.2)` 跑 120 帧，逐帧记录 12 条 spring chain 的 springState 角度/角速度，及 18 个关节世界坐标对 settle 静位的最大位移。报告 `build/route_b/v211_spring_probe_report.txt`。

**实测（来源：v211_spring_probe_report.txt）**
- 标定自检：Tail03 maxdisp **78.6 mm**、x range [+0.271,+0.365]（≈9.4 cm），与 v64 强输入回归 x 0.2696–0.3660（9.6 cm）一致，证明探头与旧回归同构。
- **㉔ BowTail**：chain3 ax[−0.3000,−0.0958] az[−0.2685,+0.2805] |v|max 2.264（ax 触 −0.30 角度钳位）；chain6 ax[−0.3000,−0.0755] az[−0.2758,+0.2710] |v|max 2.248。关节最大位移：L BowTail_01 8.5 / 02 10.8 / **03 18.6 mm**；R BowTail_03 **17.2 mm** → 强输入下末端摆幅约 1.7–1.9 cm，远小于尾 7.9 cm；对后腰结环净空（v209 修正：BowTail 链 ≥104.6 mm）无风险。
- 其余链（同条件）：ShoulderRuffle_03 L/R 49.2 / 51.4 mm；CollarRibbon_03 L/R 53.4 / 53.1 mm；Sleeve_04 L/R 46.0 / 41.4 mm；CuffFrill_03 L/R 34.1 / 33.3 mm；BowLoop_04 15.3 mm；Tail01 47.6 / Tail02 45.7 mm。12 条链 |v|max 2.25–3.10 rad/s，bad(nonfinite)=0。
- 旁证：spring chain 2/3/5/6/10/13 的 ax 均出现 −0.3000 钳位，说明强输入下这些链打到角度安全上限但未发散。

**结论.** ㉔ 闭环：BowTail 在 60px/1.4Hz 强输入下末端最大位移 18.6 mm（L）/17.2 mm（R），无发散、无非有限值。遗留清单剩 ③⑤⑥⑧⑭㉙；⑥两问（Toon 默认 & 是否加 1–2 px 描边）与 ㉙ 硬约束放行仍等用户拍板。

**备注.** 探头为诊断工具，编译产物 `build/body/probebin/*`（exe/dll）不入库，仅入库 `spring_probe.cpp` 与报告文本。
"""
s = io.open(p, encoding="utf-8").read()
if "## 225. 诊断 v211" not in s:
    s = s.rstrip("\n") + "\n\n" + sec
    io.open(p, "w", encoding="utf-8", newline="\n").write(s)
    print("appended, lines", s.count("\n")+1)
else:
    print("already present")