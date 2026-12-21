import io
p = r"F:\WhaleGirlPet\docs\b1-v22-audit-20261216\README.md"
sec = r"""## 256. v243 可见性复核 — 离线 z-buffer 渲染尾/裙与发/衣四姿态，未见明显看穿式破面（2026-12-20）

**目的.** v241 发现交叉对计数对小角度极敏感、不能等同可见穿模；本轮用真正的 z-buffer 离线光栅器（`build/body/_probe_v243_visible_zbuf.py`）渲染 LBS 合成姿态，目视复核两组场景：尾/裙（隐藏头发与皮肤，仅衣片 m6 各 prim + 尾 m4p0 + 围裙 m13p0）与发/衣（隐藏尾巴，发 m5p0 + 衣片 m6 + 皮肤 m0p0）。每场景背视 + 侧视两列，540×560/格。

**产物.**
- `build/route_b/v243_visible_sheets/v243_tail_sheet.png`（rest / spine_X_-15 / spine_X_-15+Tail01_X_+10 / spine_X_-30+Tail01_X_+40）
- `build/route_b/v243_visible_sheets/v243_hair_sheet.png`（rest / head_Y_+15 / neck_X_-15 / hair_roots_X_-20）

**目视结论.**
- **尾/裙**：rest 到尾弧在背视左缘与裙摆有静态贴合；`spine_X_-15` 与再叠加 `Tail01_X_+10` 时背视/侧视均未见尾管穿出裙面；`spine_X_-30 + Tail01_X_+40` 极端下尾巴大幅上甩，尾鳍抬到肩背高度、侧视轮廓明显改变，但尾管仍未从裙面正面穿出；该姿态尾鳍会进入头发所在空间（尾/裙单独渲染看不到头发，属下一步可量化的尾×发交叉）。
- **发/衣**：`head_Y_+15`、`neck_X_-15`、`hair_roots_X_-20` 下头发大面仍覆盖在衣片外侧/后侧，未见蓝发从裙/胸衣正面穿出；头转/颈仰时背视腰部露出少量皮肤缝隙，是发束分开露出皮肤而非衣片被穿破。极端发根 −20° 时发束整体前扫到手臂上方，仍属外层覆盖。
- **与 v241 对账**：交叉对暴涨（+1k~+7k）主要由原本贴合的发片/衣片三角面相互扫掠与内部重叠贡献，不构成明显看穿式穿模；尾 +X 极端姿态的可见变化是尾巴整体轮廓上甩/贴近肩背，而不是穿破裙面。

**边界.** 仍是离线 LBS 合成姿态，无 SpringBone 积分、无碰撞体；未改资产/引擎/私有仓。下一步若要闭环“可见穿模”，可补尾×发在极端尾摆下的渲染/交叉统计，或在运行时加尾 +X 角度限幅。下一节号 257。
"""
s = io.open(p, encoding="utf-8").read()
if "## 256. v243 可见性复核" not in s:
    s = s.rstrip("\n") + "\n\n" + sec
    io.open(p, "w", encoding="utf-8", newline="\n").write(s)
    print("appended, lines", s.count("\n")+1)
else:
    print("already present")
