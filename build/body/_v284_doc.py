import io
p=r"F:\WhaleGirlPet\docs\patches\README.md"
s=io.open(p,encoding="utf-8").read()
old="\n以上 harness 环境变量"
add="- **四指 IK 定量复核（v284）**：在隐藏 harness 采样右手指关节坐标（`WHALE3D_FINGER_TRACE=1`，非补丁）：摸头保持时 Index/Middle/Ring/Little 弯曲角由静止约 160° 收至 68°/71°/77°/86°（Δ −92°/−88°/−83°/−74°），指根-指尖弦长缩至 66%–75%；释放后弯曲角与弦长恢复到静止值（≤0.6° / ≤0.1 mm）。`0.4 s` 连点 6 次 `RightArm ready`/`finger chains 4/4 ready` 各仅 1 次（链复用），停止续点并释放后四指回到静止角（Δ≤0.2°）。汇总 `build/route_b/v284_fingertrace_summary.json`。\n"
if "**四指 IK 定量复核（v284）**" not in s:
    s=s.replace(old,"\n"+add+old,1)
    io.open(p,"w",encoding="utf-8",newline="\n").write(s)
    print("readme updated")
else: print("readme already")
