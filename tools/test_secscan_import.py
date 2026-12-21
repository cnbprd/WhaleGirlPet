# -*- coding: utf-8 -*-
"""验证 secscan 本体不依赖 PySide6；Qt worker 只在 secscan_workers 里。"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "app"))


class BlockQt:
    def find_spec(self, fullname, path=None, target=None):
        if fullname == "PySide6" or fullname.startswith("PySide6."):
            raise ImportError("PySide6 blocked for pure-import test")
        return None


sys.meta_path.insert(0, BlockQt())
import secscan  # noqa: E402

assert secscan.openscan_hint().startswith("建议操作")
print("secscan_pure_import_ok")
