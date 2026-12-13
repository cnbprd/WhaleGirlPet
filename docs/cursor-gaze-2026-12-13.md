# 指针注视（Cursor Gaze）· 2026-12-13

宿主侧把全局鼠标位置变成引擎的 `applyGazeLean()` 输入，让桌面宠物的头和眼睛跟着指针走。引擎早在 v3.2 就有 gaze/lean 通道（`Model::applyGazeLean` 驱动 Neck/Head 两级旋转和 ARKit eyeLook 表情），缺的是**谁来每帧喂目标**：此前只有 Python 情绪包里的 `gaze_x/gaze_y/gaze_weight` 会写这个通道，鼠标移动本身不产生任何注视。

## 行为

- 每帧读 `SDL_GetGlobalMouseState()`，以窗口逻辑尺寸归一化到 `[-1,1]`：
  - 横向锚点在窗口中心，纵向锚点在窗口高度的 30%（角色头部大致位置）。
  - 半径 0.12 的死区，避免指针停在脸中间时头部抖动。
  - 纵向钳制 `±0.85`，防止鼠标跑到屏幕顶部时把头折过去。
- 平滑：角度用 `1-exp(-10*dt)`，权重用 `1-exp(-6*dt)`，目标权重 0.55。
- 指针离开窗口 24px 外、或正在拖拽窗口时，权重衰减到 0，头回到中立位。
- **情绪包优先**：当包内 `gaze_weight > 0.05`，使用包里的 gaze（脚本化的“看向别处/害羞低头”不会被停住的鼠标覆盖）；否则用指针注视。lean 始终沿用最近一个包的 lean 值，不会被注视通道清零。
- 开关：`WHALE3D_CURSOR_GAZE=0` 关闭；`WHALE3D_GAZE_TRACE=1` 每 60 帧打一行 `gaze: mouse=… rel=… at=…`。

## 无头验收

新增 `--gaze-test=gx,gy,w`（每帧在 `updateWorld` 之前写入，等姿态包络稳定后再截图），配合 `--camera` 近景拍头：

```
whale3d-viseme.exe assets/models/whale_girl.wgm --headless --frames=90 \
  --camera=0,1.44,0.85,0,1.42,0 --gaze-test=0.9,0.35,0.9 --shot=gaze_pos.ppm
```

三张对照（`build/gaze_neg2.png` / `gaze_zero2.png` / `gaze_pos2.png`）：中立时头正对镜头；`gx=-0.9` 时头向画面右侧转、瞳孔右移；`gx=+0.9, gy=0.35` 时头向画面左侧转并略抬头、瞳孔左移。说明 gaze 通道对 Neck/Head 与 eyeLook 都生效，宿主只需提供目标。

## 已知边界

- 锚点是**固定比例**（窗口 30% 高度），不是从骨骼投影出来的真实头部位置；窗口缩放或换用不同身高的模型时需要调这个常数。要精确化，引擎需暴露 `projectJoint()`（当前只有 `pickJoint()` 反投射）。
- 头部转动是 `gaze * 0.38`（Neck 35% / Head 65%）的固定比例，无两级 IK 的视线收敛；近距离大幅转头时眼睛可能先于头到位。
- 仅验证了引擎姿态，没有在真实窗口里做像素级验证：分层透明窗的 `PrintWindow` 会失真，指针注入又会动用户的鼠标。窗口内行为需人工目视。
- DPI：归一化用 `SDL_GetWindowSize()` 的逻辑尺寸，与全局鼠标/窗口位置的桌面单位一致；渲染仍用 `SDL_GetWindowSizeInPixels()`。
