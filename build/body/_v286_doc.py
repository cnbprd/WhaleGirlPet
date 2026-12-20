import io
p=r"F:\WhaleGirlPet\docs\patches\README.md"
s=io.open(p,encoding="utf-8").read()
old="\n以上 harness 环境变量"
add="- **释放淡出期间重点击（v286）**：adult `(210,60)` 间隔 1.7 s 两次点击，第二次落在第一次 1.5 s 结束后的淡出窗口：`triggered`/`RightArm ready`/`finger chains 4/4 ready` 均 2 次（重新安装成功），四指先收拢、最终释放后回到 160° 静止角（Δ≤0.8°），无残留权重。日志 `build/route_b/v286_refade.log`。\n"
if "**释放淡出期间重点击（v286）**" not in s:
    s=s.replace(old,"\n"+add+old,1)
    io.open(p,"w",encoding="utf-8",newline="\n").write(s)
    print("readme updated")
else: print("readme already")
