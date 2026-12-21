import io
p=r"F:\WhaleGirlPet\docs\patches\README.md"
s=io.open(p,encoding="utf-8").read()
old="- 编译与实跑在公开仓 `build/route_b/shellsrc_v270` / `shellsrc_*` 临时副本完成（stage-0.133.0 只读 SDK + 公开 w64devkit）；实跑使用隐藏窗口 harness（额外 `hidden=true` + 合成点击等钩子，**不属于补丁**），真实桌面窗口交互 E2E 尚未做。"
new=old+"\n- 干净重建（v290）：完整复制私有 `hosts/win-shell` 到 `build/route_b/v290_clean`，应用最新合集后结果 `main.cpp` SHA256 与上项一致；用副本 `build.ps1` + w64devkit + stage-0.133.0 在 `build/route_b/v290_build` 全新 CMake/Ninja 编译成功（exit 0，10 个 target 含 RC 与链接），`--headless --duration=1.0` 加载 adult v218 exit 0（`gl_error=0x0`、`center_alpha=255`）。日志 `build/route_b/v290_clean_build.log` / `v290_clean_headless.log`。"
if "干净重建（v290）" not in s:
    assert old in s
    s=s.replace(old,new,1)
    io.open(p,"w",encoding="utf-8",newline="\n").write(s)
    print("readme updated")
else: print("readme already")
