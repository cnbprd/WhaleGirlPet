# 面板最小化/恢复自动滚底验证（v3.3 observe）

日期：2026-11-30  
范围：只测 `ControlPanel` 聊天页的 `showMinimized()` → `showNormal()` 后的补画与滚底，不启动 3D、不碰 24 h 浸泡。

## 做法

`tools/test_panel_scroll.py`：

- 用 `QT_QPA_PLATFORM=offscreen` 建一个 `QApplication`；
- 不跑完整 `Controller`，用 `ControlPanel.__new__` + 最小 FakeCtl 只构造聊天页；
- `_loading=True`，不写真实 `chat_log.jsonl`；
- 先显示面板，灌 30 条长消息，等布局稳定，断言滚动条在最大值；
- 最小化，期间再塞 20 条消息（走 `_pending_chat`）；
- 恢复，等 900 ms，断言消息补画、滚动条再次在最大值。

## 实测

```powershell
$env:QT_QPA_PLATFORM='offscreen'
.\.venv\Scripts\python.exe tools\test_panel_scroll.py
```

```text
visible True max 2814 value 2814
minimized True True
restored False True max 4834 value 4834 bubbles 51
panel_scroll_ok
```

解释：

- 可见状态 30 条消息后 `max=2814`，`value=2814`，已贴底；
- 最小化期间 20 条消息进入 pending，没有创建气泡；
- 恢复后气泡总数 51（30 + 20 + 1 个 stretch 计数口径），`max=4834`，`value=4834`，新消息已补画并滚到底。

## 边界

- 这是 **Qt offscreen 自动化**，不是真实 Windows 桌面的最小化动画目检；窗口状态事件和滚动逻辑是真实的。
- 不覆盖真机 DWM 合成、任务栏缩略图、多显示器 DPI 切换。
- 不覆盖面板打开时的历史文件加载；测试显式跳过 `load_chat_history()`。
- 不能替代真实鼠标目检，但已拿到之前缺的“干净自动化证据”。

## 判定

- 面板最小化/恢复自动滚底：**PASS（offscreen 自动化）**
- 真机视觉复验：仍建议在最终候选上做一次，不阻塞当前受控测试。
- 24 h 长稳：仍进行中，与本测试无关。
