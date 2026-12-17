import sys, os, json, tempfile
sys.path.insert(0, r'F:\WhaleGirlPet\app')
import main, secret_store
p=os.path.join(tempfile.mkdtemp(),'config.json')
main.config_file=lambda: p
class D: pass
d=D(); d.config={'ai':{'api_key':'sk-test-999'},'ai_profiles':[{'api_key':'sk-test-999'}],'skin':'tomie'}; d._save_timer=None
main.Controller._flush_config(d)
raw=json.load(open(p,encoding='utf-8')); print('prefix',raw['ai']['api_key'][:10],raw['ai_profiles'][0]['api_key'][:10])
print('roundtrip',secret_store.unprotect_config(raw)['ai']['api_key']=='sk-test-999')
print('bak?',os.path.exists(p+'.bak'))
