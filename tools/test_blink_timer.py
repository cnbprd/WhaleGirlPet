"""验证眨眼定时器真的会自己触发（不手动调 _do_blink）。

把间隔临时缩到 600ms，跑 3 秒，记录触发次数与 hold 状态。
"""
import os
import sys
import time

os.environ['QT_QPA_PLATFORM'] = 'offscreen'
sys.path.insert(0, r'F:\WhaleGirlPet\app')

from PySide6.QtWidgets import QApplication
import main

app = QApplication(sys.argv)
app.setQuitOnLastWindowClosed(False)
ctl = main.Controller(app)
for _ in range(3):
    app.processEvents()

pet = ctl.pet
hits = {'blink': 0, 'end': 0}
orig_do = pet._do_blink
orig_end = pet._end_blink


def do_blink():
    hits['blink'] += 1
    orig_do()


def end_blink():
    hits['end'] += 1
    orig_end()


pet._do_blink = do_blink
pet._end_blink = end_blink
pet._blink_timer.stop()
pet._blink_timer.start(600)

t0 = time.time()
while time.time() - t0 < 3.2:
    app.processEvents()
    time.sleep(0.02)

print('timer hits', hits, 'expr', pet.expr, 'layer_active', pet._layer_active)
os._exit(0)
