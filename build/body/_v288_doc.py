import io
p=r"F:\WhaleGirlPet\docs\patches\README.md"
s=io.open(p,encoding="utf-8").read()
old="\n以上 harness 环境变量"
add="- **默认 60 Hz 步进（v288）**：不带 `--fixed-dt=1/30` 复跑：adult `(210,60)` 单次到达 `(-0.201,1.701,0.081)`、`finger chains 4/4 ready`；adult 16.5 s 连点 10 次 `clicks/triggered/RightArm ready/finger chains` 均 10、`no usable` 0；chibi `(210,100)` 10 次均 `UpperArm.R ready`、`finger frame unavailable` 每轮一条。日志 `build/route_b/v288_*.log`。\n"
if "**默认 60 Hz 步进（v288）**" not in s:
    s=s.replace(old,"\n"+add+old,1)
    io.open(p,"w",encoding="utf-8",newline="\n").write(s)
    print("readme updated")
else: print("readme already")
