import io
p = r"F:\WhaleGirlPet\docs\b1-v22-audit-20261216\README.md"
sec = r"""## 282. v269 头部点击命中图（x=210 纵向 11 点）— 头发/脸/头骨区域 y=75–135 全部触发，y≤70 无命中（2026-12-20）

**场景.** 用 `shellbuild_clickh`（单次合成左键，`WHALE3D_CLICK_HEAD_AT=0.6`，`--duration=1.7 --fixed-dt=1/30`，隐藏窗口）在 `x=210` 扫描 `y=50..150` 共 11 点，逐个读 `pick:` 与 `Wave: triggered` 日志。

| y | 命中关节 | 分类 | 触发摸头 |
|---|---|---|---|
| 50 / 60 / 70 | 无（no pick） | - | 0 |
| 75 / 84 | `J_Sec_Hair1_01` | head | 1 |
| 95 / 105 | `J_Sec_Hair2_01` | head | 1 |
| 115 / 125 | `J_Bip_C_Head` | head | 1 |
| 135 | `J_Sec_Hair3_03_end` | head | 1 |
| 150 | `J_Sec_L_CollarRibbon_01` | body | 0 |

**结论.** 头发、脸、头骨所在 `y=75–135` 全部识别为 head 并触发 `Wave: triggered by head pat`（命中距离 3.194–3.298，所有运行 exit 0）；衣领 `y=150` 判 body 不触发，符合预期。**缺口**：`x=210` 处 `y=50/60/70`（头饰最上部、高于头发关节）`pickJoint` 返回 false，点最顶端头饰不会触发摸头；如需扩大热区需另做壳层/引擎侧命中判定，不在现有补丁范围。报告 `build/route_b/v269_hitmap_report.txt`，各点日志 `v269_y*.log` 未入库。下一节号 283。
"""
s = io.open(p, encoding="utf-8").read()
if "## 282. v269" not in s:
    s = s.rstrip("\n") + "\n\n" + sec
    io.open(p, "w", encoding="utf-8", newline="\n").write(s)
    print("appended", s.count("\n")+1)
else: print("already")
