import io
p=r"F:\WhaleGirlPet\docs\patches\README.md"
s=io.open(p,encoding="utf-8").read()
old="\n以上 harness 环境变量"
add="- **抬手逐帧轨迹（v285）**：隐藏 harness 抓取 adult `(210,60)` f23–f78 二十帧：f25–f29 抬臂外展不穿脸，f33 手到头饰左缘（手指 IK 前四指张开），f50 四指收拢贴向头饰，f58 保持摸头；拼图 `build/route_b/v285_raise_montage.png`、开/合手对照 `v285_hand_wide_cmp.png`。\n"
if "**抬手逐帧轨迹（v285）**" not in s:
    s=s.replace(old,"\n"+add+old,1)
    io.open(p,"w",encoding="utf-8",newline="\n").write(s)
    print("readme updated")
else: print("readme already")
