import io
p = r"F:\WhaleGirlPet\docs\b1-v22-audit-20261216\README.md"
sec = r"""## 261. v248 右臂 IK 端骨名最小补丁落公开仓 — `RightHand`→`J_Bip_R_Hand`，私有仓只读 `git apply --check` 通过（2026-12-20）

**目的.** 把节 260 发现的私有仓壳右臂链端骨名不匹配（`kRigs` 第一条 `{"RightArm","RightForeArm","RightHand"}` 中 `RightHand` 在 v218 不存在，导致 `setTwoBoneIK` 失败）整理成一个可直接审阅的最小补丁放在公开仓；**不修改、不提交私有仓**，只做只读预检。

**补丁（`docs/patches/v248-shell-wave-endbone.patch`）.** 基于私有仓 `hosts/win-shell/main.cpp` 在临时目录复制生成，单行替换：

```diff
-                        {"RightArm", "RightForeArm", "RightHand"},
+                        {"RightArm", "RightForeArm", "J_Bip_R_Hand"},
```

文件 633 B，SHA256 `2c1d99fb0fab964b3a898a4b10d6ab5da59e53dc6b7c53903e984e58ed2bacc6`；`git apply --stat` 显示 1 file changed / 1 insertion / 1 deletion。第二行 Q 身体 `{"UpperArm.R","ForeArm.R","Hand.R"}` 保持不变：按壳层循环，VRM 身体命中第一条即 `break`，Q 身体第一条失败后自然回落到第二条，互不影响。

**只读预检.** 在 `F:\whale3d\WhaleGirl3DEngine` 执行 `git apply --check <公开仓补丁绝对路径>` 返回 **0**；预检前后该私有仓 `git status --porcelain` 行数保持 **29**，确认未触碰工作区（既有未提交改动原样保留）。未在私有仓应用补丁、未重编壳、未跑真实窗口 pat 按钮抓帧；这些仍待明确授权后执行。

**与 v247 的证据衔接.** 节 260 的组合手势探针中，原样链名 `RightArm/RightForeArm/RightHand` 的 `setTwoBoneIK` 返回 0；同目标下改用 `J_Bip_R_Hand` 返回 1，手骨位移 630.4 mm，随后 4 条手指 IK 链 4/4 接受并可淡出归位。本补丁只解决右臂 wave/pat 链不解析；手指 IK 接入壳层仍未落地，且接入时须按节 260 提示在抬臂后的当前手架里计算屈曲方向。下一节号 262。
"""
s = io.open(p, encoding="utf-8").read()
if "## 261. v248 右臂 IK 端骨名最小补丁落公开仓" not in s:
    s = s.rstrip("\n") + "\n\n" + sec
    io.open(p, "w", encoding="utf-8", newline="\n").write(s)
    print("appended, lines", s.count("\n")+1)
else:
    print("already present")
