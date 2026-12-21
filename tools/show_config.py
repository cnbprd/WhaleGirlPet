import sys, os, json
sys.path.insert(0, r'F:\WhaleGirlPet\app')
import paths
p=paths.config_file(); print(p, os.path.exists(p))
if os.path.exists(p):
 d=json.load(open(p,encoding='utf-8')); print({k:d.get(k) for k in ['skin','form','scale','size_label']})
