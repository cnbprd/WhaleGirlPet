import io
p=r"F:\WhaleGirlPet\docs\b1-v22-audit-20261216\README.md"
sec=r"""## 301. v288 默认 60 Hz 步进复核 — adult/chibi 16.5 s 连点 10 次仍 10/10，单次 trace 到目标（2026-12-20）

此前多数隐藏 harness 用 `--fixed-dt=1/30`；本轮改用壳默认 `--fixed-dt=1/60`（step=0.016667）复跑非对称 v270 补丁：①adult v218 `(210,60)` 单次 2.5 s：`Head(proximity)` → `RightArm ready target=(-0.201,1.701,0.081)` → `finger chains 4/4 ready`，trace `pos=1 (-0.201,1.701,0.081)`，`fixed-step ticks=148 elapsed=2.4667`；②adult 每 1.6 s 连点 16.5 s：`clicks=10 prox=10 trig=10 ready=10 fingers=10 unavail=0 no_usable=0`，`ticks=989 elapsed=16.4833`，末段 `pos=(-0.201,1.697,0.050)`；③chibi v47 `(210,100)` 每 1.6 s 连点 16.5 s：`clicks=10 prox=10 trig=10 UpperArm.R ready=10 finger_unavail=10 no_usable=0`，`ticks=988 elapsed=16.4667`。日志 `build/route_b/v288_adult60_dt60.log`、`v288_rep_adult60_dt60.log`、`v288_rep_chibi100_dt60.log`。结论：60 Hz 默认步进下 arm/四指链时序与 30 Hz 一致。
"""
s=io.open(p,encoding="utf-8").read()
if "## 301. v288" not in s:
    io.open(p,"w",encoding="utf-8",newline="\n").write(s.rstrip("\n")+"\n\n"+sec)
    print("ledger appended")
else: print("already")
