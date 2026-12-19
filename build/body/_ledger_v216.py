import io
p = r"F:\WhaleGirlPet\docs\b1-v22-audit-20261216\README.md"
sec = r"""## 230. 诊断 v216 — 双手四指共 8 链 IK 握拳实收（v215 fingerrig，只读资产，不改 wgm/vrm）（2026-12-19）

**目的.** v215 只对左手 Index1–3 装了一条 IK 链。本轮把 Index/Middle/Ring/Little × L/R 共 8 条链全部装上，确认四根指管的权重在每根指管上都能被引擎 IK 驱动、双手可同时握拳。

**脚本.** `build/body/finger_chain_probe.cpp`（探针）、`build/body/finger_fist_shot.cpp`（抓帧）；均读 v215 `whale_girl_b1_maid_v215_fingerrig.wgm`，不改资产。目标点 = 骨 1 当前世界位置 + (0, −0.62·reach, +0.30·reach)，其中 reach = idle 姿态骨 1→骨 3 距离（目标距骨 1 = 0.689·reach < reach，迫使两节屈曲）。

**实测（`build/route_b/v216_finger8_ik_report.txt`）.**
- `SUMMARY setOk=8/8 nonfinite=0`。
- 左：Index disp2 7.68 / disp3 21.68 mm；Middle 8.42 / 23.85；Ring 8.00 / 22.61；Little 6.93 / 19.51；8 条链 tip_err 全 0.00 mm。
- 右：Index 8.19 / 20.89；Middle 8.99 / 22.98；Ring 8.53 / 21.79；Little 7.39 / 18.80；tip_err 全 0.00 mm。
- reach：Index 33.3 / Middle 36.6 / Ring 34.7 / Little 29.9 mm（左右一致，与 v215 指管 0.82L 吻合）。

**抓帧（Toon 默认 + outline，glerr=0；`v216_fist_*.png`）.**
- `v216_fist_left_cmp.png`：左手近景，左 before（四指直指）/ 右 left4（四指整体屈曲下压）——四根指管沿各自指节一起折弯、无撕裂。
- `v216_fist_full8.png`：双手 8 链同时握拳的全身图（抓帧 harness 自建 Scene 相机 33°，非 whale3d.exe 机位，不与 v215_0 做像素差分）；`v216_fist_full8_handL/R.png` 为双手 8× 放大。

**结论.** v215 的 24 根指骨 + 568v 分段权重在引擎里 8 条链全部可驱动，双手可同时握拳；③ 资产侧维持闭环。运行侧（产品壳/动画 Clip 自动调用指骨或 IK）仍未接，属待拍板项。

**遗留.** 产品壳/Clip 是否接手指手势（如自然微卷/张指/握拳）待拍板；拇指无指管未绑；⑤ 生产包/pre-release、⑥ 默认 Toon/描边两问、㉙ 破 36 springs/188 joints 硬约束仍等用户拍板。
"""
s = io.open(p, encoding="utf-8").read()
if "## 230. 诊断 v216" not in s:
    s = s.rstrip("\n") + "\n\n" + sec
    io.open(p, "w", encoding="utf-8", newline="\n").write(s)
    print("appended, lines", s.count("\n")+1)
else:
    print("already present")