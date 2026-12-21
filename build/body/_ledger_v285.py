import io
p=r"F:\WhaleGirlPet\docs\b1-v22-audit-20261216\README.md"
sec=r"""## 298. v285 摸头抬手逐帧轨迹与手指开合目视复核（2026-12-20）

在隐藏 harness 增加仅用于抓帧的 `WHALE3D_SHOT_EXTRA`（逗号分隔帧号，不属于补丁），adult v218 `(210,60)` 0.8 s 点击后抓取 20 帧（f23–f78）：f23 静止 → f25–f29 手臂由体侧抬起/外展（f29 肘部在外、手在肩高外侧，未穿脸）→ f31–f33 手到达头饰左缘，f33（手指 IK 安装前）四指张开；f35 起指链生效，f50 四指已向头饰方向收拢（目视开→合与 v284 关节角度/弦长定量一致）→ f58 保持摸头 → f64–f70 保持稳定；全序列未见手穿脸部/头顶穿模。图 `build/route_b/v285_raise_montage.png`（16 帧上身拼图）、`v285_hand_wide_cmp.png`（f33 开手 vs f50 收指 2× 对照）、`v285_raise_zoom.png`（f27–f33 左上 2× 局部）。日志 `build/route_b/v285_raise.log`：`Head(proximity)`、`RightArm ready target=(-0.201,1.701,0.081)`、`finger chains 4/4 ready`、`trace pos=1 (-0.201,1.701,0.081)`。
"""
s=io.open(p,encoding="utf-8").read()
if "## 298. v285" not in s:
    io.open(p,"w",encoding="utf-8",newline="\n").write(s.rstrip("\n")+"\n\n"+sec)
    print("ledger appended")
else: print("already")
