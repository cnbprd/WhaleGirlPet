import io
p=r"F:\WhaleGirlPet\docs\patches\README.md"
s=io.open(p,encoding="utf-8").read()
old="\n以上 harness 环境变量"
add="- **chibi 二维命中图（v289）**：91 点网格（x=150–270 × y=70–220）：y=88–200 头/脸区均为 head（P/H）；y≥205 无 head（y=205 全无命中，y=210–220 仅 Chest body）；肩侧 x=170/250 y=180–190 判 UpperArm body。表 `build/route_b/v289_chibi_grid_map.txt`。\n"
if "**chibi 二维命中图（v289）**" not in s:
    s=s.replace(old,"\n"+add+old,1)
    io.open(p,"w",encoding="utf-8",newline="\n").write(s)
    print("readme updated")
else: print("readme already")
