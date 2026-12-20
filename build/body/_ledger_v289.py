import io
p=r"F:\WhaleGirlPet\docs\b1-v22-audit-20261216\README.md"
sec=r"""## 302. v289 chibi v47 二维命中图（7×13=91 点）— 头区 P/H 连续，胸/围裙/肩均 body 或无命中（2026-12-20）

用隐藏 harness `shellbuild_fallbackh` 对 chibi v47 在 420×620 窗口扫 `x∈{150,170,190,210,230,250,270}` × `y∈{70,80,88,100,120,140,160,180,190,200,205,210,220}` 共 91 点，每点 0.22 s、0.05 s 合成点击，记录 `pick: joint=... kind=...`（`P`=`Head(proximity)|head`、`H`=关节 head、`B`=body、`.`=无命中）：

```
      150  170  190  210  230  250  270
  70    .    .    .    .    .    .    .
  80    .    .    .    .    .    .    .
  88    .    .    P    P    P    .    .
 100    .    P    P    P    P    .    .
 120    .    P    P    P    P    P    .
 140    P    P    H    H    P    P    .
 160    P    P    H    H    H    P    .
 180    .    B    H    H    H    B    .
 190    .    B    P    H    P    B    .
 200    .    B    .    H    .    .    .
 205    .    .    .    .    .    .    .
 210    .    .    .    B    .    .    .
 220    .    .    B    B    .    .    .
Counts: P=21, H=10, B=8, .=52
```

结论：头顶/脸区（y=88–200）全部为 head（P/H，含既有 Head/Neck 关节与兜底）；y≥205 已无任何 head（y=205 全无命中，y=210–220 仅 Chest/body）；肩部 y=180–190 两侧 x=170/250 正确判 body（UpperArm.L/R），未被兜底椭圆吞成 head。完整表 `build/route_b/v289_chibi_grid.txt` / `v289_chibi_grid_map.txt`（每点单独日志未入库）。
"""
s=io.open(p,encoding="utf-8").read()
if "## 302. v289" not in s:
    io.open(p,"w",encoding="utf-8",newline="\n").write(s.rstrip("\n")+"\n\n"+sec)
    print("ledger appended")
else: print("already")
