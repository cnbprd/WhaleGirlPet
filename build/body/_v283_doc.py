import io
p=r"F:\WhaleGirlPet\docs\patches\README.md"
s=io.open(p,encoding="utf-8").read()
old="- **chibi v47 跨模型复核（v272–v274）**："
add="- **非对称修正抓帧（v283）**：2.5 s 隐藏 harness 重抓 `adult y=60`（帧 58 右手贴头饰左缘、四指链 4/4 ready）、`chibi y=100`（帧 58 右臂抬至头侧）与 `chibi y=205`（无 `pick:`/`triggered`、帧 58 垂臂站姿，确认不再误触发）；拼图 `build/route_b/v283_contact_sheet.png`、手部 4× 裁图 `v283_adult60_hand4x.png`。\n"
if "**非对称修正抓帧（v283）**" not in s:
    s=s.replace(old,add+old,1)
    io.open(p,"w",encoding="utf-8",newline="\n").write(s)
    print("readme updated")
else: print("readme already")
