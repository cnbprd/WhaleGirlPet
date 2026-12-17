import sys, os, json
sys.path.insert(0, r'F:\WhaleGirlPet\app')
import paths, secret_store
p=paths.config_file(); print('config',p)
if os.path.exists(p):
 d=json.load(open(p,encoding='utf-8'))
 print('profiles',len(d.get('ai_profiles') or []),'plaintext',secret_store.has_plaintext_key(d))
 print('keys nonempty',sum(1 for x in (d.get('ai_profiles') or []) if isinstance(x,dict) and (x.get('api_key') or '').strip()))
