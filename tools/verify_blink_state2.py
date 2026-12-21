import os, sys
os.environ['QT_QPA_PLATFORM']='offscreen'
sys.path.insert(0,r'F:\WhaleGirlPet\app')
from PySide6.QtWidgets import QApplication
import main
OUT=r'F:\WhaleGirlPet\docs\tomie-2d'
app=QApplication(sys.argv); app.setQuitOnLastWindowClosed(False)
ctl=main.Controller(app)
for _ in range(3): app.processEvents()
pet=ctl.pet
pet._sec.enabled=False; pet._layer_active=False; pet._update_pix()
for _ in range(3): app.processEvents()
pet.grab().save(OUT+r'\dbg-open.png')
pet._pre_blink=(pet.base,pet._full_base,pet._layer_active)
print('patch ok',pet._set_face_patch('blink',ctl.config.get('skin','default')))
for _ in range(3): app.processEvents()
pet.grab().save(OUT+r'\dbg-closed.png')
pet._end_blink()
for _ in range(3): app.processEvents()
pet.grab().save(OUT+r'\dbg-restored.png')
print('expr',pet.expr,'layer',pet._layer_active,'base is full',pet.base is pet._full_base)
os._exit(0)
