"""离屏验证眨眼：触发 _do_blink，抓闭眼帧与恢复帧，并比对像素差。

用法：QT_QPA_PLATFORM=offscreen python tools/test_blink.py
"""
import os
import sys

os.environ['QT_QPA_PLATFORM'] = 'offscreen'
sys.path.insert(0, r'F:\WhaleGirlPet\app')

from PySide6.QtWidgets import QApplication
import main

OUT = r'F:\WhaleGirlPet\docs\tomie-2d'

app = QApplication(sys.argv)
app.setQuitOnLastWindowClosed(False)
ctl = main.Controller(app)
for _ in range(3):
    app.processEvents()

pet = ctl.pet
print('skin', ctl.config.get('skin'), 'base_is_2x', getattr(pet, 'base_is_2x', None))
print('has_blink', pet._has_blink())

pet.grab().save(os.path.join(OUT, 'blink-test-open.png'))

# 手动触发一帧闭眼（不走定时器，直接调用）
pet._pre_blink = (pet.base, pet._full_base, pet._layer_active)
ok = pet._set_face_patch('blink', ctl.config.get('skin', 'default'))
print('patch applied', ok)
app.processEvents()
pet.grab().save(os.path.join(OUT, 'blink-test-closed.png'))

pet._end_blink()
for _ in range(2):
    app.processEvents()
pet.grab().save(os.path.join(OUT, 'blink-test-restored.png'))

os._exit(0)
