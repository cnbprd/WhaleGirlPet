# -*- coding: utf-8 -*-
r"""面板最小化/恢复后的自动滚底验证（offscreen，不启动 3D）。

用法：
    $env:QT_QPA_PLATFORM='offscreen'
    .\.venv\Scripts\python.exe tools\test_panel_scroll.py
"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "app"))

from PySide6.QtCore import Qt
from PySide6.QtTest import QTest
from PySide6.QtWidgets import QApplication, QVBoxLayout, QWidget

import panel


class FakeCtl:
    def get_name(self):
        return "测试"


app = QApplication.instance() or QApplication([])
p = panel.ControlPanel.__new__(panel.ControlPanel)
QWidget.__init__(p)
p.ctl = FakeCtl()
p.setObjectName("PanelRoot")
p.resize(660, 820)
p.setWindowFlags(Qt.Window)
p._history_loaded = True
p._loading = True
lay = QVBoxLayout(p)
lay.setContentsMargins(0, 0, 0, 0)
lay.addWidget(p._tab_chat())
p.show()
QTest.qWait(200)

for i in range(30):
    p.append_chat("user", f"消息 {i} " + "这是一段比较长的聊天内容。" * 4)
QTest.qWait(900)
bar = p.chat_scroll.verticalScrollBar()
print("visible", p.isVisible(), "max", bar.maximum(), "value", bar.value())
assert bar.maximum() > 0
assert bar.value() == bar.maximum()

p.showMinimized()
QTest.qWait(150)
print("minimized", p.isMinimized(), p.isVisible())
for i in range(20):
    p.append_chat("assistant", f"最小化消息 {i} " + "恢复后应该补画并滚到底。" * 3)
QTest.qWait(100)
p.showNormal()
QTest.qWait(900)
bar = p.chat_scroll.verticalScrollBar()
print("restored", p.isMinimized(), p.isVisible(), "max", bar.maximum(),
      "value", bar.value(), "bubbles", p.chat_lay.count())
assert bar.maximum() > 0
assert bar.value() == bar.maximum()
assert p.chat_lay.count() >= 50
print("panel_scroll_ok")
p.close()
app.quit()
