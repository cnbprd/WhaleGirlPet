import os, sys, json, tempfile
sys.path.insert(0, r'F:\WhaleGirlPet\app')
import secret_store as s
k='sk-test-123456'
p=s.protect(k); print('prefix',p[:10],'protected',s.is_protected(p)); print('roundtrip',s.unprotect(p)==k)
print('idempotent',s.protect(p)==p)
cfg={'ai':{'api_key':k},'ai_profiles':[{'api_key':k},{'api_key':''}]}
sp=s.protect_config(cfg); print('cfg protected',sp['ai']['api_key'][:10],sp['ai_profiles'][0]['api_key'][:10]); print('cfg roundtrip',s.unprotect_config(sp)==cfg)
d=tempfile.mkdtemp(); f=os.path.join(d,'config.json'); json.dump(cfg,open(f,'w',encoding='utf-8'),ensure_ascii=False)
print('migrate',s.migrate_file(f),'bak',os.path.exists(f+'.bak'))
raw=json.load(open(f,encoding='utf-8')); print('file prefix',raw['ai']['api_key'][:10]); print('migrate2',s.migrate_file(f))
bak=json.load(open(f+'.bak',encoding='utf-8')); print('bak prefix',bak['ai']['api_key'][:10],'bak_plain',s.has_plaintext_key(bak))
