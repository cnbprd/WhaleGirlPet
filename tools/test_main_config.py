import sys, os
sys.path.insert(0, r'F:\WhaleGirlPet\app')
import main
class D: pass
d=D(); cfg=main.Controller._load_config(d)
print('skin',cfg.get('skin'),'form',cfg.get('form'),'profiles',len(cfg.get('ai_profiles') or []))
print('tomie in skins', 'tomie' in main.SKINS, 'default form skin', main.FORM_DEFAULT_SKIN.get('mature'))
