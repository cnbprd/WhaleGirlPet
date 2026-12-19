import io
p = r"F:\WhaleGirlPet\docs\b1-v22-audit-20261216\README.md"
sec = r"""## 260. v247 组合手势探针 — 抬右臂 + 右手 4 指 IK 叠加可用，暴露壳层右臂链端骨名不匹配（2026-12-20）

**目的.** 在节 259 验证单手 8 链手指 IK 后，用与私有仓壳 `hosts/win-shell/main.cpp` pat/wave 相同的目标公式做公开仓组合手势探针：抬右手到身侧头高度，再叠加右手 Index/Middle/Ring/Little 4 指屈曲，验证 5 条两骨 IK 链同时安装、淡入淡出与释放归位；不改私有仓、不改资产。

**方法.** 新增 `build/body/finger_pat_probe.cpp`（与既有探针同 g++/SDL3/vendor wg3d 工具链）：加载 v218 `.wgm`，相机 `eye=(0,1.25,3.0)` / `center=(0,1.18,0)`、FOV 25°、480×600 正面（亮色 Toon）。右臂按壳层公式取目标：`Head` 位置 + `side*outX`（`outX=clamp(reach*0.62,0.20,0.44)`，`reach=2*|RightForeArm-RightArm|`），`ty=hy+0.14`、`tz=hz+0.08`，`setTwoBoneIK("wave", ...)` 后 `setTwoBoneIKWeight(1.0, 0.25s)` 并推进 20 帧抓 `arm_up`。手指链在抬臂后安装（id `pat_Index` 等，骨名 `J_Bip_R_{Index|Middle|Ring|Little}{1,2,3}`）：用当前姿态手指关节构造手掌局部系 `along=normalize(Middle2-Middle1)`、`across=Little1-Index1`、`palmN=cross(along,across)` 并按 rest 朝向校号，取 `dir=normalize(0.62*along+0.30*palmN)`，目标 `骨1 + dir*0.689*restReach`，weight 1.0 / 0.20s，推进 20 帧抓 `arm_finger`。随后全部 `setTwoBoneIKWeight(0.0,0.30s)` 推进 40 帧并 `clearTwoBoneIK` 归位 10 帧抓 `released`。

**实测（`build/route_b/v247_pat_report.txt`，glerr=0）.**

| 项 | 结果 |
|---|---|
| 壳原样链名 `RightArm/RightForeArm/RightHand` | `setTwoBoneIK` 返回 **0/失败**（v218 节点无 `RightHand`） |
| 改为 `RightArm/RightForeArm/J_Bip_R_Hand` | `wave=1` 接受；目标 `(-0.284,1.649,0.056)`，20 帧后手骨位置与目标重合，较 rest 位移 **630.4 mm** |
| 抬臂后局部手架 | `along=(0.16,0.93,0.33)`、`palm=(0.81,0.07,-0.59)`、`dir=(0.49,0.87,0.04)` |
| 右手 4 指 IK 安装 | **4/4 接受**（Index/Middle/Ring/Little） |
| 抬臂后 4 指骨1-骨3弦长 | Index **22.6** / Middle **24.9** / Ring **23.6** / Little **20.4** mm（与节 259 rest 姿态屈曲档一致，说明局部分向生效） |
| 对照：抬臂后仍用固定模型空间方向 `(0,-0.62,+0.30)` | 4 指弦长回到 33.2 / 36.5 / 34.6 / 29.8 mm，**未屈曲** |
| 释放归位 | `handErr=0.00 mm`、`fingerTipMaxErr=0.00 mm`、`fingerLenErr=0.00 mm` |
| 帧差（RGB 三通道绝对差合计>12 的像素） | `rest vs released` **41 px**（均值 0.0114，基本完全复位）；`arm_up vs arm_finger` **679 px**（手部变化） |

**目视（`build/route_b/v247_pat_sheet.png` 四帧 2×2；`build/route_b/v247_pat_handzoom.png` 手部 2× 近景）.** `rest` 为 v218 收臂姿态；`arm_up` 右臂抬起、右手位于头侧高度（袖管被拉长属既有资产袖形）；`arm_finger` 四指明显向掌心屈曲成半拳，2× 近景未见手指/袖口破面；`released` 回到 rest。glerr=0。

**结论与壳层接入提示.** ① 公开 wg3d 同款公式下“抬右臂 + 4 指 IK + 权重淡入淡出 + 释放”可同时成立且归位无残留；② **私有仓壳 `kRigs` 第一条 `{"RightArm","RightForeArm","RightHand"}` 的端骨名在 v218 不存在**，探针用 `RightHand` 时右臂 IK 直接失败，改 `J_Bip_R_Hand` 后成功；壳接入手指/摸头手势前需先补 `J_Bip_R_Hand`（或引擎别名），否则右臂 wave 链会被静默跳过；③ 手指 IK 目标方向必须在抬臂后的当前手架里算，固定模型空间 `u` 仅在 rest 下垂手姿有效。本轮仍只读私有仓、未改资产；证据已入公开仓。下一节号 261。
"""
s = io.open(p, encoding="utf-8").read()
if "## 260. v247 组合手势探针" not in s:
    s = s.rstrip("\n") + "\n\n" + sec
    io.open(p, "w", encoding="utf-8", newline="\n").write(s)
    print("appended, lines", s.count("\n")+1)
else:
    print("already present")
