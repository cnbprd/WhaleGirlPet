# -*- coding: utf-8 -*-
"""secscan 的 Qt 线程包装。

把 PySide6 依赖隔离在这个文件里，让 secscan.py 保持纯 Python：
Agent 的 security_posture 只读工具、命令行检查都能在没有 Qt 的环境里导入。
"""
from PySide6.QtCore import QThread, Signal

import secscan


class ScanWorker(QThread):
    done = Signal(dict)

    def run(self):
        self.done.emit(secscan.build_report())


class SummaryWorker(QThread):
    """只取一句安全摘要，开机早报用（比全量体检快）。"""
    done = Signal(str)

    def run(self):
        try:
            self.done.emit(secscan.defense_summary())
        except Exception:  # noqa: BLE001
            self.done.emit("")


class FirewallWorker(QThread):
    """每周体检用：只读三档开关。"""
    done = Signal(list)

    def run(self):
        try:
            self.done.emit(secscan.firewall_status())
        except Exception:  # noqa: BLE001
            self.done.emit([])


class UpdateWorker(QThread):
    """后台更新病毒库，不阻塞界面。"""
    done = Signal(bool, str)

    def run(self):
        try:
            r = secscan.update_signatures()
            self.done.emit(bool(r.get("ok")), str(r.get("msg", "")))
        except Exception as e:  # noqa: BLE001
            self.done.emit(False, str(e)[:100])
