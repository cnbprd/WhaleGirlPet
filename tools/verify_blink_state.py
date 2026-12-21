import os, sys
os.environ['QT_QPA_PLATFORM']='offscreen'
sys.path.insert(0,r'F:\WhaleGirlPet\app')
from PySide6.QtWidgets import QApplication
import main
app=QApplication(sys.argv); app.setQuitOnLastWindowClosed(False)
ctl=main.Controller(app)
for _ in range(3): app.processEvents()
pet=ctl.pet
# 关闭弹簧干扰：临时把 secondary 停掉再看像素差
pet._sec.enabled=False
pet._layer_active=False
pet._update_pix()
app.processEvents()
openpix=pet.grab().toImage()
pet._pre_blink=(pet.base,pet._full_base,pet._layer_active)
ok=pet._set_face_patch('blink',ctl.config.get('skin','default'))
app.processEvents()
closedpix=pet.grab().toImage()
pet._end_blink(); app.processEvents()
restpix=pet.grab().toImage()
def diff(a,b):
    w,h=a.width(),a.height(); n=0; tot=0
    for y in range(0,h,2):
        for x in range(0,w,2):
            c1=a.pixelColor(x,y); c2=b.pixelColor(x,y)
            d=abs(c1.red()-c2.red())+abs(c1.green()-c2.green())+abs(c1.blue()-c2.blue())
            tot+=1
            if d>40: n+=1
    return n,tot
print('open-closed',diff(openpix,closedpix))
print('open-restored',diff(openpix,restpix))
print('layer_active after restore',pet._layer_active,'sec enabled',pet._sec.enabled)
os._exit(0)
