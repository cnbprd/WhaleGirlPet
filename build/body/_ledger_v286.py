import io
p=r"F:\WhaleGirlPet\docs\b1-v22-audit-20261216\README.md"
sec=r"""## 299. v286 释放淡出期间再次点击 — 手臂与四指链重新安装并再次收拢，最终释放恢复静止（2026-12-20）

用隐藏 harness `shellbuild_fallbackrep`（`WHALE3D_FINGER_TRACE=1`，5.2 s）：adult v218 `(210,60)` 点击两次，间隔 1.7 s（t≈0.833 与 t=2.500），第二次点击落在第一次 1.5 s 摸头结束后的淡出窗口内。日志：`HARNESS click down`=2、`triggered by head pat`=2、`RightArm ready`=2、`finger chains 4/4 ready`=2（重新安装成功，无 `no usable`）；第二次目标 `(-0.201,1.697,0.050)`。四指弯曲角：静止（t=0）160.0°/159.8°/160.0°/159.9° → 第一次摸头（t=1.97）68.0°/71.4°/76.6°/86.0° → 淡出窗口点击后（t=2.97）75.5°/77.5°/79.1°/80.6°、t=3.97 仍保持收拢 57.7°/68.1°/79.8°/96.8° → 最终释放后（t=4.97）159.9°/159.9°/160.1°/160.7°，回到静止值（Δ≤0.8°，弦长 32.8/36.1/34.2/29.6 mm 与静止一致）。日志 `build/route_b/v286_refade.log`，解析 `build/body/_v286_parse.py`。说明：淡出期间重点击会先走 `waveChainOk=false` 重装路径，无残留权重或通道泄漏。
"""
s=io.open(p,encoding="utf-8").read()
if "## 299. v286" not in s:
    io.open(p,"w",encoding="utf-8",newline="\n").write(s.rstrip("\n")+"\n\n"+sec)
    print("ledger appended")
else: print("already")
